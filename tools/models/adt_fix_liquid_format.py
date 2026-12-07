#!/usr/bin/env python3
"""Set each MH2O liquid instance's vertex format to the one its data is in, in place (3.3.5a ADTs converted by
cata_adt_to_wotlk.py before it did so).

  python -I adt_fix_liquid_format.py [--dry-run] FOLDER_OR_ADT...

The converter took the format from the later client's LiquidObject -> LiquidType -> LiquidMaterial; for Forever's
Zephras Isle that names format 2 (depth only) over height + depth data. 3.3.5a then draws no water while the server's
map files (built from the same data) have it: a breath bar on a dry lake bed (Windsong Lake). The format whose size
matches the data's length (cata_adt_to_wotlk.data_format) is written; format 3 (heights, uvs, depths), which 3.3.5a
lacks, is rewritten as format 0 in its place. Nothing moves. Safe to rerun."""
import glob, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cata_adt_to_wotlk import data_format, format3_to_0, mh2o_offsets  # noqa: E402


def fix(d):
    """(fixed bytes, instances changed), or None when the tile has no liquid to change."""
    mh = struct.unpack_from("<I", d, 20 + 0x28)[0]   # MHDR's ofsMH2O, from MHDR's data at 20
    if not mh:
        return None
    start = 20 + mh + 8
    size = struct.unpack_from("<I", d, 20 + mh + 4)[0]
    mh2o = bytearray(d[start:start + size])
    offs = mh2o_offsets(mh2o)
    changed = 0
    for k in range(256):
        first, count, _ = struct.unpack_from("<3I", mh2o, k * 12)
        for n in range(count):
            at = first + n * 24
            fmt = struct.unpack_from("<H", mh2o, at + 2)[0]
            w, h = mh2o[at + 14], mh2o[at + 15]
            data = struct.unpack_from("<I", mh2o, at + 20)[0]
            new = data_format(mh2o, data, w, h, fmt, offs)
            if new == 3 and data:  # 3.3.5a has no format 3 (heights read as 0): rewrite as format 0
                format3_to_0(mh2o, data, w, h)
                new = 0
            if new != fmt:
                struct.pack_into("<H", mh2o, at + 2, new)
                changed += 1
    if not changed:
        return None
    return bytes(d[:start]) + bytes(mh2o) + bytes(d[start + size:]), changed


def main():
    args = sys.argv[1:]
    dry = "--dry-run" in args
    files = []
    for a in (x for x in args if x != "--dry-run"):
        files += sorted(glob.glob(os.path.join(a, "*.adt"))) if os.path.isdir(a) else [a]
    tiles = instances = 0
    for path in files:
        out = fix(open(path, "rb").read())
        if out:
            tiles += 1
            instances += out[1]
            if not dry:
                open(path, "wb").write(out[0])
    print(f"{tiles} of {len(files)} tiles had liquid in another format than stated ({instances} instances)"
          + ("; dry run, nothing written" if dry else "; fixed"))


if __name__ == "__main__":
    main()
