#!/usr/bin/env python3
"""Find gathering nodes (and other type-3 objects) that Open Azeroth's edited terrain left unreachable.

Open Azeroth's Eastern Kingdoms and Kalimdor are stock WotLK tiles with edits: raised paths, new rocks, logs and
buildings. Stock spawns stayed where they were, so some now sit under the new ground or inside a new doodad. This
compares each spawn against OA's tile and the stock tile it replaced, and only reports what OA's edits caused:

  under-ground  below OA's heightmap by more than --tolerance, where the stock heightmap was not above it
                (stock caves and spots under stock overhangs are left alone). Fixed: z = OA ground + 0.1.
  floating      on the stock ground where OA lowered it by more than --tolerance. Fixed: z = OA ground + 0.1.
  in-doodad     inside the collision mesh of an M2 that OA added (no stock doodad of that model at that spot),
                at its own height or at the fixed one above.
                Fixed: moved sideways to the nearest point 1.5 yd outside the doodad's collision box footprint,
                z = OA ground + 0.1, if that point is clear; otherwise listed for review.
  in-wmo        within a building OA added that covers it (geometry within 3 yd above). Listed for review only.
  in-cave       under OA's ground but with a WMO roof (a mine or cave) between it and the surface. Listed only.
  A floating spawn with a WMO floor (bridge, building) within 2 yd below it is left alone.

  python oa_node_check.py SPAWNS.tsv OAMAPS_DIR STOCK_MPQ OUT.sql [--cache DIR] [--tolerance 1.0]

SPAWNS.tsv: tab-separated guid, id, name, map, x, y, z with a header row, e.g.
  SELECT g.guid,g.id,t.name,g.map,g.position_x,g.position_y,g.position_z FROM gameobject g
  JOIN gameobject_template t ON t.entry=g.id WHERE t.type=3 AND g.map IN (0,1);   (mysql -B)
OAMAPS_DIR: the patch-OA-maps folder (what D:\\wow-scratch\\oa\\build_oa.py packs, holding WORLD\\MAPS\\...).
STOCK_MPQ: the squished client's patch-3.mpq.
OUT.sql gets the fixes; the review list is printed."""

import argparse
import math
import os
import struct
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models"))
from mpq_extract import extract  # noqa: E402

W = 17066.666
TILE = W * 2 / 64
CHUNK = TILE / 16
UNIT = CHUNK / 8
MAPS = {0: "Azeroth", 1: "Kalimdor"}


def chunks(data, start=0):
    out = {}
    i = start
    while i + 8 <= len(data):
        magic = data[i:i + 4][::-1].decode("latin1")
        size = struct.unpack_from("<I", data, i + 4)[0]
        out.setdefault(magic, []).append((i + 8, size))
        i += 8 + size
    return out


