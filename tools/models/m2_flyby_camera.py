#!/usr/bin/env python3
"""Write a character-creation flyby camera (Cameras/FlyByX.m2 + 00.skin) from a stock one and a list of keys.

  python -I m2_flyby_camera.py TEMPLATE.m2 OUT.m2 KEYS.csv

KEYS.csv: lines of `ms, x, y, z, tx, ty, tz` in world coordinates (the camera and the point it looks at), the first
line at 0 ms; `#` starts a comment. The keys become the template's camera tracks relative to the first key's position
(the CinematicCamera row's origin, facing 0: print()ed at the end), as Bezier keys with Catmull-Rom control points
(stock cameras use interpolation 2 with absolute control points), and the one sequence lasts until the last key. The
rest of the template (one bone, the empty skin, fov and clip distances) stays: stock's FlyByDeathKnight.M2 is a
plain one."""
import math, os, shutil, struct, sys

CAMERAS = 0x110
SEQUENCES = 0x1C
NAME = 0x08


def keys_of(path):
    out = []
    for line in open(path, encoding="utf8"):
        line = line.split("#")[0].strip()
        if line:
            v = [float(x) for x in line.split(",")]
            assert len(v) == 7, line
            out.append((int(v[0]), v[1:4], v[4:7]))
    assert out and out[0][0] == 0 and all(a[0] < b[0] for a, b in zip(out, out[1:])), "keys must start at 0 and rise"
    return out


def bezier(points):
    """[(value, in control, out control)] for points through which a Catmull-Rom spline passes."""
    out = []
    for i, p in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        t = [(b[k] - a[k]) / 6 for k in range(len(p))]
        out.append((p, [p[k] - t[k] for k in range(len(p))], [p[k] + t[k] for k in range(len(p))]))
    return out


class Writer:
    def __init__(self, data):
        self.d = bytearray(data)

    def append(self, blob):
        self.d += b"\0" * (-len(self.d) % 16)
        ofs = len(self.d)
        self.d += blob
        return ofs

    def track(self, at, times, values, fmt):
        """An M2Track (WotLK: per-animation arrays) at `at` with one animation's keys."""
        ts = self.append(struct.pack("<%dI" % len(times), *times))
        vs = self.append(b"".join(struct.pack(fmt, *v) for v in values))
        outer_t = self.append(struct.pack("<II", len(times), ts))
        outer_v = self.append(struct.pack("<II", len(values), vs))
        struct.pack_into("<Hh", self.d, at, 2, -1)
        struct.pack_into("<IIII", self.d, at + 4, 1, outer_t, 1, outer_v)


def main():
    template, out, keys_csv = sys.argv[1:4]
    keys = keys_of(keys_csv)
    data = open(template, "rb").read()
    assert data[:4] == b"MD20" and struct.unpack_from("<I", data, 4)[0] == 264, "not a WotLK M2"
    n, cam = struct.unpack_from("<II", data, CAMERAS)
    assert n == 1, "the template needs one camera"
    origin = keys[0][1]
    rel = lambda p: [p[k] - origin[k] for k in range(3)]
    times = [k[0] for k in keys]
    w = Writer(data)
    w.track(cam + 16, times, [sum(map(list, k), []) for k in bezier([rel(k[1]) for k in keys])], "<9f")
    struct.pack_into("<3f", w.d, cam + 36, 0, 0, 0)
    w.track(cam + 48, times, [sum(map(list, k), []) for k in bezier([rel(k[2]) for k in keys])], "<9f")
    struct.pack_into("<3f", w.d, cam + 68, 0, 0, 0)
    w.track(cam + 80, [0, times[-1]], [(2 * math.pi,) * 3] * 2, "<3f")    # no roll (stock's keys hold 2 pi)
    seqs, seq = struct.unpack_from("<II", data, SEQUENCES)
    assert seqs == 1, "the template needs one sequence"
    struct.pack_into("<I", w.d, seq + 4, times[-1])
    name = os.path.splitext(os.path.basename(out))[0].encode() + b"\0"
    struct.pack_into("<II", w.d, NAME, len(name), w.append(name))
    open(out, "wb").write(w.d)
    skin = os.path.splitext(template)[0] + "00.skin"
    shutil.copyfile(skin, os.path.splitext(out)[0] + "00.skin")
    # self-check: the tracks read back as written
    d = bytes(w.d)
    tn, to = struct.unpack_from("<II", d, cam + 20)
    kn, ko = struct.unpack_from("<II", d, to)
    assert (tn, kn) == (1, len(keys)) and list(struct.unpack_from("<%dI" % kn, d, ko)) == times
    print("%s: %d keys, %.1f s; CinematicCamera origin %.2f %.2f %.2f, facing 0"
          % (out, len(keys), times[-1] / 1000, *origin))


if __name__ == "__main__":
    main()
