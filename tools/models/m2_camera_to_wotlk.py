#!/usr/bin/env python3
"""Write a Cataclysm or later flyby camera (Cameras/FlyByX.m2) as a WotLK one, which the client and the server read.

  python -I m2_camera_to_wotlk.py CATA.m2 TEMPLATE.m2 OUT.m2

Only the camera's position and target tracks, their base points and the length are taken over, exactly; the rest comes
from TEMPLATE, a WotLK camera with one camera and one sequence (stock's FlyByDeathKnight.M2), whose 00.skin is copied
too. No roll, and the template's field of view: asserted to be what the source has. The CinematicCamera row keeps the
source's origin and facing."""
import math, os, shutil, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m2_flyby_camera import CAMERAS, NAME, SEQUENCES, Writer  # noqa: E402


def track(b, at):
    interpolation, _, n, ofs_t, _, ofs_v = struct.unpack_from("<HhIIII", b, at)
    assert n == 1, "one animation expected"
    count, t = struct.unpack_from("<II", b, ofs_t)
    v = struct.unpack_from("<II", b, ofs_v)[1]
    return interpolation, list(struct.unpack_from("<%dI" % count, b, t)), v


def main():
    src, template, out = sys.argv[1:4]
    b = open(src, "rb").read()
    if b[:4] == b"MD21":
        b = b[8:]
    assert b[:4] == b"MD20" and struct.unpack_from("<I", b, 4)[0] >= 272, "not a Cataclysm or later M2"
    n, c = struct.unpack_from("<II", b, CAMERAS)
    assert n == 1, "one camera expected"
    data = open(template, "rb").read()
    n, cam = struct.unpack_from("<II", data, CAMERAS)
    assert n == 1 and struct.unpack_from("<I", data, 4)[0] == 264, "the template must be a WotLK M2 with one camera"
    # Cataclysm moved the field of view from the header (after the type) to a track at the end
    fov = struct.unpack_from("<f", b, track(b, c + 96)[2])[0]
    assert abs(fov - struct.unpack_from("<f", data, cam + 4)[0]) < 0.001, "the template's field of view differs"
    roll = track(b, c + 76)
    assert all(abs(math.sin(struct.unpack_from("<f", b, roll[2] + 12 * i)[0])) < 0.001 for i in range(len(roll[1]))), "rolls"
    w = Writer(data)
    for s, d in ((c + 12, cam + 16), (c + 44, cam + 48)):
        interpolation, times, v = track(b, s)
        assert interpolation == 2, "Bezier keys expected"
        w.track(d, times, [struct.unpack_from("<9f", b, v + 36 * i) for i in range(len(times))], "<9f")
        w.d[d + 20:d + 32] = b[s + 20:s + 32]
    length = struct.unpack_from("<I", b, struct.unpack_from("<I", b, SEQUENCES + 4)[0] + 4)[0]
    w.track(cam + 80, [0, length], [(2 * math.pi,) * 3] * 2, "<3f")
    struct.pack_into("<I", w.d, struct.unpack_from("<I", data, SEQUENCES + 4)[0] + 4, length)
    name = os.path.splitext(os.path.basename(out))[0].encode() + b"\0"
    struct.pack_into("<II", w.d, NAME, len(name), w.append(name))
    open(out, "wb").write(w.d)
    shutil.copyfile(os.path.splitext(template)[0] + "00.skin", os.path.splitext(out)[0] + "00.skin")
    print("%s: %.1f s" % (out, length / 1000))


if __name__ == "__main__":
    main()
