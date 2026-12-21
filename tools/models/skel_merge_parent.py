"""wotlkconv fix: a retail skeleton with sequences of its own keeps its parent skeleton's other animations.

Retail NPC models built on a player rig (the Boralus guards, Jaina, Lady Ashvane, the night elf archers) have a .skel
with only their own Stand animations; walking, running, fighting and dying come from the parent (SKPD), e.g.
humanmale_hd.skel. wotlkconv's merge_parent fills only the sections the child lacks, so those models could only stand,
with the parent's animation lookup pointing past their sequences.

mop_assets.py imports this before running wotlkconv: apply(). The parent's animations are appended after the child's
(an id the child has keeps the child's), its keyframes matched to the child's bones by bone name CRC, and the lookup is
rebuilt. Only ids 3.3.5a's AnimationData.dbc has (to 505) are taken, and what those alias to: retail's human rig has 424.

  python -I skel_merge_parent.py      (self-check of the rebuilt lookup)
"""
import copy

LAST_ANIMATION = 505        # 3.3.5a's last AnimationData.dbc id
ALIAS = 0x40
NONE = 0xFFFF


def lookup(ids):
    """The client's animation hash (CM2Model::HasSequence): the first sequence of each id, slot = id % size, then
    slot += step * step until the id or an empty slot is met."""
    first = {}
    for i, a in enumerate(ids):
        first.setdefault(a, i)
    size = max(2 * len(first), max(first, default=0)) + 1
    while True:
        out = [NONE] * size
        for a, i in first.items():
            slot = a % size
            for step in range(1, size + 1):
                if out[slot] == NONE:
                    out[slot] = i
                    break
                slot = (slot + step * step) % size
            else:
                break
        # an absent id must reach an empty slot too, or the client loops forever
        else:
            if all(ends(out, s) for s in range(size)):
                return out
        size += 1


def ends(table, slot):
    for step in range(1, 6 * len(table) + 1):
        if table[slot] == NONE:
            return True
        slot = (slot + step * step) % len(table)
    return False


def tracks(bone):
    return [(k, v) for k, v in bone.items() if hasattr(v, "value_spans")]


def add_sequences(child, parent):
    own = {s["id"] for s in child.sequences}
    seqs = parent.sequences
    keep = {i for i, s in enumerate(seqs) if s["id"] <= LAST_ANIMATION and s["id"] not in own}
    todo = list(keep)
    while todo:                                 # an alias plays another sequence's keyframes: that one too
        s = seqs[todo.pop()]
        if s["flags"] & ALIAS and s["alias_next"] < len(seqs) and s["alias_next"] not in keep:
            keep.add(s["alias_next"])
            todo.append(s["alias_next"])
    keep = sorted(keep)
    base = len(child.sequences)
    new = {old: base + i for i, old in enumerate(keep)}
    for old in keep:
        s = dict(seqs[old])
        s["variation_next"] = new.get(s["variation_next"], -1)
        s["alias_next"] = new.get(s["alias_next"], new[old])
        child.sequences.append(s)
    child.sequence_lookups = lookup([s["id"] for s in child.sequences])

    taken = {(s["id"], s["variation_index"]) for s in child.sequences[base:]}
    child.anim_file_ids = [r for r in child.anim_file_ids] + [
        r for r in parent.anim_file_ids if (r.anim_id, r.sub_anim_id) in taken]

    by_crc = {b["bone_name_crc"]: b for b in parent.bones}
    for bone in child.bones:
        source = by_crc.get(bone["bone_name_crc"])
        for key, t in tracks(bone):
            p = source and source[key]
            if t.global_sequence >= 0 or not p or p.global_sequence >= 0 or not p.timestamps:
                continue                        # runs on a global loop, or the parent never moves it
            if not any(t.timestamps):
                t.interpolation = p.interpolation
            for name, empty in (("timestamps", list), ("values", list),
                                ("timestamp_spans", lambda: (0, 0)), ("value_spans", lambda: (0, 0))):
                mine, theirs = getattr(t, name), getattr(p, name)
                del mine[base:]
                mine.extend(empty() for _ in range(base - len(mine)))
                mine.extend(copy.deepcopy(theirs[i]) if i < len(theirs) else empty() for i in keep)
            t.external = {i for i in t.external if i < base} | {new[i] for i in p.external if i in new}


def apply():
    from wotlkconv.m2 import skel
    fill = skel.Skeleton.merge_parent

    def merge_parent(self, parent):
        if self.sequences and self.bones and parent.sequences and parent.bones:
            add_sequences(self, parent)
        fill(self, parent)

    skel.Skeleton.merge_parent = merge_parent


if __name__ == "__main__":
    ids = [0, 0, 4, 5, 505, 26, 1128, 27, 13]
    t = lookup(ids)
    for a in range(2000):
        slot, step = a % len(t), 1
        while t[slot] != NONE and ids[t[slot]] != a:
            slot, step = (slot + step * step) % len(t), step + 1
        assert (t[slot] == NONE) == (a not in ids) and (a not in ids or t[slot] == ids.index(a)), a
    print("ok")
