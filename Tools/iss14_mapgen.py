#!/usr/bin/env python3
"""iss14: station map generator library.

A station is described as rectangular rooms plus a small ASCII drawing per room (furniture, doors, windows, wall
mounts). Everything a mapper normally does by hand afterwards is derived from that description:

 * walls (reinforced around secure rooms), airlocks with firelocks, windows on grilles
 * lights, APC, air alarm, fire alarm, vents, scrubbers, air sensors, cameras and nav beacons per room
 * power: HV from the SMES bank to the substations, MV from each substation to its APCs, LV inside every room
   until each powered device is in range of a cable
 * atmos: distro (primary pipe layer) and waste (secondary layer) trees to every vent and scrubber
 * disposals: a directed pipe tree from every disposal unit to the outlet
 * device links (air alarms -> vents/scrubbers/sensors, fire alarms -> firelocks), decals

It also checks its own work (unknown prototypes, stacked furniture, unreachable rooms, unpowered devices, loose
pipes) before writing a normal format 7 map file. See Tools/iss14_gen_kepler.py for a station built with it.
"""
import base64, hashlib, heapq, math, os, pickle, struct, tempfile
from collections import defaultdict, deque

import yaml

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DIRS = {"S": (0, -1), "E": (1, 0), "N": (0, 1), "W": (-1, 0)}
ORDER = "SENW"                       # quarter turns counter-clockwise; rotation 0 faces south
ROT = {"S": None, "E": "1.5707963267948966 rad", "N": "3.141592653589793 rad", "W": "-1.5707963267948966 rad"}
OPP = {"N": "S", "S": "N", "E": "W", "W": "E"}
DIAG = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]


def step(t, d, n=1):
    return (t[0] + DIRS[d][0] * n, t[1] + DIRS[d][1] * n)


def turn(d, quarters):
    return ORDER[(ORDER.index(d) + quarters) % 4]


def dir_between(a, b):
    for d, (dx, dy) in DIRS.items():
        if (a[0] + dx, a[1] + dy) == b:
            return d
    raise ValueError(f"{a} and {b} are not neighbours")


