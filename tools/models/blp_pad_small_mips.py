#!/usr/bin/env python3
"""Pad DXT mip levels shorter than 3.3.5a reads them, in place.

  python -I blp_pad_small_mips.py [--dry-run] FOLDER...

Retail's BLPs of non-square textures store the small mip levels as w * h / 16 blocks (a 2 x 8 level: 1 block), where
3.3.5a uploads ceil(w / 4) * ceil(h / 4) (2 blocks): the client's Blit (CGxDeviceD3d::ITexUpload, PumpBlpTextureAsync)
reads past the file's buffer and crashes when that lands on an unmapped page (the Dragon Isles' wisp.blp, entering
The Azure Span). Each short level gets its own blocks repeated up to the size the client reads; the later levels'
offsets move. Only DXT (compression 2) files are changed. Safe to rerun."""
import os, struct, sys


def need(w, h, adepth):
    return max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * (8 if adepth <= 1 else 16)


def fix(b):
    """Fixed bytes, or None when every level is long enough."""
    if b[:4] != b"BLP2" or b[8] != 2:
        return None
    adepth, has_mips = b[9], b[11]
    w, h = struct.unpack_from("<II", b, 12)
    offs, sizes = list(struct.unpack_from("<16I", b, 20)), list(struct.unpack_from("<16I", b, 84))
    levels = [i for i in range(max(w, h).bit_length() if has_mips else 1) if i < 16 and offs[i] and sizes[i]]
    if all(sizes[i] >= need(max(1, w >> i), max(1, h >> i), adepth) for i in levels):
        return None
    head = bytearray(b[:min(offs[i] for i in levels)])
    body = bytearray()
    for i in levels:
        data = b[offs[i]:offs[i] + sizes[i]]
        n = need(max(1, w >> i), max(1, h >> i), adepth)
        if len(data) < n:
            data = (data * (n // len(data) + 1))[:n]
        offs[i], sizes[i] = len(head) + len(body), len(data)
        body += data
    struct.pack_into("<16I", head, 20, *offs)
    struct.pack_into("<16I", head, 84, *sizes)
    return bytes(head + body)


def main():
    dry = "--dry-run" in sys.argv
    n = fixed = 0
    for root in (a for a in sys.argv[1:] if a != "--dry-run"):
        for dp, _, fs in os.walk(root):
            for f in fs:
                if not f.lower().endswith(".blp"):
                    continue
                p = os.path.join(dp, f)
                n += 1
                out = fix(open(p, "rb").read())
                if out:
                    assert fix(out) is None, p
                    fixed += 1
                    print(p)
                    if not dry:
                        open(p, "wb").write(out)
    print(f"{fixed} of {n} BLPs had short mip levels" + ("; dry run" if dry else "; padded"))


if __name__ == "__main__":
    main()
