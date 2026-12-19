#!/usr/bin/env python3
"""Extract one file from an MPQ archive (format 1 or 2, files over 4 GB included).

  python mpq_extract.py ARCHIVE.mpq "Path\\In\\Archive" OUT_FILE

Handles single-unit and sectored files, zlib, bzip2 and LZMA compression and encrypted files. Enough for the client
patches (e.g. OA's patch-4.MPQ or the squished patch-3.mpq); other compressions stop with an error."""
import bz2, os, struct, sys, zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "checks"))
from check_f013_assets import decrypt, hash_string  # noqa: E402


def words(data, key):
    n = len(data) // 4 * 4
    return struct.pack(f"<{n // 4}I", *decrypt(data[:n], key)) + data[n:]


def unpack(data, size):
    if len(data) == size:
        return data
    kind = data[0]
    if kind == 0x02:
        return zlib.decompress(data[1:])
    if kind == 0x10:
        return bz2.decompress(data[1:])
    if kind == 0x12:
        from mpq_lzma_repack import unpack as unpack_lzma
        out = unpack_lzma(data, size)
        if out is not None:
            return out
    raise SystemExit(f"compression {kind:#x} isn't supported")


class Archive:
    """One MPQ's header and tables, read once; names are looked up in a dict instead of probing the hash table."""
    def __init__(self, path):
        self.path = path
        with open(path, "rb") as f:
            start = 0
            while True:
                f.seek(start)
                sig = f.read(4)
                if sig == b"MPQ\x1a":
                    break
                if not sig:
                    raise ValueError(f"{path} has no MPQ header")
                start += 512
            f.seek(start)
            h = f.read(44)
            _, _, _, version, sector_shift, hash_pos, block_pos, hash_count, block_count = struct.unpack_from("<4sIIHHIIII", h)
            hash_hi = block_hi = hi_block_table = 0
            if version >= 1:
                hi_block_table, hash_hi, block_hi = struct.unpack_from("<QHH", h, 32)
            f.seek(start + hash_pos + (hash_hi << 32))
            hashes = decrypt(f.read(hash_count * 16), hash_string("(hash table)", 3))
            f.seek(start + block_pos + (block_hi << 32))
            self.blocks = decrypt(f.read(block_count * 16), hash_string("(block table)", 3))
            self.high = None
            if hi_block_table:
                f.seek(start + hi_block_table)
                self.high = struct.unpack(f"<{block_count}H", f.read(block_count * 2))
        self.start, self.sector = start, 512 << sector_shift
        self.index = {}
        for i in range(0, len(hashes), 4):
            a, b, locale, block = hashes[i:i + 4]
            # neutral locale (0) wins over a localized copy of the same name
            if block < 0xFFFFFFFE and ((a, b) not in self.index or locale & 0xFFFF == 0):
                self.index[(a, b)] = block

    def read(self, name):
        block = self.index.get((hash_string(name, 1), hash_string(name, 2)))
        if block is None:
            return None
        pos, csize, fsize, flags = self.blocks[block * 4:block * 4 + 4]
        if self.high:
            pos |= self.high[block] << 32
        key = None
        if flags & 0x10000:
            key = hash_string(name.replace("/", "\\").split("\\")[-1], 3)
            if flags & 0x20000:
                key = ((key + (pos & 0xFFFFFFFF)) ^ fsize) & 0xFFFFFFFF
        with open(self.path, "rb") as f:
            f.seek(self.start + pos)
            raw = f.read(csize)

        if flags & 0x01000000:  # single unit
            data = words(raw, key) if key is not None else raw
            return (unpack(data, fsize) if flags & 0x200 else data)[:fsize]
        sector = self.sector
        count = (fsize + sector - 1) // sector
        offsets = None
        if flags & 0xFF00:  # compressed: a sector offset table first
            table = raw[:(count + 1) * 4]
            offsets = decrypt(table, (key - 1) & 0xFFFFFFFF) if key is not None else struct.unpack(f"<{count + 1}I", table)
        data = []
        for i in range(count):
            chunk = raw[offsets[i]:offsets[i + 1]] if offsets else raw[i * sector:(i + 1) * sector]
            if key is not None:
                chunk = words(chunk, (key + i) & 0xFFFFFFFF)
            data.append(unpack(chunk, min(sector, fsize - i * sector)) if flags & 0x200 else chunk)
        return b"".join(data)[:fsize]


_archives = {}


def extract(archive, name):
    """The file's bytes, or None when the archive doesn't hold it. Each archive's tables are read once per run."""
    if archive not in _archives:
        _archives[archive] = Archive(archive)
    return _archives[archive].read(name)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    content = extract(sys.argv[1], sys.argv[2])
    if content is None:
        sys.exit(f"{sys.argv[2]} isn't in {sys.argv[1]}")
    with open(sys.argv[3], "wb") as out:
        out.write(content)
    print(f"{sys.argv[2]}: {len(content)} bytes")