def names(data, c, blob, ids):
    (bo, bs), = c[blob]
    (io, isz), = c[ids]
    raw = data[bo:bo + bs]
    out = []
    for off in struct.unpack_from("<%dI" % (isz // 4), data, io):
        out.append(raw[off:raw.index(b"\0", off)].decode("latin1").replace("/", "\\").lower())
    return out


def rotation(rx, ry, rz):
    """G3D fromEulerAnglesZYX(yaw=ry, pitch=rx, roll=rz) as rows."""
    y, p, r = (math.radians(v) for v in (ry, rx, rz))
    cy, sy, cp, sp, cr, sr = math.cos(y), math.sin(y), math.cos(p), math.sin(p), math.cos(r), math.sin(r)
    return ((cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr),
            (sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr),
            (-sp, cp * sr, cp * cr))


class Placement:
    """An M2 or WMO placed on a tile. Internal frame: (W - world x, W - world y, z), rotated by MDDF/MODF angles."""

    def __init__(self, name, uid, pos, rot, scale):
        self.name, self.uid, self.scale = name, uid, scale
        self.origin = (pos[2], pos[0], pos[1])
        self.rot = rotation(*rot)

    def to_local(self, x, y, z):
        d = (W - x - self.origin[0], W - y - self.origin[1], z - self.origin[2])
        r = self.rot
        return tuple(sum(r[k][i] * d[k] for k in range(3)) / self.scale for i in range(3))

    def to_world(self, lx, ly, lz):
        r = self.rot
        p = [self.origin[i] + self.scale * sum(r[i][k] * (lx, ly, lz)[k] for k in range(3)) for i in range(3)]
        return W - p[0], W - p[1], p[2]

    def up(self):
        """World +z in local axes (world x/y flip doesn't touch z)."""
        return tuple(self.rot[2][i] for i in range(3))


class Tile:
    def __init__(self, data):
        self.data = data
        c = chunks(data)
        self.mcnk = []
        for off, _ in c.get("MCNK", []):
            hofs = struct.unpack_from("<I", data, off + 0x14)[0]
            px, py, pz = struct.unpack_from("<3f", data, off + 0x68)
            self.mcnk.append((px, py, pz, struct.unpack_from("<145f", data, off - 8 + hofs + 8)))
        self.doodads = []
        if "MDDF" in c and "MMDX" in c:
            mnames = names(data, c, "MMDX", "MMID")
            (o, s), = c["MDDF"]
            for k in range(s // 36):
                e = struct.unpack_from("<II3f3fHH", data, o + k * 36)
                self.doodads.append(Placement(mnames[e[0]], e[1], e[2:5], e[5:8], e[8] / 1024))
        self.wmos = []
        if "MODF" in c and "MWMO" in c:
            wnames = names(data, c, "MWMO", "MWID")
            (o, s), = c["MODF"]
            for k in range(s // 64):
                e = struct.unpack_from("<II3f3f3f3fHHHH", data, o + k * 64)
                p = Placement(wnames[e[0]], e[1], e[2:5], e[5:8], 1.0)
                p.extent = (e[8:11], e[11:14])
                self.wmos.append(p)

    def height(self, x, y):
        for px, py, pz, h in self.mcnk:
            if px - CHUNK <= x <= px and py - CHUNK <= y <= py:
                fx, fy = (px - x) / UNIT, (py - y) / UNIT
                r, c = min(int(fx), 7), min(int(fy), 7)
                dx, dy = fx - r, fy - c
                corner = {(0, 0): h[r * 17 + c], (0, 1): h[r * 17 + c + 1],
                          (1, 0): h[(r + 1) * 17 + c], (1, 1): h[(r + 1) * 17 + c + 1]}
                mid = h[r * 17 + 9 + c]
                ux, uy = dx - .5, dy - .5
                if abs(ux) >= abs(uy):
                    a, b = ((0, 0), (0, 1)) if ux < 0 else ((1, 0), (1, 1))
                else:
                    a, b = ((0, 0), (1, 0)) if uy < 0 else ((0, 1), (1, 1))
                v1 = (a[0] - .5, a[1] - .5, corner[a] - mid)
                v2 = (b[0] - .5, b[1] - .5, corner[b] - mid)
                n = (v1[1] * v2[2] - v1[2] * v2[1], v1[2] * v2[0] - v1[0] * v2[2], v1[0] * v2[1] - v1[1] * v2[0])
                return pz + mid - (n[0] * ux + n[1] * uy) / n[2]
        return None


def ray_hits(origin, direction, tris):
    hits = []
    for a, b, c in tris:
        e1 = [b[i] - a[i] for i in range(3)]
        e2 = [c[i] - a[i] for i in range(3)]
        p = [direction[1] * e2[2] - direction[2] * e2[1], direction[2] * e2[0] - direction[0] * e2[2],
             direction[0] * e2[1] - direction[1] * e2[0]]
        det = sum(e1[i] * p[i] for i in range(3))
        if abs(det) < 1e-9:
            continue
        inv = 1 / det
        s = [origin[i] - a[i] for i in range(3)]
        u = sum(s[i] * p[i] for i in range(3)) * inv
        if u < 0 or u > 1:
            continue
        q = [s[1] * e1[2] - s[2] * e1[1], s[2] * e1[0] - s[0] * e1[2], s[0] * e1[1] - s[1] * e1[0]]
        v = sum(direction[i] * q[i] for i in range(3)) * inv
        if v < 0 or u + v > 1:
            continue
        t = sum(e2[i] * q[i] for i in range(3)) * inv
        if t > 0:
            hits.append(t)
    return sorted(hits)


class Files:
    """Reads tiles and models: OA's extracted folder first, then the stock MPQ; caches stock reads on disk."""

    def __init__(self, oa_dir, stock_mpq, cache):
        self.stock_mpq, self.cache = stock_mpq, cache
        os.makedirs(cache, exist_ok=True)
        self.oa = {}
        for root, _, files in os.walk(oa_dir):
            for f in files:
                full = os.path.join(root, f)
                self.oa[os.path.relpath(full, oa_dir).replace("/", "\\").lower()] = full
        self.tiles, self.models, self.wmo_tris = {}, {}, {}

    def stock(self, name):
        path = os.path.join(self.cache, name.replace("\\", "_"))
        if os.path.exists(path):
            with open(path, "rb") as f:
                data = f.read()
            return data or None
        data = extract(self.stock_mpq, name)
        with open(path, "wb") as f:
            f.write(data or b"")
        return data

    def read(self, name):
        name = name.lower()
        if name in self.oa:
            with open(self.oa[name], "rb") as f:
                return f.read()
        return self.stock(name)

    def tile(self, mapid, x, y):
        key = (mapid, int(32 - y / TILE), int(32 - x / TILE))
        if key not in self.tiles:
            name = "world\\maps\\%s\\%s_%d_%d.adt" % (MAPS[mapid].lower(), MAPS[mapid].lower(), key[1], key[2])
            oa = None
            if name in self.oa:
                with open(self.oa[name], "rb") as f:
                    oa = Tile(f.read())
            stock = self.stock(name) if oa else None
            stock = Tile(stock) if stock else None
            if oa and stock:
                oa.new_m2 = [p for p in oa.doodads if is_new(p, stock.doodads)]
                oa.new_wmos = [p for p in oa.wmos if is_new(p, stock.wmos)]
            self.tiles[key] = (oa, stock)
        return self.tiles[key]

    def m2(self, name):
        """Collision triangles and collision box of an M2 (local coords), or None."""
        if name not in self.models:
            path = name[:-4] + ".m2" if name.endswith((".mdx", ".mdl")) else name
            data = self.read(path)
            result = None
            if data and data[:4] == b"MD20":
                box = struct.unpack_from("<6f", data, 0xBC)
                ni, oi, nv, ov = struct.unpack_from("<IIII", data, 0xD8)
                if ni and nv:
                    verts = [struct.unpack_from("<3f", data, ov + 12 * k) for k in range(nv)]
                    idx = struct.unpack_from("<%dH" % ni, data, oi)
                    tris = [(verts[idx[k]], verts[idx[k + 1]], verts[idx[k + 2]]) for k in range(0, ni - 2, 3)]
                    result = (tris, box)
            self.models[name] = result
        return self.models[name]

    def wmo(self, name):
        if name not in self.wmo_tris:
            tris = []
            root = self.read(name)
            if root:
                c = chunks(root)
                (o, _), = c["MOHD"]
                groups = struct.unpack_from("<I", root, o + 4)[0]
                for g in range(groups):
                    gd = self.read("%s_%03d.wmo" % (name[:-4], g))
                    if not gd:
                        continue
                    sub = chunks(gd, 0x14 + 0x44)
                    if "MOVT" not in sub or "MOVI" not in sub:
                        continue
                    (vo, vs), = sub["MOVT"]
                    (io, isz), = sub["MOVI"]
                    (po, _), = sub["MOPY"]
                    v = struct.unpack_from("<%df" % (vs // 4), gd, vo)
                    vi = struct.unpack_from("<%dH" % (isz // 2), gd, io)
                    for t in range(len(vi) // 3):
                        if gd[po + t * 2 + 1] == 0xFF and not gd[po + t * 2] & 0x08:
                            continue  # no material and not collidable
                        tris.append(tuple(v[vi[3 * t + k] * 3:vi[3 * t + k] * 3 + 3] for k in range(3)))
            self.wmo_tris[name] = tris
        return self.wmo_tris[name]


def is_new(p, stock_list):
    return not any(s.name == p.name and all(abs(a - b) < 0.5 for a, b in zip(s.origin, p.origin)) for s in stock_list)


def inside_m2(files, p, x, y, z):
    model = files.m2(p.name)
    if not model:
        return False
    tris, box = model
    lx, ly, lz = p.to_local(x, y, z + 0.3)
    if not (box[0] - .5 <= lx <= box[3] + .5 and box[1] - .5 <= ly <= box[4] + .5 and box[2] - .5 <= lz <= box[5] + .5):
        return False
    return len(ray_hits((lx, ly, lz), p.up(), tris)) % 2 == 1


def wmo_hit(files, tile, x, y, z, sign):
    """Nearest WMO geometry of the tile straight above (sign 1) or below (sign -1): (name, distance) or None."""
    best = None
    for p in tile.wmos:
        (mn, mx) = p.extent
        if not (W - mx[2] <= x <= W - mn[2] and W - mx[0] <= y <= W - mn[0]):
            continue
        up = p.up()
        hits = ray_hits(p.to_local(x, y, z + 0.3), tuple(sign * v for v in up), files.wmo(p.name))
        if hits and (best is None or hits[0] < best[1]):
            best = (p.name, hits[0])
    return best


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spawns")
    ap.add_argument("oa_dir")
    ap.add_argument("stock_mpq")
    ap.add_argument("out")
    ap.add_argument("--cache", default=os.path.join(tempfile.gettempdir(), "oa_node_cache"))
    ap.add_argument("--tolerance", type=float, default=1.0)
    a = ap.parse_args()
    files = Files(a.oa_dir, a.stock_mpq, a.cache)

    spawns = []
    with open(a.spawns, encoding="utf8") as f:
        next(f)
        for line in f:
            g, e, n, m, x, y, z = line.rstrip("\n").split("\t")
            if int(m) in MAPS:
                spawns.append((int(g), int(e), n, int(m), float(x), float(y), float(z)))
    spawns.sort(key=lambda s: (s[3], int(32 - s[5] / TILE), int(32 - s[4] / TILE), s[0]))

    fixes, review = [], []
    for guid, entry, name, mapid, x, y, z in spawns:
        oa, stock = files.tile(mapid, x, y)
        if not oa or not stock:
            continue  # tile not edited by OA
        ground = oa.height(x, y)
        stock_ground = stock.height(x, y)
        if ground is None:
            continue
        label = "%s (guid %d, entry %d) at %.1f %.1f %.1f" % (name, guid, entry, x, y, z)

        covered = None
        for p in oa.new_wmos:
            (mn, mx) = p.extent
            if not (W - mx[2] <= x <= W - mn[2] and W - mx[0] <= y <= W - mn[0] and mn[1] <= z <= mx[1]):
                continue
            up = ray_hits(p.to_local(x, y, z + 0.3), p.up(), files.wmo(p.name))
            if up and up[0] < 3:
                covered = p.name
                break
        if covered:
            review.append("in-wmo     %s: under %s" % (label, covered))
            continue

        # The height it should have: OA's ground where OA moved the ground out from under a stock spawn.
        reason, nz = None, z
        stock_note = "stock ground %.1f" % stock_ground if stock_ground is not None else "no stock ground"
        if z < ground - a.tolerance and (stock_ground is None or stock_ground < z + a.tolerance):
            reason, nz = "%.1f yd under OA ground (%s)" % (ground - z, stock_note), ground + .1
        elif z > ground + a.tolerance and stock_ground is not None and abs(stock_ground - z) < a.tolerance:
            reason, nz = "%.1f yd above OA's lowered ground (%s)" % (z - ground, stock_note), ground + .1
        if reason and nz > z:
            roof = wmo_hit(files, oa, x, y, z, 1)
            if roof and roof[1] < ground - z:
                review.append("in-cave    %s: %s, but under %s" % (label, reason, roof[0]))
                continue
        elif reason:
            floor = wmo_hit(files, oa, x, y, z, -1)
            if floor and floor[1] < 2:
                continue  # stands on a building or bridge

        hit = next((p for p in oa.new_m2 if inside_m2(files, p, x, y, nz)), None)
        if hit:
            tris, box = files.m2(hit.name)
            lx, ly, lz = hit.to_local(x, y, nz)
            # nearest side of the collision box footprint, 1.5 yd out
            options = [(lx - box[0], (box[0] - 1.5 / hit.scale, ly)), (box[3] - lx, (box[3] + 1.5 / hit.scale, ly)),
                       (ly - box[1], (lx, box[1] - 1.5 / hit.scale)), (box[4] - ly, (lx, box[4] + 1.5 / hit.scale))]
            for _, (nx, ny) in sorted(options):
                wx, wy, _ = hit.to_world(nx, ny, lz)
                otile, _ = files.tile(mapid, wx, wy)
                gz = otile.height(wx, wy) if otile else None
                if gz is None:
                    continue
                if any(inside_m2(files, p, wx, wy, gz) for p in getattr(otile, "new_m2", [])):
                    continue
                fixes.append("-- %s: inside %s\n-- .go xyz %.1f %.1f %.1f %d\n"
                             "UPDATE `gameobject` SET `position_x` = %.3f, `position_y` = %.3f, `position_z` = %.3f "
                             "WHERE `guid` = %d;" % (label, hit.name, wx, wy, gz + .1, mapid, wx, wy, gz + .1, guid))
                break
            else:
                review.append("in-doodad  %s: inside %s, no clear spot beside it" % (label, hit.name))
            continue

        if reason:
            fixes.append("-- %s: %s\n-- .go xyz %.1f %.1f %.1f %d\n"
                         "UPDATE `gameobject` SET `position_z` = %.3f WHERE `guid` = %d;"
                         % (label, reason, x, y, nz, mapid, nz, guid))

    with open(a.out, "w", encoding="utf8", newline="\n") as f:
        f.write("-- Spawns Open Azeroth's terrain edits left unreachable: under its raised ground or inside doodads it\n"
                "-- added. Made by tools/races/oa_node_check.py (see its docstring for the command line).\n\n")
        f.write("\n\n".join(fixes) + "\n")
    print("%d fixes written to %s" % (len(fixes), a.out))
    print("%d to review:" % len(review))
    for r in review:
        print("  " + r)


if __name__ == "__main__":
    main()
