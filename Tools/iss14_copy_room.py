#!/usr/bin/env python3
"""iss14: copies a room (floor tiles, walls, furniture, pipes, cables) from another map into a station map.

    python Tools/iss14_copy_room.py extract SOURCE_MAP.yml SPEC.json ROOM.json
    python Tools/iss14_copy_room.py apply ROOM.json Resources/Maps/saltern.yml [--write]

extract reads the room out of a map of another fork and writes it as a room file. The room files live in
Tools/iss14_rooms, so apply can be run again after an upstream map update without the other fork's map.
apply clears the room's tiles on the station map, sets the floor tiles and the air on them and adds the entities.
A map that already has the room is left untouched. Run Tools/iss14_place_devices.py afterwards: the station radio
devices are not part of a room file, the placement tool puts them into the room (pinned in iss14_placements.json).

The spec for extract:

    { "name": "radio studio", "source": "where the room comes from",
      "area": [[x0, y0, x1, y1], ...],              tiles that are copied with everything on them
      "only": [[x, y, ["SignRadioHost"]]],          tiles where only these prototypes are copied, the tile stays
      "skip": ["CableHV", ...],                     prototypes that are not copied
      "drop": [[x, y, "GasPipeStraight"]],          single entities that are not copied
      "replace": {"AirlockJournalismLocked": "AirlockServiceLocked"},   copied as another prototype, default data
      "tiles": {"FloorSepia": "FloorTechMaint2"},   floor tiles that get another tile
      "put": [[x, y, "Plating", ["WallReinforced"]]],   tiles that get this floor and these entities instead
      "add": [["CableApcExtension", x, y]],         extra entities on the station map: [prototype, x, y], then
                                                    optionally the rotation and more component yaml
      "swap": [[x, y, "GasPipeBend", "GasPipeTJunction", rot]] }   an entity of the station map that changes its
                                                    prototype and rotation and keeps its other data

Entities whose prototype this fork does not have, and references to entities outside the room, stop the extract
with a message: they have to be listed under skip or replace.
"""
import base64, json, math, os, re, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iss14_maplib import MapFile, ProtoDB, CHUNK

AIR, SPACE = "air", "space"
ATMOS_CHUNK = 4


def in_rects(t, rects):
    return any(r[0] <= t[0] <= r[2] and r[1] <= t[1] <= r[3] for r in rects)


def airtight(protos):
    return any(p.startswith("Wall") or p in ("ReinforcedWindow", "Window", "ReinforcedPlasmaWindow", "PlasmaWindow",
                                             "TintedWindow") for p in protos)


def components_of(mf, e):
    """The yaml below 'components:' of an entity."""
    body = mf.text[e.start:e.end].replace("\r\n", "\n")
    return body.split("    components:\n", 1)[1]


# ---- extract --------------------------------------------------------------------------------------------------------
def extract(src_path, spec, db):
    mf = MapFile(src_path)
    skip = set(spec.get("skip", ()))
    replace = spec.get("replace", {})
    tile_as = spec.get("tiles", {})
    put = {(p[0], p[1]): p for p in spec.get("put", ())}
    only = {(o[0], o[1]): set(o[2]) for o in spec.get("only", ())}
    area = spec["area"]
    drop = {(d[2], (d[0], d[1])) for d in spec.get("drop", ())}

    tiles = {}
    for t, name in mf.tiles.items():
        if in_rects(t, area):
            tiles[t] = tile_as.get(name, name)
    ents = []
    for t, (_, _, floor, protos) in put.items():
        tiles[t] = floor
    taken = {}
    for e in mf.on_grid():
        t = e.tile
        if t in put or e.proto in skip or (e.proto, t) in drop:
            continue
        if not (in_rects(t, area) or e.proto in only.get(t, ())):
            continue
        if e.proto not in replace and not db.known(e.proto):
            raise SystemExit(f"{e.proto} at {t[0]},{t[1]} does not exist here: list it under skip or replace")
        taken[e.uid] = e
    problems = []
    for uid, e in sorted(taken.items()):
        comps = components_of(mf, e).replace(f"      parent: {mf.grid}\n", "      parent: @grid@\n", 1)
        if e.proto in replace:
            # another prototype: only the transform is kept
            comps = re.match(r"    - type: Transform\n(?:      .*\n)+", comps).group(0)
        else:
            if "    - type: ContainerContainer\n" in comps and re.search(r"^\s+- \d+$|ent: \d+", comps, re.M):
                problems.append(f"{e.proto} at {e.tile[0]},{e.tile[1]} holds other entities: list it under skip")

            def ref(m):
                n = int(m.group(2))
                if n not in taken:
                    problems.append(f"{e.proto} at {e.tile[0]},{e.tile[1]} refers to entity {n} outside the room")
                return f"{m.group(1)}@uid:{n}@{m.group(3)}"
            comps = re.sub(r"^(\s+- )(\d+)()$", ref, comps, flags=re.M)        # device lists
            comps = re.sub(r"^(\s+)(\d+)(:)$", ref, comps, flags=re.M)          # linked ports
        ents.append({"id": uid, "proto": replace.get(e.proto, e.proto), "tile": list(e.tile), "components": comps})
    if problems:
        raise SystemExit("\n".join(problems))
    n = 0
    for t, (_, _, _, protos) in sorted(put.items()):
        for proto in protos:
            n -= 1
            ents.append({"id": n, "proto": proto, "tile": list(t), "components":
                         f"    - type: Transform\n      parent: @grid@\n      pos: {t[0] + 0.5},{t[1] + 0.5}\n"})
    on = {}
    for e in ents:
        on.setdefault(tuple(e["tile"]), []).append(e["proto"])
    return {
        "name": spec.get("name", "room"),
        "source": spec.get("source", os.path.basename(src_path)),
        "tiles": [[t[0], t[1], name, None if airtight(on.get(t, ())) else SPACE if name == "Lattice" else AIR]
                  for t, name in sorted(tiles.items())],
        "entities": ents,
        "add": spec.get("add", []),
        "swap": spec.get("swap", []),
    }


