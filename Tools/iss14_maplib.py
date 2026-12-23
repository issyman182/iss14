#!/usr/bin/env python3
"""iss14: shared helpers for the map tools (iss14_place_devices.py, iss14_map_preview.py).

 * ProtoDB  - reads Resources/Prototypes and resolves entity prototypes with their parents, so the tools know what
              an entity really is (wall, door, table, wall mount, loose item ...) instead of guessing from its name.
 * MapFile  - text based reader / writer for a map yaml. Never re-serialises the file: entities are added and
              removed as text blocks, everything else stays byte for byte.
 * Grid     - per tile view of the main grid built from both.
"""
import base64, hashlib, math, os, pickle, re, struct, tempfile
from collections import defaultdict

import yaml

CHUNK = 16
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


# ---- prototypes -------------------------------------------------------------------------------------------------
class _Loader(getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
    pass


def _any_tag(loader, suffix, node):
    if isinstance(node, yaml.MappingNode):
        return loader.construct_mapping(node, deep=True)
    if isinstance(node, yaml.SequenceNode):
        return loader.construct_sequence(node, deep=True)
    return loader.construct_scalar(node)


_Loader.add_multi_constructor("!", _any_tag)


class ProtoDB:
    def __init__(self, root=ROOT):
        self.root = root
        self.raw = {}       # id -> (parents, {component type: data})
        self.tiles = {}     # tile id -> (sprite path, variants)
        self.migration = {} # old entity id -> current id (None: the entity is deleted when the map loads)
        self._resolved = {}
        self._load()
        mig = os.path.join(self.root, "Resources", "migration.yml")
        if os.path.exists(mig):
            with open(mig, encoding="utf-8-sig") as f:
                self.migration = yaml.load(f.read(), Loader=_Loader) or {}

    def current(self, proto):
        """The id a map entity has after migration.yml was applied (None if it is deleted on load)."""
        for _ in range(8):
            if proto in self.raw or proto not in self.migration:
                return proto
            proto = self.migration[proto]
            if proto is None:
                return None
        return proto

    def _load(self):
        base = os.path.join(self.root, "Resources", "Prototypes")
        files = []
        for d, _, names in os.walk(base):
            for n in names:
                if n.endswith(".yml"):
                    p = os.path.join(d, n)
                    files.append((p, os.path.getmtime(p), os.path.getsize(p)))
        files.sort()
        key = hashlib.sha1(("v2" + repr(files)).encode()).hexdigest()[:16]
        cache = os.path.join(tempfile.gettempdir(), f"iss14_protodb_{key}.pkl")
        if os.path.exists(cache):
            with open(cache, "rb") as f:
                self.raw, self.tiles = pickle.load(f)
            return
        for path, _, _ in files:
            with open(path, encoding="utf-8-sig") as f:
                text = f.read()
            if "type: entity" not in text and "type: tile" not in text:
                continue
            try:
                docs = yaml.load(text, Loader=_Loader)
            except yaml.YAMLError:
                continue
            for doc in docs or ():
                if not isinstance(doc, dict):
                    continue
                if doc.get("type") == "entity" and "id" in doc:
                    comps = {}
                    for c in doc.get("components") or ():
                        if isinstance(c, dict) and "type" in c:
                            comps[c["type"]] = c
                    # "id: !type:CreateVariants { values: [A, B, C] }" defines several prototypes at once
                    # (pipes on three layers); a parent written the same way gives the n-th one its n-th parent
                    ids = doc["id"]
                    ids = ids.get("values") or [] if isinstance(ids, dict) else [ids]
                    for i, one in enumerate(ids):
                        parents = doc.get("parent") or []
                        if isinstance(parents, dict):
                            seq = parents.get("sequences") or [[v] for v in parents.get("values") or ()]
                            parents = seq[i] if i < len(seq) else []
                        if isinstance(parents, str):
                            parents = [parents]
                        self.raw[str(one)] = ([str(x) for x in parents if not isinstance(x, (dict, list))], comps)
                elif doc.get("type") == "tile" and "id" in doc:
                    self.tiles[str(doc["id"])] = (doc.get("sprite"), int(doc.get("variants", 1) or 1))
        with open(cache, "wb") as f:
            pickle.dump((self.raw, self.tiles), f)

    def comps(self, proto):
        """Components of a prototype with everything inherited from its parents."""
        got = self._resolved.get(proto)
        if got is not None:
            return got
        if proto not in self.raw and self.current(proto) not in (proto, None):
            got = self._resolved[proto] = self.comps(self.current(proto))
            return got
        parents, own = self.raw.get(proto, ((), {}))
        out = {}
        for p in parents:
            for t, c in self.comps(p).items():
                out[t] = {**out[t], **c} if t in out else c
        for t, c in own.items():
            out[t] = {**out[t], **c} if t in out else c
        self._resolved[proto] = out
        return out

    def known(self, proto):
        return self.current(proto) in self.raw


NON_INTERACTIVE_MOUNTS = ("Poweredlight", "PoweredSmallLight", "PoweredLight", "PoweredLED", "AlwaysPowered",
                          "EmergencyLight", "SurveillanceCamera", "Poster", "RandomPoster", "Sign", "Painting",
                          "RandomPainting", "Plaque", "BarSign", "Screen", "ArrivalsShuttleTimer", "Clock",
                          "WallmountTelescreen", "WallmountTelevision", "Mirror", "Curtains", "WallLight")


class Kind:
    """What one prototype means for a tile."""
    __slots__ = ("proto", "wall", "window", "edge", "door", "firelock", "table", "mount", "mount_interactive",
                 "item", "spawn", "spawner", "blocker", "vent", "clear", "locked", "closed", "powered", "depth",
                 "sides")

    def __repr__(self):
        return self.proto + ":" + ",".join(s for s in self.__slots__[1:-1] if getattr(self, s))


PIPE_PREFIXES = ("GasPipe",)        # generated from templates, so not in the prototype files by id
VENT_PREFIXES = ("GasVent", "GasPassiveVent", "GasOutletInjector", "GasPort", "GasDualPort", "GasPressure",
                 "GasVolume", "GasMixer", "GasFilter", "GasValve", "GasThermo", "Gas")


NON_BLOCKING_LAYERS = {"None", "Opaque", "GhostImpassable", "BulletImpassable", "InteractImpassable", "DoorPassable",
                       "MobLayer", "SmallMobLayer", "FlyingMobLayer", "TabletopMachineLayer", "MapGrid"}


def classify(db: ProtoDB, proto: str) -> Kind:
    c = db.comps(proto)
    k = Kind()
    k.proto = proto
    for s in Kind.__slots__[1:]:
        setattr(k, s, False)
    k.sides = ()
    if db.current(proto) is None:           # removed by migration.yml when the map loads
        k.clear = True
        return k
    if not db.known(proto):                 # not in the prototype files: guess from the name
        k.clear = proto.startswith(PIPE_PREFIXES)
        k.vent = not k.clear and proto.startswith(VENT_PREFIXES)
        return k
    proto = db.current(proto)
    flaps = proto.startswith("PlasticFlaps")
    fixtures = (c.get("Fixtures") or {}).get("fixtures") or {}
    layers = set()
    for f in fixtures.values():
        if isinstance(f, dict) and f.get("hard", True):
            layers.update(f.get("layer") or ())
    phys = c.get("Physics")
    body = str(phys.get("bodyType", "Static")).lower() if phys else None
    collides = phys is not None and phys.get("canCollide", True) is not False
    blocks_mobs = collides and bool(layers - NON_BLOCKING_LAYERS) and not flaps
    k.firelock = "Firelock" in c
    k.door = "Door" in c and not k.firelock
    light = "PoweredLight" in c or "EmergencyLight" in c
    k.mount = (("WallMount" in c and not blocks_mobs) or light) and not k.door and not k.firelock
    k.mount_interactive = k.mount and not light and (
        not proto.startswith(NON_INTERACTIVE_MOUNTS) or proto.startswith("Signal"))
    k.edge = ("Directional" in proto or "Railing" in proto or "Windoor" in proto) and not k.mount
    # which sides of its tile an edge piece closes (unrotated; (0, -1) = south), from its collision boxes
    sides = set()
    if k.edge and collides:
        for f in fixtures.values():
            try:
                x1, y1, x2, y2 = (float(v) for v in str((f.get("shape") or {}).get("bounds")).split(","))
            except (ValueError, AttributeError):
                continue
            if not f.get("hard", True) or not f.get("layer"):
                continue
            if x2 - x1 >= 0.6 and y2 - y1 <= 0.35:
                sides.add((0, -1) if y1 + y2 < 0 else (0, 1))
            elif y2 - y1 >= 0.6 and x2 - x1 <= 0.35:
                sides.add((-1, 0) if x1 + x2 < 0 else (1, 0))
        if "Windoor" in proto and not sides:
            sides.add((0, -1))
    k.sides = tuple(sides)
    under = "SubFloorHide" in c
    k.item = "Item" in c and not under
    k.spawn = "SpawnPoint" in c or "ContainerSpawnPoint" in c
    k.spawner = any(t in c for t in ("RandomSpawner", "ConditionalSpawner", "EntityTableSpawner", "TimedSpawner"))
    k.vent = any(t in c for t in ("GasVentPump", "GasVentScrubber", "GasPassiveVent", "DisposalUnit", "Drain",
                                  "AtmosDevice"))      # vents, drains, pumps, ports: visible devices in the floor
    if blocks_mobs and not (k.door or k.firelock or k.edge or k.mount or k.item or under or "MobState" in c):
        if "Window" in proto or proto.startswith(("Grille", "ClockworkGrille")):
            k.window = True
        elif "Occluder" in c and (c["Occluder"].get("enabled", True)) or "Wall" in c:
            k.wall = True
        elif "Climbable" in c and "PlaceableSurface" in c and body == "static":
            k.table = True
        elif body == "static" or "EntityStorage" in c:
            k.blocker = True
        else:
            k.item = True       # loose furniture: office chairs, carts ... can be pushed aside, but occupy the tile
    if flaps:
        k.blocker = True        # walkable in the game, but nothing here should be planned through them
    if k.door:
        board = (((c.get("ContainerFill") or {}).get("containers") or {}).get("board") or [None])[0]
        access = (c.get("AccessReader") or {}).get("access")
        if board:
            access = access or (db.comps(board).get("AccessReader") or {}).get("access")
        k.locked = bool(access) or "Locked" in proto
        # shutters / blast doors are driven by buttons; "...Open" variants start open
        k.closed = proto.startswith(("Shutter", "BlastDoor")) and "Open" not in proto
    tags = (c.get("Tag") or {}).get("tags") or ()
    # things a machine may stand on / under without anyone noticing
    k.clear = (under or "Carpet" in tags or light or k.mount and not k.mount_interactive) and not k.vent
    k.powered = "ApcPowerReceiver" in c
    k.depth = (c.get("Sprite") or {}).get("drawdepth")
    return k


# ---- map file -----------------------------------------------------------------------------------------------------
def tile_of(pos):
    return (math.floor(pos[0]), math.floor(pos[1]))


class Entity:
    __slots__ = ("proto", "uid", "pos", "parent", "rot", "start", "end")

    def __init__(self, proto, uid, start):
        self.proto, self.uid, self.start = proto, uid, start
        self.pos = self.parent = None
        self.rot = 0.0
        self.end = start

    @property
    def tile(self):
        return tile_of(self.pos)


class MapFile:
    def __init__(self, path):
        self.path = path
        with open(path, encoding="utf-8", newline="") as f:
            self.text = f.read()
        self.nl = "\r\n" if "\r\n" in self.text else "\n"
        self._parse()

    def _parse(self):
        text = self.text
        m = re.search(r"^grids:\r?\n- (\d+)", text, re.M)
        self.grid = m.group(1)
        self.tilemap = {}
        tm = re.search(r"^tilemap:\r?\n((?:  .*\r?\n)+)", text, re.M)
        for a, b in re.findall(r"^  (\d+): (\S+)", tm.group(1) if tm else "", re.M):
            self.tilemap[int(a)] = b
        self.entities = []
        proto = None
        cur = None
        in_tf = False
        off = 0
        for line in text.splitlines(keepends=True):
            if line.startswith("- proto: "):
                if cur is not None:
                    cur.end = off
                    cur = None
                proto = line[9:].strip()
            elif line.startswith("  - uid: "):
                if cur is not None:
                    cur.end = off
                cur = Entity(proto, int(line[9:]), off)
                self.entities.append(cur)
                in_tf = False
            elif cur is not None:
                if line.startswith("    - type: "):
                    in_tf = line.strip() == "- type: Transform"
                elif in_tf:
                    s = line.strip()
                    if s.startswith("pos: "):
                        x, y = s[5:].split(",")
                        cur.pos = (float(x), float(y))
                    elif s.startswith("parent: "):
                        cur.parent = s[8:].strip()
                    elif s.startswith("rot: "):
                        cur.rot = float(s[5:].split()[0])
                elif line[:1] not in (" ", "\r", "\n"):
                    cur.end = off
                    cur = None
            off += len(line)
        if cur is not None:
            cur.end = off
        self.max_uid = max(e.uid for e in self.entities)
        self._parse_tiles()

    def _parse_tiles(self):
        """Tile id per tile of the main grid."""
        self.tiles = {}
        e = next(e for e in self.entities if str(e.uid) == self.grid)
        block = self.text[e.start:e.end]
        for m in re.finditer(r"ind: (-?\d+),(-?\d+)\r?\n\s+tiles: ([A-Za-z0-9+/=]+)", block):
            cx, cy = int(m.group(1)), int(m.group(2))
            data = base64.b64decode(m.group(3))
            size = len(data) // (CHUNK * CHUNK)
            for k in range(CHUNK * CHUNK):
                tid = struct.unpack_from("<i", data, k * size)[0]
                if tid:
                    self.tiles[(cx * CHUNK + k % CHUNK, cy * CHUNK + k // CHUNK)] = self.tilemap.get(tid, str(tid))

    def on_grid(self):
        return [e for e in self.entities if e.parent == self.grid and e.pos is not None]

    # ---- editing: collected first, applied in one pass by commit() ----
    def remove(self, ents):
        self._removed = getattr(self, "_removed", []) + list(ents)

    def add(self, proto, tile, rot=0.0, extra=""):
        self.max_uid += 1
        self._added = getattr(self, "_added", []) + [(proto, self.max_uid, tile, rot, extra)]
        return self.max_uid

    def add_raw(self, proto, components):
        """Adds an entity with ready-made component yaml (the lines below 'components:', Transform included)."""
        self.max_uid += 1
        self._added = getattr(self, "_added", []) + [(proto, self.max_uid, None, 0.0, components)]
        return self.max_uid

    def commit(self):
        nl = self.nl
        text = self.text
        removed = getattr(self, "_removed", [])
        for e in sorted(removed, key=lambda e: -e.start):
            text = text[:e.start] + text[e.end:]
        # drop prototype blocks that became empty
        text = re.sub(r"^- proto: \S+\r?\n  entities:\r?\n(?=- proto: |\S)", "", text, flags=re.M)
        added = getattr(self, "_added", [])
        for proto, uid, tile, rot, extra in added:
            entry = f"  - uid: {uid}{nl}    components:{nl}"
            if tile is not None:
                entry += f"    - type: Transform{nl}      parent: {self.grid}{nl}"
                if rot:
                    entry += f"      rot: {rot!r} rad{nl}"
                entry += f"      pos: {tile[0] + 0.5},{tile[1] + 0.5}{nl}"
            entry += extra.replace("\r\n", "\n").replace("\n", nl)
            head = f"- proto: {proto}{nl}  entities:{nl}"
            idx = text.find(nl + head)
            if idx != -1:
                # append at the end of the existing block
                at = idx + len(nl) + len(head)
                m = re.compile(r"^(?!  )", re.M).search(text, at)
                at = m.start() if m else len(text)
                text = text[:at] + entry + text[at:]
                continue
            blocks = [(m.start(), m.group(1)) for m in re.finditer(r"^- proto: (\S+)", text, re.M)]
            at = None
            for start, name in blocks:
                if name != '""' and name > proto:    # the engine sorts blocks ordinally
                    at = start
                    break
            if at is None:
                m = re.compile(r"^\S", re.M).search(text, blocks[-1][0] + 1)
                at = m.start() if m else len(text)
            text = text[:at] + head + entry + text[at:]
        count = len(re.findall(r"^  - uid: \d+", text, re.M))
        text = re.sub(r"^(  entityCount: )\d+", lambda m: m.group(1) + str(count), text, count=1, flags=re.M)
        self.text = text
        self._removed, self._added = [], []

    def save(self):
        with open(self.path, "w", encoding="utf-8", newline="") as f:
            f.write(self.text)


# ---- grid view ----------------------------------------------------------------------------------------------------
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
RING = ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))


class Grid:
    def __init__(self, mf: MapFile, db: ProtoDB, ignore=()):
        self.mf, self.db = mf, db
        self.kinds = {}
        self.at = defaultdict(list)      # tile -> [(Kind, Entity)]
        ignore = set(id(e) for e in ignore)
        for e in mf.on_grid():
            if id(e) in ignore:
                continue
            self.at[e.tile].append((self.kind(e.proto), e))
        self.tiles = mf.tiles
        self._flags = {}
        # closed sides per tile from directional windows and railings (windoors are handled as doors)
        self.sides = defaultdict(set)
        for t, l in self.at.items():
            for k, e in l:
                if k.sides and not k.door:
                    q = int(round(e.rot / (math.pi / 2))) % 4
                    for d in k.sides:
                        for _ in range(q):
                            d = (-d[1], d[0])           # quarter turn counter-clockwise
                        self.sides[t].add(d)

    def fenced(self, t, d):
        """A directional window or railing stands between tile t and its neighbour in direction d."""
        return d in self.sides.get(t, ()) or (-d[0], -d[1]) in self.sides.get((t[0] + d[0], t[1] + d[1]), ())

    def kind(self, proto):
        k = self.kinds.get(proto)
        if k is None:
            k = self.kinds[proto] = classify(self.db, proto)
        return k

    def has(self, t, attr):
        key = (t, attr)
        v = self._flags.get(key)
        if v is None:
            v = self._flags[key] = any(getattr(k, attr) for k, _ in self.at.get(t, ()))
        return v

    def invalidate(self, t):
        for key in [k for k in self._flags if k[0] == t]:
            del self._flags[key]

    def floor(self, t):
        return t in self.tiles

    def solid(self, t):
        """Walls and full windows: nothing passes."""
        return not self.floor(t) or self.has(t, "wall") or self.has(t, "window")

    def walkable(self, t):
        """A person can stand here (doors count as not walkable; see passable())."""
        if self.solid(t) or self.has(t, "table") or self.has(t, "blocker") or self.has(t, "door"):
            return False
        return True

    def door_open_for_all(self, t):
        ds = [k for k, _ in self.at.get(t, ()) if k.door]
        return bool(ds) and not any(k.locked or k.closed for k in ds) and not self.solid(t)

    def protos(self, t):
        return [k.proto for k, _ in self.at.get(t, ())]

    def flood(self, seeds, through_open_doors=True, through_locked_doors=False, limit=None, bound=None):
        seen = set(s for s in seeds if self.walkable(s))
        frontier = list(seen)
        while frontier:
            t = frontier.pop()
            for dx, dy in N4:
                n = (t[0] + dx, t[1] + dy)
                if n in seen or (bound is not None and n not in bound) or self.fenced(t, (dx, dy)):
                    continue
                if self.walkable(n):
                    pass
                elif self.has(n, "door") and not self.solid(n) and not self.has(n, "table") and (
                        through_locked_doors or through_open_doors and self.door_open_for_all(n)):
                    pass
                else:
                    continue
                seen.add(n)
                frontier.append(n)
                if limit and len(seen) >= limit:
                    return seen
        return seen

    def room(self, t):
        """The room a tile belongs to: everything connected without passing a door, across tables and furniture."""
        if self.solid(t) or self.has(t, "door") and not self.has(t, "table"):
            return set()
        seen = {t}
        frontier = [t]
        while frontier:
            c = frontier.pop()
            for dx, dy in N4:
                n = (c[0] + dx, c[1] + dy)
                if n in seen or self.solid(n) or self.has(n, "door") and not self.has(n, "table") or \
                        self.fenced(c, (dx, dy)):
                    continue                    # shutters over a counter do not split a room
                seen.add(n)
                frontier.append(n)
                if len(seen) > 4000:
                    return seen
        return seen