# ---- prototypes ---------------------------------------------------------------------------------------------------
class _Loader(getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
    pass


def _any_tag(loader, suffix, node):
    if isinstance(node, yaml.MappingNode):
        return loader.construct_mapping(node, deep=True)
    if isinstance(node, yaml.SequenceNode):
        return loader.construct_sequence(node, deep=True)
    return loader.construct_scalar(node)


_Loader.add_multi_constructor("!", _any_tag)

MOB_PASSABLE_LAYERS = {"None", "Opaque", "GhostImpassable", "BulletImpassable", "InteractImpassable", "DoorPassable",
                       "MobLayer", "SmallMobLayer", "FlyingMobLayer", "TabletopMachineLayer", "MapGrid"}


# spawners that turn into furniture, and things nothing else should be put on
ALSO_BLOCKING = {"CrateFilledSpawner", "CrateEmptySpawner", "RandomArcade", "AltarSpawner", "hydroponicsTray",
                 "CryogenicSleepUnitSpawnerLateJoin", "CryogenicSleepUnitSpawner", "OperatingTable", "StasisBed",
                 "PottedPlantRandom", "PottedPlantRandomPlastic", "RandomVending", "RandomVendingDrinks",
                 "RandomVendingSnacks", "SalvageMagnet"}


class ProtoDB:
    """Entity prototypes with their inherited components, so the generator knows what needs power or blocks a tile."""

    def __init__(self, root=ROOT):
        self.raw, self.tiles, self.decals = {}, set(), set()
        self._resolved = {}
        base = os.path.join(root, "Resources", "Prototypes")
        files = []
        for d, _, names in os.walk(base):
            for n in names:
                if n.endswith(".yml"):
                    p = os.path.join(d, n)
                    files.append((p, os.path.getmtime(p), os.path.getsize(p)))
        files.sort()
        key = hashlib.sha1(("mapgen1" + repr(files)).encode()).hexdigest()[:16]
        cache = os.path.join(tempfile.gettempdir(), f"iss14_mapgen_{key}.pkl")
        if os.path.exists(cache):
            with open(cache, "rb") as f:
                self.raw, self.tiles, self.decals = pickle.load(f)
            return
        for path, _, _ in files:
            with open(path, encoding="utf-8-sig") as f:
                text = f.read()
            if "type: entity" not in text and "type: tile" not in text and "type: decal" not in text:
                continue
            try:
                docs = yaml.load(text, Loader=_Loader)
            except yaml.YAMLError:
                continue
            for doc in docs or ():
                if not isinstance(doc, dict) or "id" not in doc:
                    continue
                if doc.get("type") == "tile":
                    self.tiles.add(str(doc["id"]))
                elif doc.get("type") == "decal":
                    self.decals.add(str(doc["id"]))
                elif doc.get("type") == "entity":
                    comps = {c["type"]: c for c in doc.get("components") or () if isinstance(c, dict) and "type" in c}
                    # "id: !type:CreateVariants { values: [A, B, C] }" defines several prototypes at once
                    ids = doc["id"]
                    ids = (ids.get("values") or []) if isinstance(ids, dict) else [ids]
                    for i, one in enumerate(ids):
                        parents = doc.get("parent") or []
                        if isinstance(parents, dict):
                            seq = parents.get("sequences") or [[v] for v in parents.get("values") or ()]
                            parents = seq[i] if i < len(seq) else []
                        if isinstance(parents, str):
                            parents = [parents]
                        self.raw[str(one)] = ([str(x) for x in parents if not isinstance(x, (dict, list))], comps,
                                              bool(doc.get("abstract")))
        with open(cache, "wb") as f:
            pickle.dump((self.raw, self.tiles, self.decals), f)

    def known(self, proto):
        return proto in self.raw and not self.raw[proto][2]

    def comps(self, proto):
        got = self._resolved.get(proto)
        if got is None:
            parents, own, _ = self.raw.get(proto, ((), {}, False))
            got = {}
            for p in parents:
                for t, c in self.comps(p).items():
                    got[t] = {**got[t], **c} if t in got else c
            for t, c in own.items():
                got[t] = {**got[t], **c} if t in got else c
            self._resolved[proto] = got
        return got

    def has(self, proto, comp):
        return comp in self.comps(proto)

    def powered(self, proto):
        """Needs an LV cable in range."""
        c = self.comps(proto)
        return "ApcPowerReceiver" in c and "ExtensionCableReceiver" in c

    def blocks(self, proto):
        """Stands in the way of a mob (machines, tables, lockers ...), i.e. only one of these per tile."""
        if proto in ALSO_BLOCKING:
            return True
        c = self.comps(proto)
        phys = c.get("Physics")
        if phys is None or phys.get("canCollide", True) is False:
            return False
        if "Door" in c or "Firelock" in c or "Item" in c or "MobState" in c or "SubFloorHide" in c:
            return False
        if "WallMount" in c or "Directional" in proto or "Windoor" in proto or "Railing" in proto:
            return False
        if "PlasticFlaps" in proto or "Catwalk" in proto:
            return False
        layers = set()
        for f in ((c.get("Fixtures") or {}).get("fixtures") or {}).values():
            if isinstance(f, dict) and f.get("hard", True):
                layers.update(f.get("layer") or ())
        if not layers - MOB_PASSABLE_LAYERS:
            return False
        body = str(phys.get("bodyType", "Static")).lower()
        return body == "static" or "EntityStorage" in c or "MachineLayer" in layers or "WallLayer" in layers


# ---- data ---------------------------------------------------------------------------------------------------------
class Ent:
    __slots__ = ("uid", "proto", "x", "y", "rot", "comps", "name", "room")

    def __init__(self, uid, proto, x, y, rot, comps, name):
        self.uid, self.proto, self.x, self.y, self.rot, self.comps, self.name = uid, proto, x, y, rot, comps, name
        self.room = None

    @property
    def tile(self):
        return (math.floor(self.x), math.floor(self.y))


class Room:
    def __init__(self, name, x0, y0, x1, y1, **kw):
        self.name, self.x0, self.y0, self.x1, self.y1 = name, x0, y0, x1, y1
        self.floor = kw.pop("floor", "FloorSteel")
        self.kind = kw.pop("kind", "room")          # room | corridor | maint | airlock | chamber
        self.dept = kw.pop("dept", "General")       # camera network / colours
        self.secure = kw.pop("secure", False)       # reinforced walls
        self.beacon = kw.pop("beacon", None)        # DefaultStationBeacon<...> suffix
        self.art = kw.pop("art", None)
        self.legend = kw.pop("legend", None) or {}
        self.air = kw.pop("air", True)
        self.auto = kw.pop("auto", True)            # lights, APC, alarms, vents
        self.camera = kw.pop("camera", None)        # None: by kind
        self.apc = kw.pop("apc", True)
        self.vents = kw.pop("vents", None)          # None: by size, 0: none
        self.light = kw.pop("light", None)          # light prototype override
        self.trim = kw.pop("trim", None)            # decal colour along the walls
        if kw:
            raise TypeError(f"room {name}: unknown options {sorted(kw)}")
        self.apc_tile = self.apc_ent = None
        self.vent_ents, self.scrub_ents, self.sensor_ents, self.firelock_ents = [], [], [], []
        self.doors = []

    @property
    def w(self):
        return self.x1 - self.x0 + 1

    @property
    def h(self):
        return self.y1 - self.y0 + 1

    @property
    def area(self):
        return self.w * self.h

    def tiles(self):
        return [(x, y) for x in range(self.x0, self.x1 + 1) for y in range(self.y0, self.y1 + 1)]

    def has(self, t):
        return self.x0 <= t[0] <= self.x1 and self.y0 <= t[1] <= self.y1

    @property
    def center(self):
        return (self.x0 + self.w // 2, self.y0 + self.h // 2)


class PipeNet:
    def __init__(self, name, layer, color):
        self.name, self.layer, self.color = name, layer, color
        self.edges = set()          # frozenset({a, b}) of neighbouring tiles
        self.pipes = set()          # tiles that get a pipe piece
        self.devices = set()        # tiles where a device is the node (vents, pump ports ...)

    def dirs(self, t):
        return {d for d in DIRS if frozenset((t, step(t, d))) in self.edges}

    def link(self, a, b):
        dir_between(a, b)
        self.edges.add(frozenset((a, b)))

    def component(self, root):
        seen, q = {root}, deque([root])
        while q:
            t = q.popleft()
            for d in self.dirs(t):
                n = step(t, d)
                # a device is a leaf: gas does not pass "through" it inside one net
                if n not in seen:
                    seen.add(n)
                    if n not in self.devices:
                        q.append(n)
        return seen


INTERCOM = {"Command": "Command", "Engineering": "Engineering", "Medical": "Medical", "Science": "Science",
            "Security": "Security", "Service": "Service", "Supply": "Supply"}
LIGHT_PROTOS = ("Poweredlight", "PoweredSmallLight", "PoweredLED", "PoweredDim", "PoweredWarm", "EmergencyLight")
CAMERA = {"Command": "Command", "Engineering": "Engineering", "Medical": "Medical", "Science": "Science",
          "Security": "Security", "Service": "Service", "Supply": "Supply", "General": "General"}


class Gen:
    def __init__(self, name, station_id, db=None):
        self.name, self.station_id = name, station_id
        self.db = db or ProtoDB()
        self.rooms, self.room_at = [], {}
        self.floor = {}             # every grid tile -> tile prototype
        self.walls = {}             # tile -> "wall" | "rwall" | "window:<proto>"
        self.doors = {}             # tile -> prototype
        self.door_opts = {}
        self.outside = set()        # lattice / plating tiles in space (catwalks, solars)
        self.ents = []
        self._uid = 3
        self.blocked = {}           # tile -> blocking entity prototype
        self.reserved = set()       # keep free: in front of doors, walkways
        self.slots = {}             # (wall tile, direction into the room) -> what hangs there
        self.atmos_at = defaultdict(set)    # tile -> pipe layers taken by a device
        self.cables = {"lv": set(), "mv": set(), "hv": set(), "hvgen": set(), "hvsol": set()}
        self.nets = {}
        self.terminals = []         # (terminal tile, facing)
        self.decals = defaultdict(list)
        self.fix_gas = {}           # chamber tile -> marker prototype
        self.no_air = set()
        self.substations = []       # (tile, name)
        self.hv_root = None
        self.disposal_units, self.disposal_out = [], None       # disposal_out: (outlet tile, direction)
        self.problems = []
        self.firelock_lines = []
        self.after_doors = []       # callbacks that need the door entities (signal links)
        self.door_ents = {}
        self._mv_trees = {}
        self._smes_tiles = set()
        self._hv_keepout = set()
        self.distro_root = self.waste_root = None
        self.net("distro", 0, "#0055CCFF")
        self.net("waste", 1, "#990000FF")

    # ---- geometry -------------------------------------------------------------------------------------------
    def room(self, name, x0, y0, x1, y1, **kw):
        r = Room(name, x0, y0, x1, y1, **kw)
        if r.kind == "maint":
            r.floor = kw.get("floor", "Plating")
        for t in r.tiles():
            if t in self.room_at:
                raise ValueError(f"{name} overlaps {self.room_at[t].name} at {t}")
            self.room_at[t] = r
            self.floor[t] = r.floor
        self.rooms.append(r)
        return r

    def by_name(self, name):
        for r in self.rooms:
            if r.name == name:
                return r
        raise KeyError(name)

    def finalize_walls(self):
        """Every tile around a room that is not a room becomes a wall, reinforced next to secure rooms."""
        interior = set(self.room_at)
        for (x, y) in interior:
            for dx, dy in DIAG:
                t = (x + dx, y + dy)
                if t not in interior:
                    self.walls.setdefault(t, "wall")
                    if self.room_at[(x, y)].secure:
                        self.walls[t] = "rwall"
        for t in self.walls:
            self.floor[t] = "Plating"

    def is_wall(self, t, solid_only=False):
        w = self.walls.get(t)
        return w is not None and (not solid_only or not w.startswith("window"))

    def interior(self, t):
        return t in self.room_at and t not in self.blocked

    def space_side(self, t):
        for d in DIRS:
            if step(t, d) not in self.floor:
                return d
        return None

    def door(self, x, y, proto, firelock=None, name=None):
        t = (x, y)
        if t not in self.walls:
            raise ValueError(f"door {proto} at {t}: not a wall tile")
        sides = [d for d in DIRS if step(t, d) in self.room_at]
        if not any(OPP[d] in sides for d in sides) and "Shuttle" not in proto and "External" not in proto:
            raise ValueError(f"door {proto} at {t}: needs floor on two opposite sides")
        del self.walls[t]
        self.doors[t] = proto
        self.door_opts[t] = (firelock, name)
        for d in sides:
            self.reserved.add(step(t, d))

    def window(self, x0, y0, x1=None, y1=None, proto=None):
        x1 = x0 if x1 is None else x1
        y1 = y0 if y1 is None else y1
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                if (x, y) in self.walls:
                    self.walls[(x, y)] = "window:" + (proto or "ReinforcedWindow")

    def counter(self, x, y, public_side, windoor=None, table="TableReinforced", item=None):
        """A serving hatch: the wall tile becomes a table with a windoor towards the staff side."""
        t = (x, y)
        if t not in self.walls:
            raise ValueError(f"counter at {t}: not a wall tile")
        del self.walls[t]
        staff = self.room_at.get(step(t, OPP[public_side]))
        self.floor[t] = staff.floor if staff else "FloorSteel"
        self.room_at[t] = staff or self.room_at[step(t, public_side)]
        self.add(table, x, y)
        if windoor:
            self.add(windoor, x, y, OPP[public_side])
        if item:
            self.add(item, x, y)
        self.reserved.add(step(t, public_side))
        self.reserved.add(step(t, OPP[public_side]))

    def lattice(self, x0, y0, x1, y1, tile="Lattice"):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                if (x, y) not in self.floor:
                    self.floor[(x, y)] = tile
                    self.outside.add((x, y))

    # ---- entities -------------------------------------------------------------------------------------------
    def add(self, proto, x, y, rot=None, comps="", name=None, offset=(0.0, 0.0), block=None):
        if rot is not None and rot not in ROT:
            raise ValueError(f"{proto}: bad direction {rot!r}")
        if rot and (self.db.comps(proto).get("Transform") or {}).get("noRot"):
            rot = None                               # the engine refuses a rotation on these
        e = Ent(self._uid, proto, x + 0.5 + offset[0], y + 0.5 + offset[1], rot, comps, name)
        self._uid += 1
        e.room = self.room_at.get((x, y))
        self.ents.append(e)
        if block if block is not None else self.db.blocks(proto):
            if (x, y) in self.blocked and block is None:
                self.problems.append(f"{proto} and {self.blocked[(x, y)]} both block {(x, y)}")
            self.blocked[(x, y)] = proto
        return e

    def mount(self, proto, wall, into, comps="", name=None):
        """Something hanging on a wall tile, facing the room in direction `into`."""
        if (wall, into) in self.slots:
            raise ValueError(f"{proto}: wall {wall} already carries {self.slots[(wall, into)]}")
        self.slots[(wall, into)] = proto
        e = self.add(proto, wall[0], wall[1], into, comps, name, block=False)
        e.room = self.room_at.get(step(wall, into))
        return e

    @staticmethod
    def link(source, targets, ports):
        """Signal links: `source` (button, lever, timer) drives `targets` through (source port, sink port) pairs."""
        out = "    - type: DeviceLinkSource\n      linkedPorts:\n"
        for t in targets:
            out += f"        {t.uid}:\n" + "".join(f"        - - {a}\n          - {b}\n" for a, b in ports)
        source.comps += out

    def sign(self, proto, door, towards, comps=""):
        """Hang something on the wall beside a door, on the side facing `towards` (N/E/S/W from the door)."""
        for side in (turn(towards, 1), turn(towards, -1)):
            for n in (1, 2):
                w = step(door, side, n)
                if self.walls.get(w) in ("wall", "rwall") and (w, towards) not in self.slots \
                        and step(w, towards) in self.room_at:
                    return self.mount(proto, w, towards, comps)
        self.problems.append(f"no wall beside the door at {door} for {proto}")
        return None

    def _trims(self):
        """A coloured line along the walls of rooms that ask for one (corridors by department)."""
        for r in self.rooms:
            if not r.trim:
                continue
            for t in r.tiles():
                for d in DIRS:
                    n = step(t, d)
                    if n in self.walls or n in self.doors:
                        self.decal(f"BrickTileWhiteLine{d}", t[0], t[1], r.trim)

    def decal(self, did, x, y, color=None, angle=None, z=0):
        self.decals[(did, color, angle, z)].append((x, y))

    def net(self, name, layer, color):
        self.nets[name] = PipeNet(name, layer, color)
        return self.nets[name]

    # ---- room drawings --------------------------------------------------------------------------------------
    def apply_art(self, r, defaults):
        rows = [ln for ln in r.art.split("\n") if ln.strip()]
        if len(rows) != r.h + 2 or any(len(ln) != r.w + 2 for ln in rows):
            got = f"{len(rows)} rows of {sorted({len(ln) for ln in rows})}"
            raise ValueError(f"{r.name}: drawing must be {r.h + 2} rows of {r.w + 2} characters, got {got}")
        legend = {**defaults, **r.legend}
        for ri, line in enumerate(rows):
            for ci, ch in enumerate(line):
                x, y = r.x0 - 1 + ci, r.y1 + 1 - ri
                if ch in "#. ":
                    continue
                if ch not in legend:
                    raise ValueError(f"{r.name}: no legend for {ch!r}")
                spec = legend[ch]
                border = not r.has((x, y))
                if border:
                    self._art_border(r, (x, y), spec)
                else:
                    for one in (spec if isinstance(spec, (list, tuple)) else [spec]):
                        self._art_item(r, (x, y), one)

    def _art_border(self, r, t, spec):
        into = next((d for d in DIRS if r.has(step(t, d))), None)
        if into is None:
            raise ValueError(f"{r.name}: {spec} drawn on a corner at {t}")
        if isinstance(spec, tuple) and spec[0] == "COUNTER":
            if t in self.walls:
                self.counter(t[0], t[1], OPP[into] if spec[1] == "out" else into, *spec[2:])
            return
        if isinstance(spec, (list, tuple)):
            for one in spec:
                self._art_border(r, t, one)
            return
        if "Window" in spec and "Directional" not in spec:
            self.window(t[0], t[1], proto=spec)
        elif self.db.has(spec, "Door") and "Windoor" not in spec:
            if t in self.doors:
                if self.doors[t] != spec:
                    raise ValueError(f"{r.name}: door at {t} drawn twice ({self.doors[t]} / {spec})")
            else:
                self.door(t[0], t[1], spec)
        else:
            if t not in self.walls:
                raise ValueError(f"{r.name}: {spec} needs a wall at {t}")
            self.mount(spec, t, into)

    def _art_item(self, r, t, spec):
        proto, _, facing = spec.partition("@")
        offset = (0.0, 0.0)
        if facing and facing[0] in "+-":            # "Proto@+0.2,-0.1": nudge an item on its tile
            ox, oy = facing.split(",")
            offset, facing = (float(ox), float(oy)), ""
        self._pending.append((r, t, proto, facing or None, offset))

    def _resolve_facing(self, t, proto, facing):
        if facing in ROT:
            return facing
        seat = proto.startswith(("Chair", "ComfyChair", "Stool", "Bench", "ChairOffice"))
        if seat:
            for d in "NESW":
                if self._furniture.get(step(t, d), "").startswith(("Table", "Computer", "computer")):
                    return d
        backed = seat or proto.startswith(("Computer", "computer", "Sink", "Toilet", "Urinal", "VendingMachine",
                                           "Fax", "Dresser", "Bookshelf", "Locker", "Closet", "Suit", "Cryo",
                                           "Stasis", "Medical", "WaterCooler", "Arcade", "RandomArcade", "Slot",
                                           "Jukebox", "Morgue", "Crematorium", "Wardrobe", "ATM"))
        if backed:
            for d in "NESW":
                if self.is_wall(step(t, d)) and step(t, OPP[d]) in self.room_at:
                    return OPP[d]
        return None

    # ---- automatic furnishing -------------------------------------------------------------------------------
    def wall_slots(self, r, solid=True):
        """(wall tile, direction into the room, floor tile in front) around a room."""
        out = []
        for t in r.tiles():
            for d in DIRS:
                w = step(t, d)
                if w in self.walls and (not solid or not self.walls[w].startswith("window")):
                    if (w, OPP[d]) not in self.slots:
                        out.append((w, OPP[d], t))
        return out

    def _door_dist(self, r, t):
        return min((abs(t[0] - d[0]) + abs(t[1] - d[1]) for d in r.doors), default=99)

    def auto_room(self, r):
        if not r.auto:
            return
        small = r.kind in ("maint", "airlock") or r.area <= 9
        # APC and alarms hang next to a door where people look for them
        def take(proto, name=None, comps="", avoid=()):
            best = None
            for w, into, front in self.wall_slots(r):
                dd = self._door_dist(r, w)
                score = (front in self.blocked, abs(dd - 2), self.space_side(w) is not None, w)
                if w in avoid:
                    continue
                if best is None or score < best[0]:
                    best = (score, w, into)
            if best is None:
                self.problems.append(f"{r.name}: no wall left for {proto}")
                return None
            return self.mount(proto, best[1], best[2], comps, name)

        if r.apc:
            e = take("APCBasic", f"{r.name} APC")
            if e:
                r.apc_ent, r.apc_tile = e, e.tile
        if r.kind != "airlock":
            r.alarm_ent = take("AirAlarm")
            if r.kind == "corridor" or r.area >= 40:
                r.fire_ent = take("FireAlarm")
            if r.kind == "corridor" or (r.kind == "room" and r.area >= 70):
                take("ExtinguisherCabinetFilled")
            if r.kind == "corridor" and r.dept == "General":
                take("IntercomCommon")
            elif r.kind in ("room", "corridor") and r.area >= 40 and r.dept in INTERCOM:
                take("Intercom" + INTERCOM[r.dept])
        self._lights(r, small)
        self._vents(r)
        if r.camera if r.camera is not None else (r.kind in ("room", "corridor") and r.area >= 12):
            self._camera(r)
        if r.beacon:
            t = self._free_near(r, r.center, allow_reserved=True)
            self.add("DefaultStationBeacon" + r.beacon, t[0], t[1], block=False)

    def _lights(self, r, small):
        proto = r.light or ("PoweredSmallLight" if small else "Poweredlight")
        radius = 3.6 if "Small" in proto else 4.6
        cands = [(w, into, f) for w, into, f in self.wall_slots(r)]
        todo = set(r.tiles())
        chosen = []
        while todo and cands:
            def gain(c):
                f = c[2]
                cover = sum(1 for t in todo if (t[0] - f[0]) ** 2 + (t[1] - f[1]) ** 2 <= radius * radius)
                apart = min((abs(f[0] - o[0]) + abs(f[1] - o[1]) for o in chosen), default=9)
                return (cover, min(apart, 9), -abs(f[0] - r.center[0]) - abs(f[1] - r.center[1]), c[0])
            best = max(cands, key=gain)
            g = gain(best)
            if g[0] < max(2, min(6, len(r.tiles()) // 4)):
                break
            w, into, f = best
            self.slots[(w, into)] = proto
            self.add(proto, f[0], f[1], into, block=False)
            chosen.append(f)
            todo = {t for t in todo if (t[0] - f[0]) ** 2 + (t[1] - f[1]) ** 2 > radius * radius}
            cands = [c for c in cands if c[0] != w and (c[0], c[1]) not in self.slots]
        if r.kind == "corridor":
            # battery backed lights between the normal ones
            for i, (w, into, f) in enumerate(sorted(self.wall_slots(r), key=lambda c: (c[2], c[1]))):
                if all(abs(f[0] - o[0]) + abs(f[1] - o[1]) >= 3 for o in chosen) and i % 9 == 4:
                    self.slots[(w, into)] = "EmergencyLight"
                    self.add("EmergencyLight", f[0], f[1], into, block=False)
                    chosen.append(f)

    def _free(self, r, t, allow_reserved=False):
        if any(t in n.pipes or t in n.devices for n in self.nets.values()):
            return False
        return (r.has(t) and self.room_at.get(t) is r and t not in self.blocked and not self.atmos_at[t]
                and (allow_reserved or t not in self.reserved) and t not in self._taken)

    def _free_near(self, r, want, allow_reserved=False):
        best = None
        for t in r.tiles():
            if self._free(r, t, allow_reserved):
                d = (t[0] - want[0]) ** 2 + (t[1] - want[1]) ** 2
                if best is None or d < best[0]:
                    best = (d, t)
        if best is None:
            return self._free_near(r, want, True) if not allow_reserved else want
        return best[1]

    def _vents(self, r):
        n = r.vents
        if n is None:
            if r.kind in ("airlock", "chamber") or r.area < 4:
                n = 0
            elif r.kind == "maint":
                n = max(1, max(r.w, r.h) // 22)
            elif r.kind == "corridor":
                n = max(1, round(max(r.w, r.h) / 11))
            else:
                n = 1 if r.area < 70 else 2 if r.area < 150 else 3
        horiz = r.w >= r.h
        length = r.w if horiz else r.h
        for i in range(n):
            a, b = (i + 0.3) / n, (i + 0.72) / n
            for frac, kind in ((a, "vent"), (b, "scrub")):
                along = int(frac * length)
                want = (r.x0 + along, r.center[1]) if horiz else (r.center[0], r.y0 + along)
                t = self._free_near(r, want)
                self._taken.add(t)
                if kind == "vent":
                    e = self.add("GasVentPump", t[0], t[1], block=False)
                    self.atmos_at[t].add(0)
                    self.nets["distro"].devices.add(t)
                    r.vent_ents.append(e)
                else:
                    e = self.add("GasVentScrubberAlt1", t[0], t[1], block=False)
                    self.atmos_at[t].add(1)
                    self.nets["waste"].devices.add(t)
                    r.scrub_ents.append(e)
        if n and r.kind != "maint":
            t = self._free_near(r, r.center)
            self._taken.add(t)
            r.sensor_ents.append(self.add("AirSensor", t[0], t[1], block=False))

    def _camera(self, r):
        slots = self.wall_slots(r)
        if not slots:
            return
        cx, cy = r.center
        # in a corner-ish spot, looking across the room
        w, into, f = max(slots, key=lambda c: (abs(c[2][0] - cx) + abs(c[2][1] - cy), c[0]))
        self.slots[(w, into)] = "camera"
        net = CAMERA.get(r.dept, "General")
        self.add(f"SurveillanceCamera{net}", f[0], f[1], OPP[into], block=False, comps=(
            f"    - type: SurveillanceCamera\n      nameSet: True\n      id: {r.name}\n"
            f"      setupAvailableNetworks:\n      - SurveillanceCamera{net}\n"))

    # ---- routing --------------------------------------------------------------------------------------------
    def tile_kind(self, t):
        if t in self.doors:
            return "door"
        if t in self.walls:
            return "wall"
        r = self.room_at.get(t)
        if r is not None:
            return r.kind
        if t in self.outside:
            return "outside"
        return None

    def route(self, start, goal, cost, forbidden=()):
        """Cheapest 4-connected path from `start` to any tile for which goal(t) holds. cost(kind, tile) -> float
        or None when a tile cannot be used."""
        dist, prev, heap = {start: 0.0}, {}, [(0.0, start)]
        while heap:
            d, t = heapq.heappop(heap)
            if d > dist.get(t, 1e18):
                continue
            if t != start and goal(t):
                path = [t]
                while t != start:
                    t = prev[t]
                    path.append(t)
                return path[::-1]
            for dd in DIRS:
                n = step(t, dd)
                if n in forbidden and not goal(n):
                    continue
                k = self.tile_kind(n)
                c = cost(k, n) if k else None
                if c is None:
                    continue
                # a slight preference for straight runs
                if t in prev and dir_between(prev[t], t) != dd:
                    c += 0.2
                if d + c < dist.get(n, 1e18):
                    dist[n] = d + c
                    prev[n] = t
                    heapq.heappush(heap, (d + c, n))
        return None

    COST_CABLE = {"corridor": 1.0, "maint": 0.8, "room": 2.0, "door": 1.2, "wall": 6.0, "airlock": 2.0,
                  "chamber": 9.0, "outside": 3.0}
    COST_PIPE = {"corridor": 1.0, "maint": 0.9, "room": 2.5, "door": 1.5, "wall": 7.0, "airlock": 4.0,
                 "outside": 6.0}

    def cable_tree(self, kind, roots, points, cost=None, forbidden=()):
        net = self.cables[kind]
        table = cost or self.COST_CABLE
        comp = set(roots)
        net |= comp
        q = deque(comp)
        while q:
            t = q.popleft()
            for d in DIRS:
                n = step(t, d)
                if n in net and n not in comp and n not in forbidden:
                    comp.add(n)
                    q.append(n)
        root = next(iter(roots))
        for p in sorted(points, key=lambda p: abs(p[0] - root[0]) + abs(p[1] - root[1])):
            if p in comp:
                continue
            path = self.route(p, lambda t: t in comp, lambda k, t: table.get(k), forbidden)
            if path is None:
                self.problems.append(f"{kind} cable: cannot reach {p}")
                continue
            comp.update(path)
            net.update(path)

    def pipe_run(self, net, *points):
        """Straight pipe runs through the given corner points."""
        n = self.nets[net]
        for a, b in zip(points, points[1:]):
            if a[0] != b[0] and a[1] != b[1]:
                raise ValueError(f"pipe run {a} -> {b} is not straight")
            dx = (b[0] > a[0]) - (b[0] < a[0])
            dy = (b[1] > a[1]) - (b[1] < a[1])
            t = a
            while t != b:
                nxt = (t[0] + dx, t[1] + dy)
                n.link(t, nxt)
                for e in (t, nxt):
                    if e not in n.devices:
                        n.pipes.add(e)
                t = nxt

    def pipe_device(self, proto, x, y, rot=None, ports=None, comps="", name=None, block=None):
        """A pump, mixer, filter ... `ports` maps a side (N/E/S/W) to the net it joins there."""
        e = self.add(proto, x, y, rot, comps, name, block=block)
        for d, net in (ports or {}).items():
            n = self.nets[net]
            n.devices.add((x, y))
            n.link((x, y), step((x, y), d))
            if step((x, y), d) not in n.devices:
                n.pipes.add(step((x, y), d))
            self.atmos_at[(x, y)].add(n.layer)
        return e

    def pipe_tree(self, name, root, terminals):
        net = self.nets[name]
        comp = {t for t in net.component(root) if t in net.pipes}
        if not comp:
            raise ValueError(f"pipe net {name}: nothing at root {root}")
        others = set()
        for o in self.nets.values():
            if o is not net and o.layer == net.layer:
                others |= o.pipes | o.devices
        blocked = others | {t for t, layers in self.atmos_at.items() if net.layer in layers} | net.devices
        table = self.COST_PIPE
        for p in sorted(terminals, key=lambda p: abs(p[0] - root[0]) + abs(p[1] - root[1])):
            path = self.route(p, lambda t: t in comp, lambda k, t: table.get(k), blocked - comp)
            if path is None:
                self.problems.append(f"{name} pipe: cannot reach {p}")
                continue
            for a, b in zip(path, path[1:]):
                net.link(a, b)
            for t in path[1:]:
                net.pipes.add(t)
                comp.add(t)

    PIPE_SHAPES = {"NS": ("Straight", "S"), "EW": ("Straight", "E"),
                   "SW": ("Bend", "S"), "ES": ("Bend", "E"), "EN": ("Bend", "N"), "NW": ("Bend", "W"),
                   "ESW": ("TJunction", "S"), "ENS": ("TJunction", "E"), "ENW": ("TJunction", "N"),
                   "NSW": ("TJunction", "W"), "ENSW": ("Fourway", "S"),
                   "S": ("Half", "S"), "E": ("Half", "E"), "N": ("Half", "N"), "W": ("Half", "W")}

    # ---- disposals ------------------------------------------------------------------------------------------
    def disposal_tree(self, outlet, out_dir):
        """Directed tree: every unit's trunk flows towards `outlet`, where the pipe ends in a trunk facing
        `out_dir` (things fall out one tile further)."""
        parent = {outlet: None}
        table = {"corridor": 1.0, "maint": 0.8, "room": 2.2, "door": 1.5, "wall": 6.0, "airlock": 5.0}
        units = {e.tile for e in self.disposal_units}
        for p in sorted(units, key=lambda p: abs(p[0] - outlet[0]) + abs(p[1] - outlet[1])):
            def goal(t):
                # join an existing pipe that is not itself a unit and has room for one more inlet
                if t not in parent or t in units:
                    return False
                return sum(1 for c, par in parent.items() if par == t) < (1 if t == outlet else 2)
            path = self.route(p, goal, lambda k, t: table.get(k), units | set(parent))
            if path is None:
                self.problems.append(f"disposals: cannot reach {p}")
                continue
            for a, b in zip(path, path[1:]):
                parent[a] = b
        self.disposal_parent = parent

    def _disposal_ents(self):
        parent = self.disposal_parent
        outlet, out_dir = self.disposal_out
        kids = defaultdict(list)
        for c, p in parent.items():
            if p is not None:
                kids[p].append(c)
        for t, p in parent.items():
            ins = [dir_between(t, c) for c in kids[t]]
            if p is None:
                # the outlet: a trunk whose single exit points back into the pipe
                self.add("DisposalTrunk", t[0], t[1], ins[0] if ins else out_dir, block=False)
                continue
            out = dir_between(t, p)
            if not ins:
                self.add("DisposalTrunk", t[0], t[1], out, block=False)
            elif len(ins) == 1:
                if ins[0] == OPP[out]:
                    self.add("DisposalPipe", t[0], t[1], out, block=False)
                else:
                    # bend: exits south + west at rotation 0
                    for q in range(4):
                        if {turn("S", q), turn("W", q)} == {out, ins[0]}:
                            self.add("DisposalBend", t[0], t[1], ORDER[q], block=False)
            else:
                q = ORDER.index(out)                 # default exit (south) turned towards the parent
                local = {ORDER[(ORDER.index(i) - q) % 4] for i in ins}
                proto = {frozenset("NW"): "DisposalJunction", frozenset("NE"): "DisposalJunctionFlipped",
                         frozenset("EW"): "DisposalYJunction"}[frozenset(local)]
                self.add(proto, t[0], t[1], out, block=False)

    # ---- build ----------------------------------------------------------------------------------------------
    def furnish(self, defaults):
        """Rooms -> walls, drawings, doors."""
        self._pending, self._taken = [], set()
        self.finalize_walls()
        for r in self.rooms:
            if r.art:
                self.apply_art(r, defaults)
        self._furniture = {t: proto for r, t, proto, facing, off in self._pending if self.db.blocks(proto)}
        for r, t, proto, facing, off in self._pending:
            self.add(proto, t[0], t[1], self._resolve_facing(t, proto, facing), offset=off)

    def finish(self):
        """Everything that is derived: call after all rooms, doors and hand placed machines exist."""
        for t in self.doors:
            for d in DIRS:
                r = self.room_at.get(step(t, d))
                if r is not None:
                    r.doors.append(t)
        for r in self.rooms:
            self.auto_room(r)
        self._door_ents()
        for fn in self.after_doors:
            fn()
        self._device_links()
        if self.disposal_out:
            self.disposal_units = [e for e in self.ents if e.proto == "DisposalUnit"]
            self.disposal_tree(*self.disposal_out)
            self._disposal_ents()
        self._power()
        self._pipes()
        self._markers()
        self._trims()

    def _door_ents(self):
        for t, proto in self.doors.items():
            firelock, name = self.door_opts[t]
            sides = [d for d in DIRS if step(t, d) in self.room_at]
            vertical = any(d in sides for d in "EW")         # people walk east-west through it
            rot = "E" if vertical else None
            space = self.space_side(t)
            external = "External" in proto or "Shuttle" in proto
            if "Shuttle" in proto and space:
                rot = space
            rooms = [self.room_at[step(t, d)] for d in sides]
            pick = sorted(rooms, key=lambda r: (r.kind != "corridor", r.kind == "maint"))
            self.floor[t] = pick[0].floor if pick and not external else "Plating"
            self.door_ents[t] = self.add(proto, t[0], t[1], rot, name=name, block=False)
            if firelock is None:
                firelock = not external and any(r.kind == "corridor" for r in rooms) and "Maint" not in proto
            if firelock:
                glass = "Glass" in proto
                e = self.add("FirelockGlass" if glass else "Firelock", t[0], t[1], rot, block=False)
                for r in rooms:
                    r.firelock_ents.append(e)
        for tiles, vertical in self.firelock_lines:
            for t in tiles:
                e = self.add("FirelockGlass", t[0], t[1], "E" if vertical else None, block=False)
                for d in DIRS:
                    for r in {self.room_at.get(t), self.room_at.get(step(t, d))}:
                        if r is not None and e not in r.firelock_ents:
                            r.firelock_ents.append(e)

    def firelocks(self, x0, y0, x1, y1):
        """A row of firelocks across a corridor."""
        tiles = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
        self.firelock_lines.append((tiles, x0 == x1))
        self.reserved.update(tiles)

    def _device_links(self):
        linked = defaultdict(list)
        for r in self.rooms:
            alarm = getattr(r, "alarm_ent", None)
            devices = r.vent_ents + r.scrub_ents + r.sensor_ents
            if alarm and devices:
                alarm.comps += "    - type: DeviceList\n      devices:\n" + "".join(
                    f"      - {e.uid}\n" for e in devices)
                for e in devices:
                    linked[e].append(alarm.uid)
            fire = getattr(r, "fire_ent", None)
            if fire and r.firelock_ents:
                locks = r.firelock_ents[:30]
                fire.comps += "    - type: DeviceList\n      devices:\n" + "".join(f"      - {e.uid}\n" for e in locks)
                for e in locks:
                    linked[e].append(fire.uid)
        for e, lists in linked.items():
            e.comps += "    - type: DeviceNetwork\n      deviceLists:\n" + "".join(f"      - {u}\n" for u in lists)

    def _power(self):
        lv = self.cables["lv"]
        # LV: from each APC until every powered device of the room is within reach of a cable
        by_room = defaultdict(list)
        for e in self.ents:
            if not self.db.powered(e.proto):
                continue
            t = e.tile
            r = e.room
            target = t
            if t in self.walls:                      # wall mount: the room is in front of it
                target = step(t, e.rot or "S")
                r = self.room_at.get(target)
            elif t in self.doors:
                for d in DIRS:
                    rr = self.room_at.get(step(t, d))
                    if rr is not None and rr.apc_tile and (r is None or r.apc_tile is None or rr.kind != "airlock"):
                        r, target = rr, step(t, d)
            if r is None or r.apc_tile is None:
                r = self._nearest_powered_room(t)
                target = None
            by_room[r].append(((e.x - 0.5, e.y - 0.5), target, e))
        for r in self.rooms:
            if r.apc_tile is None:
                continue
            front = step(r.apc_tile, r.apc_ent.rot or "S")
            mine = {r.apc_tile, front}
            lv |= mine
            todo = by_room.get(r, [])
            todo.sort(key=lambda it: abs(it[0][0] - front[0]) + abs(it[0][1] - front[1]))
            for pos, target, e in todo:
                if any((pos[0] - c[0]) ** 2 + (pos[1] - c[1]) ** 2 <= 2.3 ** 2 for c in mine):
                    continue
                if target is None:
                    target = min(r.tiles(), key=lambda c: (c[0] - pos[0]) ** 2 + (c[1] - pos[1]) ** 2)
                inside = lambda k, c, r=r: 1.0 if self.room_at.get(c) is r else 4.0 if k in ("door", "wall") else None
                path = self.route(target, lambda c: c in mine, inside) if target not in mine else [target]
                if path is None:
                    self.problems.append(f"LV: cannot reach {e.proto} at {e.tile} from {r.name} APC")
                    continue
                # lay from the cable towards the device, stop as soon as it is in reach
                for c in reversed(path):
                    mine.add(c)
                    if (pos[0] - c[0]) ** 2 + (pos[1] - c[1]) ** 2 <= 1.5 ** 2:
                        break
            lv |= mine
        # MV: each APC to its nearest substation, one tree per substation
        subs = [t for t, _ in self.substations]
        groups = defaultdict(list)
        for r in self.rooms:
            if r.apc_tile:
                a = r.apc_tile
                groups[min(subs, key=lambda s: abs(s[0] - a[0]) + abs(s[1] - a[1]))].append(a)
        mv_cost = dict(self.COST_CABLE)
        for s in subs:
            self.cables["mv"].add(s)
        for s in subs:
            # keep the trees of different substations apart
            others = self._halo(self._mv_owned | (set(subs) - {s}))
            self.cable_tree("mv", {s}, groups[s], mv_cost, forbidden=others)
            self._mv_trees[s] = self._collect("mv", s)
        # HV: SMES output bus to every substation, away from the generator side of the SMES
        if self.hv_root:
            self.cable_tree("hv", {self.hv_root}, subs,
                            {**self.COST_CABLE, "room": 5.0, "corridor": 2.5, "chamber": None},
                            forbidden=self._halo(self.cables["hvgen"] | self.cables["hvsol"]) | self._hv_keepout)

    @property
    def _mv_owned(self):
        out = set()
        for tiles in self._mv_trees.values():
            out |= tiles
        return out

    def _collect(self, kind, root):
        net, seen, q = self.cables[kind], {root}, deque([root])
        while q:
            t = q.popleft()
            for d in DIRS:
                n = step(t, d)
                if n in net and n not in seen:
                    seen.add(n)
                    q.append(n)
        return seen

    @staticmethod
    def _halo(tiles):
        out = set(tiles)
        for t in tiles:
            for d in DIRS:
                out.add(step(t, d))
        return out

    def _nearest_powered_room(self, t):
        best = None
        for r in self.rooms:
            if r.apc_tile:
                cx = min(max(t[0], r.x0), r.x1)
                cy = min(max(t[1], r.y0), r.y1)
                d = abs(cx - t[0]) + abs(cy - t[1])
                if best is None or d < best[0]:
                    best = (d, r)
        return best[1]

    def _pipes(self):
        for name, attr, root in (("distro", "vent_ents", self.distro_root), ("waste", "scrub_ents", self.waste_root)):
            terms = [e.tile for r in self.rooms for e in getattr(r, attr)]
            self.pipe_tree(name, root, terms)
            net = self.nets[name]
            for r in self.rooms:
                for e in getattr(r, attr):
                    dirs = net.dirs(e.tile)
                    if len(dirs) == 1:
                        e.rot = next(iter(dirs))
                    e.comps += f"    - type: AtmosPipeColor\n      color: '{net.color}'\n"

    def _markers(self):
        for t, proto in self.fix_gas.items():
            self.add(proto, t[0], t[1], block=False)

    # ---- checks ---------------------------------------------------------------------------------------------
    def validate(self, start):
        db = self.db
        for e in self.ents:
            if not db.known(e.proto):
                self.problems.append(f"unknown prototype {e.proto}")
        for name in set(self.floor.values()):
            if name not in db.tiles:
                self.problems.append(f"unknown tile {name}")
        for key in self.decals:
            if key[0] not in db.decals:
                self.problems.append(f"unknown decal {key[0]}")
        for t, proto in self.blocked.items():
            if t in self.walls and not self.walls[t].startswith("window"):
                self.problems.append(f"{proto} stands inside the wall at {t}")
            if t in self.doors:
                self.problems.append(f"{proto} blocks the door at {t}")
        # walking: from `start` through doors to every room
        seen, q = {start}, deque([start])
        while q:
            t = q.popleft()
            for d in DIRS:
                n = step(t, d)
                if n in seen or n in self.blocked and n not in self.doors:
                    continue
                if n in self.room_at or n in self.doors:
                    seen.add(n)
                    q.append(n)
        for r in self.rooms:
            free = [t for t in r.tiles() if t not in self.blocked]
            lost = [t for t in free if t not in seen]
            if r.kind != "chamber" and lost:
                self.problems.append(f"{r.name}: {len(lost)} of {len(free)} free tiles unreachable, e.g. {lost[0]}")
        for e in self.ents:
            if e.proto.startswith("SpawnPoint") and e.tile not in seen:
                self.problems.append(f"{e.proto} at {e.tile} is walled in")
        # power
        apc_lv = set()
        for r in self.rooms:
            if r.apc_tile:
                apc_lv |= self._collect("lv", r.apc_tile)
        for e in self.ents:
            if db.powered(e.proto):
                p = (e.x - 0.5, e.y - 0.5)
                if not any((p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 <= 2.9 ** 2
                           for c in apc_lv if abs(c[0] - p[0]) <= 3 and abs(c[1] - p[1]) <= 3):
                    self.problems.append(f"no LV cable in reach of {e.proto} at {e.tile}")
        mv_live = set()
        for s, _ in self.substations:
            mv_live |= self._collect("mv", s)
        for r in self.rooms:
            if r.apc_tile and r.apc_tile not in mv_live:
                self.problems.append(f"{r.name} APC has no MV feed")
        if self.hv_root:
            hv_live = self._collect("hv", self.hv_root)
            for s, name in self.substations:
                if s not in hv_live:
                    self.problems.append(f"substation {name} has no HV feed")
        hv_nets = [self.cables[k] for k in ("hv", "hvgen", "hvsol")]
        for i, a in enumerate(hv_nets):
            for b in hv_nets[i + 1:]:
                touch = (a - self._smes_tiles) & self._halo(b - self._smes_tiles)
                if touch:
                    self.problems.append(f"two HV buses touch at {sorted(touch)[:3]} (bypasses an SMES)")
        # pipes
        for name, attr, root in (("distro", "vent_ents", self.distro_root), ("waste", "scrub_ents", self.waste_root)):
            net = self.nets[name]
            comp = net.component(root)
            for r in self.rooms:
                for e in getattr(r, attr):
                    if e.tile not in comp:
                        self.problems.append(f"{e.proto} at {e.tile} is not on the {name} network")
        by_layer = defaultdict(dict)
        for net in self.nets.values():
            for t in net.pipes:
                if t in by_layer[net.layer]:
                    self.problems.append(f"pipes of {net.name} and {by_layer[net.layer][t]} share {t}")
                by_layer[net.layer][t] = net.name
            for t in net.pipes:
                if len(net.dirs(t)) == 0:
                    self.problems.append(f"{net.name}: loose pipe at {t}")
        return self.problems

    # ---- output ---------------------------------------------------------------------------------------------
    def write(self, path):
        for t, w in self.walls.items():
            if w.startswith("window:"):
                self.add("Grille", t[0], t[1], block=False)
                self.add(w[7:], t[0], t[1], block=False)
            else:
                self.add("WallReinforced" if w == "rwall" else "WallSolid", t[0], t[1], block=False)
        done = set()
        for kind, proto in (("lv", "CableApcExtension"), ("mv", "CableMV"), ("hv", "CableHV"), ("hvgen", "CableHV"),
                            ("hvsol", "CableHV")):
            for t in sorted(self.cables[kind]):
                if (proto, t) not in done:
                    done.add((proto, t))
                    self.add(proto, t[0], t[1], block=False)
        for net in self.nets.values():
            suffix = "" if net.layer == 0 else f"Alt{net.layer}"
            for t in sorted(net.pipes):
                key = "".join(sorted(net.dirs(t)))
                shape, rot = self.PIPE_SHAPES[key]
                self.add(f"GasPipe{shape}{suffix}", t[0], t[1], rot, block=False,
                         comps=f"    - type: AtmosPipeColor\n      color: '{net.color}'\n")

        tile_ids = {"Space": 0}
        for name in sorted(set(self.floor.values())):
            tile_ids.setdefault(name, len(tile_ids))
        by_chunk = defaultdict(dict)
        for (x, y), name in self.floor.items():
            by_chunk[(x // 16, y // 16)][(x % 16, y % 16)] = tile_ids[name]
        chunk_lines = []
        for (cx, cy), tiles in sorted(by_chunk.items()):
            data = bytearray()
            for ly in range(16):
                for lx in range(16):
                    data += struct.pack("<i", tiles.get((lx, ly), 0)) + bytes(3)
            chunk_lines.append(f"        {cx},{cy}:\n          ind: {cx},{cy}\n"
                               f"          tiles: {base64.b64encode(bytes(data)).decode()}\n          version: 7\n")
        air = defaultdict(int)
        for t, r in self.room_at.items():
            if r.air and t not in self.no_air:
                air[(t[0] // 4, t[1] // 4)] |= 1 << ((t[0] % 4) + (t[1] % 4) * 4)
        for t in self.doors:
            if "Shuttle" not in self.doors[t]:
                air[(t[0] // 4, t[1] // 4)] |= 1 << ((t[0] % 4) + (t[1] % 4) * 4)
        atmos_lines = [f"          {cx},{cy}:\n            1: {mask}\n" for (cx, cy), mask in sorted(air.items())]
        decal_lines, index = [], 0
        for (did, color, angle, z), spots in sorted(self.decals.items(), key=lambda kv: (kv[0][0], str(kv[0][1:]))):
            decal_lines.append("        - node:\n")
            if angle:
                decal_lines.append(f"            angle: {angle}\n")
            if color:
                decal_lines.append(f"            color: '{color}'\n")
            decal_lines.append(f"            id: {did}\n")
            if z:
                decal_lines.append(f"            zIndex: {z}\n")
            decal_lines.append("          decals:\n")
            for (x, y) in spots:
                decal_lines.append(f"            {index}: {x},{y}\n")
                index += 1
        nodes = ("\n" + "".join(decal_lines)) if decal_lines else " []\n"

        groups = defaultdict(list)
        for e in self.ents:
            groups[e.proto].append(e)
        lines = []
        for proto in sorted(groups, key=lambda p: (p.lower(), p)):
            lines.append(f"- proto: {proto}\n  entities:\n")
            for e in groups[proto]:
                lines.append(f"  - uid: {e.uid}\n    components:\n")
                if e.name:
                    lines.append(f"    - type: MetaData\n      name: {e.name}\n")
                lines.append("    - type: Transform\n      parent: 2\n")
                if e.rot and ROT[e.rot]:
                    lines.append(f"      rot: {ROT[e.rot]}\n")
                lines.append(f"      pos: {e.x:g},{e.y:g}\n")
                if e.comps:
                    lines.append(e.comps)
        tilemap = "\n".join(f"  {v}: {k}" for k, v in sorted(tile_ids.items(), key=lambda kv: kv[1]))
        header = f"""meta:
  format: 7
  category: Map
  engineVersion: 291.0.0
  forkId: ""
  forkVersion: ""
  time: 12/06/2026 12:00:00
  entityCount: {len(self.ents) + 2}
maps:
- 1
grids:
- 2
orphans: []
nullspace: []
tilemap:
{tilemap}
entities:
- proto: ""
  entities:
  - uid: 1
    components:
    - type: MetaData
      name: {self.name}
    - type: Transform
    - type: Map
      mapPaused: True
    - type: GridTree
    - type: Broadphase
    - type: OccluderTree
  - uid: 2
    components:
    - type: MetaData
      name: {self.name}
    - type: Transform
      parent: 1
    - type: MapGrid
      chunks:
{''.join(chunk_lines)}    - type: Broadphase
    - type: Physics
      bodyStatus: InAir
      angularDamping: 0.05
      linearDamping: 0.05
      fixedRotation: False
      bodyType: Dynamic
    - type: Fixtures
      fixtures: {{}}
    - type: BecomesStation
      id: {self.station_id}
    - type: OccluderTree
    - type: Shuttle
    - type: GridPathfinding
    - type: Gravity
      gravityShakeSound: !type:SoundPathSpecifier
        path: /Audio/Effects/alert.ogg
    - type: DecalGrid
      chunkCollection:
        version: 2
        nodes:{nodes}    - type: GridAtmosphere
      version: 2
      data:
        tiles:
{''.join(atmos_lines)}        uniqueMixes:
        - volume: 2500
          immutable: True
          moles: {{}}
        - volume: 2500
          temperature: 293.15
          moles:
            Oxygen: 21.824879
            Nitrogen: 82.10312
        chunkSize: 4
    - type: GasTileOverlay
    - type: RadiationGridResistance
    - type: SpreaderGrid
    - type: ImplicitRoof
    - type: ExplosionAirtightGrid
    - type: NavMap
    - type: TileHistory
      chunkHistory: {{}}
"""
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(header)
            f.write("".join(lines))
        return len(self.ents) + 2