# ---- apply ----------------------------------------------------------------------------------------------------------
def grid_block(mf):
    e = next(e for e in mf.entities if str(e.uid) == mf.grid)
    return e.start, e.end


def set_tiles(mf, tiles):
    """Writes tile names into the chunk data of the main grid (new chunks and tilemap entries are created)."""
    nl = mf.nl
    ids = {name: i for i, name in mf.tilemap.items()}
    for name in sorted({n for _, n in tiles.items()}):
        if name not in ids:
            ids[name] = max(mf.tilemap) + 1
            mf.tilemap[ids[name]] = name
            m = re.search(r"^tilemap:\r?\n(?:  .*\r?\n)+", mf.text, re.M)
            mf.text = mf.text[:m.end()] + f"  {ids[name]}: {name}{nl}" + mf.text[m.end():]
            mf._parse()
    by_chunk = {}
    for (x, y), name in tiles.items():
        by_chunk.setdefault((x // CHUNK, y // CHUNK), []).append((x % CHUNK, y % CHUNK, ids[name]))
    for (cx, cy), cells in sorted(by_chunk.items()):
        start, end = grid_block(mf)
        block = mf.text[start:end]
        m = re.search(rf"ind: {cx},{cy}\r?\n(\s+)tiles: ([A-Za-z0-9+/=]+)", block)
        if m is None:
            # a new chunk, written like the others, after the last one
            last = list(re.finditer(r"^( +)(-?\d+,-?\d+):\r?\n +ind: -?\d+,-?\d+\r?\n +tiles: (\S+)\r?\n +version: (\d+)\r?\n",
                                    block, re.M))[-1]
            pad, size = last.group(1), len(base64.b64decode(last.group(3))) // (CHUNK * CHUNK)
            empty = base64.b64encode(bytes(size * CHUNK * CHUNK)).decode()
            new = (f"{pad}{cx},{cy}:{nl}{pad}  ind: {cx},{cy}{nl}{pad}  tiles: {empty}{nl}"
                   f"{pad}  version: {last.group(4)}{nl}")
            mf.text = mf.text[:start + last.end()] + new + mf.text[start + last.end():]
            mf._parse()
            start, end = grid_block(mf)
            block = mf.text[start:end]
            m = re.search(rf"ind: {cx},{cy}\r?\n(\s+)tiles: ([A-Za-z0-9+/=]+)", block)
        data = bytearray(base64.b64decode(m.group(2)))
        size = len(data) // (CHUNK * CHUNK)
        for x, y, tid in cells:
            k = (x + y * CHUNK) * size
            data[k:k + size] = struct.pack("<i", tid) + bytes(size - 4)      # no flags, variant 0
        a, b = start + m.start(2), start + m.end(2)
        mf.text = mf.text[:a] + base64.b64encode(bytes(data)).decode() + mf.text[b:]
        mf._parse()


def set_air(mf, tiles):
    """tiles: {tile: AIR | SPACE | None}. Puts the tiles on the standard air or the space mix of GridAtmosphere."""
    nl = mf.nl
    start, end = grid_block(mf)
    block = mf.text[start:end]
    a = block.index("    - type: GridAtmosphere")
    b = re.compile(r"^    - type: ", re.M).search(block, a + 10)
    atmos = block[a:b.start() if b else len(block)]
    mixes = re.split(r"^        - ", atmos.split("uniqueMixes:", 1)[1].split("        tiles:", 1)[0], flags=re.M)[1:]
    air = next(i for i, m in enumerate(mixes) if "Oxygen: 21.8" in m and "Nitrogen: 82.1" in m and "293.15" in m)
    space = next(i for i, m in enumerate(mixes) if "immutable: True" in m)
    assert re.search(r"chunkSize: 4\b", atmos), "unexpected atmosphere chunk size"
    t0 = atmos.index("        tiles:") + len("        tiles:") + len(nl)
    t1 = atmos.index("        chunkSize:")
    chunks = {}
    order = []
    key = None
    for line in atmos[t0:t1].splitlines():
        m = re.match(r"^          (-?\d+,-?\d+):$", line)
        if m:
            key = m.group(1)
            chunks[key] = {}
            order.append(key)
        else:
            i, mask = line.strip().split(": ")
            chunks[key][int(i)] = int(mask)
    for (x, y), kind in tiles.items():
        key = f"{x // ATMOS_CHUNK},{y // ATMOS_CHUNK}"
        bit = 1 << (x % ATMOS_CHUNK + (y % ATMOS_CHUNK) * ATMOS_CHUNK)
        if key not in chunks:
            chunks[key] = {}
            order.append(key)
        for i in list(chunks[key]):
            chunks[key][i] &= ~bit
            if not chunks[key][i]:
                del chunks[key][i]
        if kind:
            i = air if kind == AIR else space
            chunks[key][i] = chunks[key].get(i, 0) | bit
    out = ""
    for key in order:
        if chunks[key]:
            out += f"          {key}:{nl}" + "".join(f"            {i}: {mask}{nl}" for i, mask in chunks[key].items())
    atmos = atmos[:t0] + out + atmos[t1:]
    mf.text = mf.text[:start + a] + atmos + mf.text[start + a + len(block[a:b.start() if b else len(block)]):]
    mf._parse()


def apply(room, mf):
    """True if the map changed."""
    tiles = {(t[0], t[1]): t[2] for t in room["tiles"]}
    want = sorted((e["proto"], tuple(e["tile"])) for e in room["entities"])
    want += sorted((a[0], (a[1], a[2])) for a in room["add"])
    want += sorted((s[3], (s[0], s[1])) for s in room["swap"])
    have = {}
    for e in mf.on_grid():
        have[(e.proto, e.tile)] = have.get((e.proto, e.tile), 0) + 1
    if all(mf.tiles.get(t) == n for t, n in tiles.items()) and all(have.get(w) for w in want):
        return False

    # clear the room's tiles (and what the earlier run added outside of them)
    extra = {(a[0], (a[1], a[2])) for a in room["add"]} | {(e["proto"], tuple(e["tile"])) for e in room["entities"]}
    mf.remove([e for e in mf.on_grid() if e.tile in tiles or (e.proto, e.tile) in extra])
    mf.commit()
    mf._parse()
    set_tiles(mf, tiles)
    set_air(mf, {(t[0], t[1]): t[3] for t in room["tiles"]})

    for x, y, old, new, rot in room["swap"]:
        e = next((e for e in mf.on_grid() if e.tile == (x, y) and e.proto in (old, new)), None)
        if e is None:
            raise SystemExit(f"no {old} at {x},{y} on {mf.path}: the room does not fit this map any more")
        comps = components_of(mf, e)
        comps = re.sub(r"^      rot: .*\n", "", comps, count=1, flags=re.M)
        if rot:
            comps = comps.replace("      pos: ", f"      rot: {rot!r} rad\n      pos: ", 1)
        mf.remove([e])
        mf.add_raw(new, comps)
    mf.commit()
    mf._parse()

    uids = {e["id"]: mf.max_uid + 1 + i for i, e in enumerate(room["entities"])}
    for e in room["entities"]:
        comps = e["components"].replace("@grid@", mf.grid)
        comps = re.sub(r"@uid:(-?\d+)@", lambda m: str(uids[int(m.group(1))]), comps)
        assert mf.add_raw(e["proto"], comps) == uids[e["id"]]
    for a in room["add"]:
        mf.add(a[0], (a[1], a[2]), a[3] if len(a) > 3 else 0.0, a[4] if len(a) > 4 else "")
    mf.commit()
    mf._parse()
    return True


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) == 4 and args[0] == "extract":
        spec = json.load(open(args[2], encoding="utf-8"))
        room = extract(args[1], spec, ProtoDB())
        with open(args[3], "w", encoding="utf-8", newline="\n") as f:
            json.dump(room, f, indent=1)
            f.write("\n")
        print(f"{room['name']}: {len(room['tiles'])} tiles, {len(room['entities'])} entities -> {args[3]}")
        return 0
    if len(args) == 3 and args[0] == "apply":
        room = json.load(open(args[1], encoding="utf-8"))
        mf = MapFile(args[2])
        changed = apply(room, mf)
        print(f"{room['name']} on {os.path.basename(args[2])}: " + ("changed" if changed else "already there"))
        if changed and "--write" in argv:
            mf.save()
            print("  written")
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
