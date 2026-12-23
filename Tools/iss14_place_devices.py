#!/usr/bin/env python3
"""iss14: places the economy / casino devices and the station radio on station maps.

    python Tools/iss14_place_devices.py [--write] [--preview DIR] Resources/Maps/packed.yml ...

Without --write nothing is changed: the plan is printed (and drawn with --preview). The tool owns its devices: every
run removes the ones it placed before and places the full set again, so it can be re-run after an upstream map
update. A map whose devices already match the plan is left untouched.

Every position has to pass hard rules (see Placer.floor_ok); a device that finds no such tile is NOT placed and is
reported instead. Single positions can be pinned in Tools/iss14_placements.json:

    { "packed": { "atm_hop": [39, 27], "board_medical": [12, -3, "N"], "register_kitchen": null } }

[x, y] or [x, y, facing] pins a slot to a tile (facing N/E/S/W, default: away from the wall), null leaves it out.

Slots: slot_1 slot_2 slot_highroller atm_casino chip_exchanger atm_hop register_bar register_kitchen fine_terminal
       board_service board_cargo board_engineering board_medical board_science board_security service_console
       jukebox radio_server radio_rig radio_player radio_vinyls radio_host_spawn radio_recv_<room>

Station radio (set up like on Goob-Station): the studio goes into an existing room - the reporter's office, else
the library, else the musician's room. Server and rig stand on the floor, the vinyl player on a table, and the
links vinyl player -> rig and server -> rig are written into the map, so the radio works without a multitool.
Receivers (radio_recv_<room>, e.g. radio_recv_bar) go on tables in the rooms listed in RECEIVER_ROOMS. A map
without a jukebox gets one in the bar. Maps with a radio_host_spawn need "RadioHost: [ 1, 1 ]" in the
availableJobs of their game map prototype (Resources/Prototypes/Maps).

A map that has no such room with enough space gets a room converted for the studio (like Starlight did on its
maps). The conversion is described per map in iss14_placements.json and is applied again on every run:

    { "packed": { "studio": { "room": "dorm cabins", "at": [15, 14],
                              "remove": { "area": [[14, 12, 16, 16]], "protos": ["Bed", "BedsheetSpawner"] },
                              "add": [["TableWood", 14, 16], ["ChairOfficeDark", 15, 15, "N"]] } } }

"at" is a tile of the room, "remove" lists the furniture that goes (prototypes inside the areas x0, y0, x1, y1),
"add" the furniture that comes in ([prototype, x, y] or [prototype, x, y, facing]). The devices are then placed
in that room by the usual rules, or pinned like any other slot.
"""
import json, math, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iss14_maplib import MapFile, ProtoDB, Grid, Entity, N4, RING

# Prototypes this tool owns on a map. Legacy ids are removed and come back as the current prototype.
OWN = {"ATM", "ChipExchanger", "SlotMachine", "SlotMachineHighRoller", "CashRegister", "FineTerminal", "TaskBoard",
       "TaskBoardCargo", "TaskBoardEngineering", "TaskBoardMedical", "TaskBoardScience", "TaskBoardSecurity",
       "CashRegisterSecurity", "CashRegisterCargo", "CashRegisterMedical", "CashRegisterScience",
       "CashRegisterEngineering",
       "StationRadioServer", "StationRadioRig", "VinylPlayer", "StationRadioReceiver", "SpawnPointRadioHost",
       "CrateRadioHostVinyls"}
SERVICE_CONSOLE = "ComputerCargoOrdersService"
JUKEBOX = "Jukebox"
# Rooms that get a station radio receiver: (slot suffix, station beacons that mark the room, first match wins).
RECEIVER_ROOMS = (
    ("bar", ("DefaultStationBeaconBar",)),
    ("kitchen", ("DefaultStationBeaconKitchen",)),
    ("bridge", ("DefaultStationBeaconBridge", "DefaultStationBeaconCommand")),
    ("hop", ("DefaultStationBeaconHOPOffice",)),
    ("cargo", ("DefaultStationBeaconCargoReception", "DefaultStationBeaconCargoBay", "DefaultStationBeaconSupply")),
    ("salvage", ("DefaultStationBeaconSalvage",)),
    ("medbay", ("DefaultStationBeaconMedbay", "DefaultStationBeaconMedical")),
    ("chemistry", ("DefaultStationBeaconChemistry",)),
    ("security", ("DefaultStationBeaconSecurity", "DefaultStationBeaconBrig")),
    ("science", ("DefaultStationBeaconRND", "DefaultStationBeaconScience")),
    ("robotics", ("DefaultStationBeaconRobotics",)),
    ("engineering", ("DefaultStationBeaconEngineering",)),
    ("atmos", ("DefaultStationBeaconAtmospherics",)),
    ("botany", ("DefaultStationBeaconBotany",)),
    ("library", ("DefaultStationBeaconLibrary",)),
    ("chapel", ("DefaultStationBeaconChapel",)),
    ("dorms", ("DefaultStationBeaconDorms",)),
    ("janitor", ("DefaultStationBeaconJanitorsCloset",)),
    ("evac", ("DefaultStationBeaconEvac",)),
    ("arrivals", ("DefaultStationBeaconArrivals",)),
)
UID = "@uid:%s@"    # in an entity's extra yaml: replaced by the uid the named slot gets when the map is written
NOT_STATIONS = {"centcomm"}

FACING = {(0, -1): 0.0, (1, 0): math.pi / 2, (0, 1): math.pi, (-1, 0): -math.pi / 2}   # facing vector -> rot
FACING_NAME = {"S": (0, -1), "E": (1, 0), "N": (0, 1), "W": (-1, 0)}
HEAD_SPAWNS = ("SpawnPointCaptain", "SpawnPointHeadOfPersonnel", "SpawnPointHeadOfSecurity", "SpawnPointChiefEngineer",
               "SpawnPointChiefMedicalOfficer", "SpawnPointResearchDirector", "SpawnPointQuartermaster")
LV_RANGE = 2        # tiles; ExtensionCableReceiver reaches 3, stay inside it


def add(t, d, n=1):
    return (t[0] + d[0] * n, t[1] + d[1] * n)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


class Placer:
    def __init__(self, grid: Grid, log):
        self.g = grid
        self.log = log
        self.taken = {}          # tile -> slot (floor devices placed in this run)
        self.fronts = set()      # tiles that have to stay free in front of placed devices
        self.tables_used = set()
        self.result = []         # (slot, proto, tile, facing, extra yaml)
        self._room_of = {}
        self._rooms = []
        self.by_proto = {}
        for t, l in grid.at.items():
            for k, e in l:
                self.by_proto.setdefault(k.proto, []).append(t)
        self.lv = set(self.by_proto.get("CableApcExtension", ()))
        # everything a passenger reaches without an ID, from arrivals and the passenger spawns
        # (stations split into parts, like Tram, have no walkable path between them)
        self.public = grid.flood(self.tiles_of("SpawnPointLatejoin", "SpawnPointPassenger"))
        # a part that is only reached by tram has neither: its bar counts if it opens into a big area
        # (not a theatre backroom or an abandoned bar in maintenance)
        for t in self.tiles_of("StoolBar"):
            if t not in self.public and len(grid.flood([t], limit=200)) >= 200:
                self.public |= grid.flood([t])

    # ---- lookups ----
    def tiles_of(self, *protos, prefix=False):
        out = []
        for p, ts in self.by_proto.items():
            if p in protos or prefix and p.startswith(protos):
                out += ts
        return out

    def room(self, t):
        i = self._room_of.get(t)
        if i is None:
            r = self.g.room(t)
            if not r:
                return frozenset()
            i = len(self._rooms)
            self._rooms.append(frozenset(r))
            for x in r:
                self._room_of[x] = i
        return self._rooms[i]

    def zone(self, seeds, focus, radius=20):
        """Staff area around a department: reachable through its own (locked) doors, not through public,
        maintenance or external ones."""
        g = self.g
        seen = set(s for s in seeds)
        frontier = list(seen)
        while frontier:
            t = frontier.pop()
            for d in N4:
                n = add(t, d)
                if n in seen or dist(n, focus) > radius or g.solid(n):
                    continue
                if g.has(n, "door") and not g.has(n, "table"):
                    if any(k.door and (not k.locked or k.closed or "Maint" in k.proto or "External" in k.proto or
                                       "Shuttle" in k.proto) for k, _ in g.at[n]):
                        continue
                elif not g.walkable(n):
                    continue
                seen.add(n)
                frontier.append(n)
        return seen

    def room_has(self, room, *protos, prefix=False):
        return sum(1 for t in self.tiles_of(*protos, prefix=prefix) if t in room)

    def free(self, t):
        """Open floor a person can use: nothing solid, no fence piece, nothing that spawns furniture."""
        g = self.g
        return g.walkable(t) and t not in self.taken and not g.has(t, "edge") and not g.has(t, "spawner")

    def powered(self, t):
        return any((t[0] + dx, t[1] + dy) in self.lv
                   for dx in range(-LV_RANGE, LV_RANGE + 1) for dy in range(-LV_RANGE, LV_RANGE + 1))

    # ---- the rules ----
    def floor_ok(self, t, public=None, why=None, front=2, wall=True, power=True):
        """Facing vectors a floor device may have on this tile ([] = not allowed here).

        front: free tiles needed in front of it; wall=False: it does not have to stand against a wall;
        power=False: it does not need power."""
        g = self.g
        if not str(g.tiles.get(t, "")).startswith("Floor") or t in self.taken or t in self.fronts:
            return self._no(why, 'tile')
        if not all(k.clear for k, _ in g.at.get(t, ())):                   # nothing else on the tile
            return self._no(why, 'occupied')
        if public is not None and (t in self.public) != public:
            return self._no(why, 'access')
        if power and not self.powered(t):
            return self._no(why, 'power')
        for d in N4:
            n = add(t, d)
            if g.has(n, "door") and not g.has(n, "table"):                 # never next to a door
                return self._no(why, 'door')
            if g.has(n, "mount_interactive"):                              # APC, air alarm, extinguisher ...
                return self._no(why, 'mount')
            if g.has(n, "table") and (g.has(n, "door") or g.has(n, "edge")):   # service hatch: keep it clear
                return self._no(why, 'counter')
            # do not wall in a neighbour: whatever stands there (machine, locker, table, chair, spawn point,
            # things lying around) needs another free side
            if n in self.taken or any(not (k.wall or k.window or k.clear or k.mount) for k, _ in g.at.get(n, ())):
                if not g.solid(n) and not any(self.free(m) and m != t and not g.fenced(n, e)
                                              for e in N4 for m in (add(n, e),)):
                    return self._no(why, 'walls-in-neighbour')
            if g.fenced(t, d):                                                 # a fence piece right at this tile
                return self._no(why, 'fence')
        # walking around it must stay possible without a detour: the free tiles around it stay connected
        ring = [add(t, d) for d in RING]
        open_ = [self.free(n) for n in ring]
        if sum(open_) < 3:
            return self._no(why, 'few-free')
        runs = sum(1 for i in range(8) if open_[i] and not open_[i - 1])
        # a diagonal tile only connects through its two straight neighbours
        for i in (1, 3, 5, 7):
            if open_[i] and not open_[i - 1] and not open_[(i + 1) % 8]:
                return self._no(why, 'pocket')
        if runs > 1:
            return self._no(why, 'splits-path')
        if not wall:
            return [(0, -1)]
        out = []
        for d in N4:                                                       # d = towards the wall behind it
            back = add(t, d)
            if not (g.has(back, "wall") or g.has(back, "window")) or not g.floor(back) and not g.at.get(back):
                continue
            if not all(self.free(add(t, d, -i)) for i in range(1, front + 1)):     # free tiles in front
                continue
            out.append((-d[0], -d[1]))
        # prefer a real wall over a window behind it
        if not out:
            return self._no(why, 'no-wall-or-front')
        out.sort(key=lambda f: not g.has(add(t, f, -1), "wall"))
        return out

    @staticmethod
    def _no(why, reason):
        if why is not None:
            why[reason] = why.get(reason, 0) + 1
        return []

    def table_ok(self, t):
        """A table tile a small powered device can stand on: things may lie on it, but no other machine."""
        g = self.g
        if t in self.tables_used or not self.powered(t):
            return False
        on = g.at.get(t, ())
        if not any(k.table and k.proto.startswith("Table") for k, _ in on):
            return False
        return all(k.table or k.clear or k.item or k.spawner for k, _ in on)

    def counter_ok(self, t, staff):
        """A free counter tile with staff on one side and a customer on the other. Returns the customer side."""
        g = self.g
        if t in self.tables_used or not self.powered(t):
            return None
        on = g.at.get(t, ())
        if not any(k.table and k.proto.startswith("Table") for k, _ in on):
            return None
        # shutters and windoors over the counter are fine (a service hatch is where a register belongs), so are
        # small things lying on the table or spawned there; machines on it (microwave, fax ...) are not
        if any(not (k.table or k.clear or k.firelock or k.door or k.item or k.spawner) for k, _ in on):
            return None
        for d in N4:
            a, b = add(t, d), add(t, d, -1)
            if a in staff and g.walkable(a) and b not in staff and g.walkable(b):
                return (-d[0], -d[1])
        return None

    # ---- placing ----
    def put(self, slot, proto, t, facing, extra="", note=""):
        self.taken[t] = slot
        self.fronts.add(add(t, facing))
        self.result.append((slot, proto, t, facing, extra))
        self.log(f"  {slot:17s} {proto:26s} @ {t[0]},{t[1]} {note}")

    def put_table(self, slot, proto, t, facing, note=""):
        self.tables_used.add(t)
        self.result.append((slot, proto, t, facing, ""))
        self.log(f"  {slot:17s} {proto:26s} @ {t[0]},{t[1]} {note}")

    def skip(self, slot, why):
        self.log(f"  {slot:17s} NOT PLACED: {why}")
        self.result.append((slot, None, None, None, why))

    def cost(self, t, f, floor=None):
        """Smaller is better: a real wall behind it, not showing its back to the viewer, on the room's own floor."""
        c = 0 if self.g.has(add(t, f, -1), "wall") else 3
        c += {(0, -1): 0, (1, 0): 1, (-1, 0): 1, (0, 1): 4}[f]
        if floor and self.g.tiles.get(t) not in floor:
            c += 8
        return c

    def best(self, tiles, focus, public=None, limit=14, floor=None, **rules):
        """The allowed tile closest to the focus point."""
        best = None
        for t in tiles:
            dd = dist(t, focus)
            if dd > limit:
                continue
            for f in self.floor_ok(t, public, **rules):
                score = dd + self.cost(t, f, floor)
                if best is None or (score, t) < (best[0], best[1]):
                    best = (score, t, f)
        return best and (best[1], best[2])

    def row(self, tiles, focus, n, public=None, limit=14, floor=None, **rules):
        """n allowed tiles side by side along one wall, closest to the focus."""
        tiles = set(tiles)
        best = None
        for t in sorted(tiles):
            if dist(t, focus) > limit:
                continue
            for f in self.floor_ok(t, public, **rules):
                side = (abs(f[1]), abs(f[0]))
                run = [add(t, side, i) for i in range(n)]
                if not all(r in tiles for r in run):
                    continue
                placed, trial_fronts = [], []
                ok = True
                for r in run:                      # rules are re-checked with the earlier ones standing
                    if f not in self.floor_ok(r, public, **rules):
                        ok = False
                        break
                    self.taken[r] = "?"
                    placed.append(r)
                    if add(r, f) not in self.fronts:
                        self.fronts.add(add(r, f))
                        trial_fronts.append(add(r, f))
                for r in placed:
                    del self.taken[r]
                for x in trial_fronts:
                    self.fronts.discard(x)
                if not ok:
                    continue
                score = sum(dist(r, focus) + self.cost(r, f, floor) for r in run) / n
                if best is None or score < best[0]:
                    best = (score, run, f)
        return best and (best[1], best[2])


def centroid(tiles):
    return (sum(t[0] for t in tiles) / len(tiles), sum(t[1] for t in tiles) / len(tiles))


def plan(mf: MapFile, db: ProtoDB, pins, log):
    own = [e for e in mf.on_grid() if e.proto in OWN]
    if own:
        first_uid = min(e.uid for e in own)
        for e in mf.on_grid():
            if e.proto == SERVICE_CONSOLE and e.uid >= first_uid:
                body = mf.text[e.start:e.end]
                if body.count("- type: ") == 1 + body.count("- type: DeviceLinkSource"):
                    own.append(e)
            elif e.proto == JUKEBOX and e.uid >= first_uid:
                # a jukebox this tool added: newer than its first device and saved without any changes
                if mf.text[e.start:e.end].count("- type: ") == 1:
                    own.append(e)
    pins = pins or {}
    # a room converted for the radio studio: the listed furniture goes, the new furniture is owned by this tool
    conv = pins.get("studio") or {}
    gone = set((conv.get("remove") or {}).get("protos", ()))
    areas = (conv.get("remove") or {}).get("area", ())
    new = [(a[0], (int(a[1]), int(a[2])), FACING_NAME[a[3].upper()] if len(a) > 3 else (0, -1))
           for a in conv.get("add", ())]
    mine = set(id(e) for e in own)
    for e in mf.on_grid():
        if id(e) in mine:
            continue
        x, y = e.tile
        if (e.proto in gone and any(a[0] <= x <= a[2] and a[1] <= y <= a[3] for a in areas)
                or any(e.proto == proto and e.tile == t for proto, t, _ in new)):
            own.append(e)
    g = Grid(mf, db, ignore=own)
    for proto, t, _ in new:                    # the planner sees the new furniture as if it stood there already
        e = Entity(proto, -1, 0)
        e.pos = (t[0] + 0.5, t[1] + 0.5)
        g.at[t].append((g.kind(proto), e))
    p = Placer(g, log)
    for i, (proto, t, f) in enumerate(new):
        p.result.append((f"studio_add_{i + 1}", proto, t, f, ""))
        log(f"  {'studio_add_%d' % (i + 1):17s} {proto:26s} @ {t[0]},{t[1]} ({conv.get('room', 'converted room')})")

    def pinned(slot, proto, extra=""):
        if slot not in pins:
            return False
        v = pins[slot]
        if v is None:
            p.skip(slot, "left out in iss14_placements.json")
            return True
        t = (int(v[0]), int(v[1]))
        fs = p.floor_ok(t)
        f = FACING_NAME[v[2].upper()] if len(v) > 2 else (fs[0] if fs else (0, -1))
        if g.has(t, "table"):
            p.put_table(slot, proto, t, f, "(pinned)")
        else:
            p.put(slot, proto, t, f, extra, "(pinned)" if fs else "(pinned, breaks the placement rules!)")
        return True

    def one(slot, proto, tiles, focus, public=None, limit=14, extra="", note="", floor=None, more=(), **rules):
        if pinned(slot, proto, extra):
            return
        if focus is None:
            return p.skip(slot, "nothing on this map to place it next to")
        got = p.best(tiles, focus, public, limit, floor, **rules)
        for other in more:                      # wider areas, tried in order
            got = got or p.best(other, focus, public, limit, floor, **rules)
        if got is None:
            why = {}
            for t in tiles:
                if dist(t, focus) <= limit:
                    p.floor_ok(t, public, why, **rules)
            top = ", ".join(f"{k} {v}" for k, v in sorted(why.items(), key=lambda kv: -kv[1])[:4])
            return p.skip(slot, f"no tile near {int(focus[0])},{int(focus[1])} passes the rules ({top or 'no tiles'})")
        p.put(slot, proto, got[0], got[1], extra, note)

    def area(focus, radius=14):
        """Tiles of the room around a point (big open rooms and halls are cut to the radius)."""
        t = (math.floor(focus[0]), math.floor(focus[1]))
        return [x for x in p.room(t) if dist(x, focus) <= radius]

    def office(room, avoid):
        """A head's office (a big open room with the head's desk in it is not one) or a freezer."""
        return len(room) <= 70 and p.room_has(room, *avoid) or p.room_has(room, "AtmosFix", prefix=True)

    def department(spawns, anchors, avoid=HEAD_SPAWNS):
        """(room tiles, focus) of the department's common room: where its regular staff spawns / works."""
        best = None
        seen = set()
        for t in p.tiles_of(*spawns) + p.tiles_of(*anchors, prefix=True):
            room = p.room(t)
            if not room or id(room) in seen:
                continue
            seen.add(id(room))
            if office(room, avoid):
                continue
            inside = [x for x in p.tiles_of(*anchors, prefix=True) if x in room]
            staff = [x for x in p.tiles_of(*spawns) if x in room]
            score = 6 * len(staff) + 3 * min(len(inside), 4)
            if best is None or score > best[0]:
                best = (score, staff or inside, centroid(staff or inside))
        if best is None:
            return None, None
        return [t for t in p.zone(best[1], best[2]) if not office(p.room(t), avoid)], best[2]

    # -- casino corner: two slot machines in a row, ATM and chip exchanger next to each other, all public --
    attractions = (p.tiles_of("SpaceVillainArcade", "BlockGameArcade", "RandomArcade", prefix=True) * 3 +
                   p.tiles_of("VendingMachineGames") * 3 + p.tiles_of("StoolBar", "Jukebox") +
                   p.tiles_of("VendingMachineBooze") * 2)
    attractions = [t for t in attractions if p.room(t) & p.public]
    casino = None
    if attractions:
        rooms = {}
        for t in attractions:
            rooms.setdefault(p.room(t), []).append(t)
        ranked = sorted(rooms.items(), key=lambda kv: -len(kv[1]))
        for wide in (False, True):              # the room itself first, then the public floor around it
            for room, pts in ranked:
                focus = centroid(pts)
                tiles = [x for x in (p.public if wide else room) if dist(x, focus) <= 14]
                if sum(1 for x in tiles if p.floor_ok(x, True)) >= 5:
                    casino = (tiles, focus)
                    break
            if casino:
                break
    floors = {}
    for t in attractions:
        floors[g.tiles.get(t)] = floors.get(g.tiles.get(t), 0) + 1
    own_floor = {max(floors, key=floors.get)} if floors else None
    slots = [("slot_1", "SlotMachine"), ("slot_2", "SlotMachine")]
    bank = [("atm_casino", "ATM"), ("chip_exchanger", "ChipExchanger")]
    for group in (slots, bank):
        todo = [(s, pr) for s, pr in group if not pinned(s, pr)]
        if not todo:
            continue
        if casino is None:
            for s, pr in todo:
                p.skip(s, "no public bar / arcade room with enough free wall found")
            continue
        tiles, focus = casino
        near = [t for s, _, t, _, _ in p.result if t and s.startswith("slot")]
        if group is bank and near:
            focus = centroid(near)
        # inside the bar / arcade first (its own floor), as a row if possible; the hallway outside comes last
        inside = [t for t in tiles if g.tiles.get(t) in own_floor]
        wider = [x for x in p.public if dist(x, focus) <= 14]
        got = p.row(inside, focus, len(todo), True)
        if got is None and sum(1 for t in inside if p.floor_ok(t, True)) < len(todo) + 2:
            got = p.row(tiles, focus, len(todo), True) or p.row(wider, focus, len(todo), True)
        if got:
            for (s, pr), t in zip(todo, got[0]):
                p.put(s, pr, t, got[1], note="(row)")
        else:
            for s, pr in todo:
                one(s, pr, inside, focus, True, more=(tiles, wider))

    # -- second ATM: public, in front of the HoP office --
    hop = p.tiles_of("SpawnPointHeadOfPersonnel") or p.tiles_of("LockerHeadOfPersonnelFilled")
    atm = [t for s, _, t, _, _ in p.result if s == "atm_casino" and t]
    if not pinned("atm_hop", "ATM"):
        if not hop:
            p.skip("atm_hop", "no HoP office on this map")
        else:
            cand = [t for t in p.public if dist(t, hop[0]) <= 12 and all(dist(t, a) > 14 for a in atm)]
            got = p.best(cand, hop[0], True, 12)
            if not got:                         # office deep inside the bridge: the nearest public hallway
                cand = [t for t in p.public if dist(t, hop[0]) <= 20 and all(dist(t, a) > 14 for a in atm)]
                got = p.best(cand, hop[0], True, 20)
            if got:
                p.put("atm_hop", "ATM", got[0], got[1], note="(HoP line)")
            else:
                why = {}
                for t in cand:
                    p.floor_ok(t, True, why)
                top = ", ".join(f"{k} {v}" for k, v in sorted(why.items(), key=lambda kv: -kv[1])[:5])
                p.skip("atm_hop", f"no public tile near the HoP office passes the rules ({top or 'no public tiles'})")

    # -- cash registers: on the counter between staff and customers --
    def register(slot, anchors, worker):
        if pinned(slot, "CashRegister"):
            return
        if not p.tiles_of(*[a for grp in anchors for a in grp]):
            return p.skip(slot, "no " + " / ".join(anchors[0]) + " on this map")
        workers = p.tiles_of(worker)
        best = None
        for group in anchors:                   # kinds of anchors, most telling first
            ts = p.tiles_of(*group)
            if ts and workers:                  # the real bar / kitchen, not an abandoned one in maintenance
                near = {t: min(dist(t, w) for w in workers) for t in ts}
                ts = [t for t in ts if near[t] <= min(near.values()) + 8]
            for a in ts:
                staff = g.flood([a] + [add(a, d) for d in N4], through_open_doors=False)
                if not staff or len(staff) > 400:
                    continue
                for s in staff:
                    for d in N4:
                        t = add(s, d)
                        f = p.counter_ok(t, staff)
                        if f is None:
                            continue
                        # customers have to be able to get there without an ID
                        if add(t, f) not in p.public:
                            continue
                        score = dist(t, a)
                        if best is None or (score, t) < (best[0], best[1]):
                            best = (score, t, f)
            if best:
                break
        if best is None:
            return p.skip(slot, "no free counter tile between staff and the public")
        p.put_table(slot, "CashRegister", best[1], best[2], "(counter)")

    register("register_bar", [["BoozeDispenser", "VendingMachineBooze"], ["SpawnPointBartender"]],
             "SpawnPointBartender")
    register("register_kitchen", [["VendingMachineChefvend"], ["SpawnPointChef"], ["KitchenMicrowave"]],
             "SpawnPointChef")

    # -- staff devices: in the department's common room, never in a head's office --
    sec_room, sec_focus = department(["SpawnPointSecurityOfficer", "SpawnPointSecurityCadet"],
                                     ["ComputerCriminalRecords", "VendingMachineSec", "LockerSecurityFilled"],
                                     HEAD_SPAWNS + ("SpawnPointDetective",))
    one("fine_terminal", "FineTerminal", sec_room or (), sec_focus, limit=20)
    one("board_security", "TaskBoard", sec_room or (), sec_focus, limit=20)
    for slot, spawns, anchors in (
            ("board_cargo", ["SpawnPointCargoTechnician"], ["ComputerCargoOrders", "VendingMachineCargoDrobe"]),
            ("board_engineering", ["SpawnPointStationEngineer", "SpawnPointTechnicalAssistant"],
             ["VendingMachineEngivend", "VendingMachineYouTool", "LockerEngineerFilled"]),
            ("board_medical", ["SpawnPointMedicalDoctor", "SpawnPointMedicalIntern"],
             ["VendingMachineMedical", "LockerMedicalFilled", "ComputerCrewMonitoring"]),
            ("board_science", ["SpawnPointScientist", "SpawnPointResearchAssistant"],
             ["ComputerResearchAndDevelopment", "Protolathe", "LockerScienceFilled"])):
        room, focus = department(spawns, anchors)
        one(slot, "TaskBoard", room or (), focus, limit=20)
        if slot == "board_cargo":
            # the QM's personal slot machine: in the QM's office, else in the cargo staff area, never public
            qm = p.tiles_of("SpawnPointQuartermaster") or p.tiles_of("LockerQuarterMasterFilled")
            if qm:
                office_tiles = [t for t in p.room(qm[0]) if t not in p.public] if len(p.room(qm[0])) <= 120 else []
                rest = [t for t in (room or ()) if t not in p.public]
                one("slot_highroller", "SlotMachineHighRoller", office_tiles, qm[0], limit=25,
                    note="(QM office / cargo)", more=(rest, list(room or ())))
            else:
                staff = [t for t in (room or ()) if t not in p.public]
                one("slot_highroller", "SlotMachineHighRoller", staff, focus, limit=25, note="(cargo)")

    # -- service: order console (only if the map has none) and board, in the service staff area --
    svc_room, svc_focus = department(["SpawnPointBartender", "SpawnPointChef", "SpawnPointBotanist",
                                      "SpawnPointServiceWorker"], [SERVICE_CONSOLE, "VendingMachineBooze"], ())
    if p.tiles_of(SERVICE_CONSOLE):
        at = p.tiles_of(SERVICE_CONSOLE)[0]
        near = p.zone([add(at, d) for d in N4 if g.walkable(add(at, d))], at)
        one("board_service", "TaskBoard", near, at, limit=20, more=(area(at), svc_room or ()))
    else:
        telepad = [e for e in mf.on_grid() if e.proto == "CargoTelepad"]
        extra = ""
        if telepad:
            extra = (f"    - type: DeviceLinkSource\n      linkedPorts:\n        {telepad[0].uid}:\n"
                     f"        - - OrderSender\n          - OrderReceiver\n")
        one("service_console", SERVICE_CONSOLE, svc_room or (), svc_focus, limit=20, extra=extra)
        one("board_service", "TaskBoard", svc_room or (), svc_focus, limit=20)

    # Everything below was added later and comes last, so it never takes a tile from the devices above.
    # -- jukebox: a map without one gets one in the public bar --
    if not p.tiles_of(JUKEBOX) or "jukebox" in pins:
        rooms = {}
        for t in p.tiles_of("StoolBar", "BoozeDispenser", "VendingMachineBooze"):
            if p.room(t) & p.public:
                rooms.setdefault(p.room(t), []).append(t)
        if not rooms and "jukebox" not in pins:
            p.skip("jukebox", "no public bar on this map")
        else:
            room, pts = max(rooms.items(), key=lambda kv: len(kv[1])) if rooms else ((), [(0, 0)])
            focus = centroid(pts)
            one("jukebox", JUKEBOX, [t for t in room if t in p.public], focus, True, front=1,
                more=([t for t in p.public if dist(t, focus) <= 14],), note="(bar)")

    plan_radio(p, pins, pinned, area, conv)
    return own, p


STUDIO_ROOMS = ((("SpawnPointReporter", "ComputerMassMedia"), "reporter's office"),
                (("SpawnPointLibrarian",), "library"),
                (("SpawnPointMusician",), "musician's room"),
                (("DefaultStationBeaconTheater", "SpawnPointClown", "SpawnPointMime"), "theatre"))
STUDIO = (("radio_server", "StationRadioServer"), ("radio_rig", "StationRadioRig"), ("radio_player", "VinylPlayer"))
LINK_PORTS = {"radio_player": "VinylPlayerPort", "radio_server": "StationRadioServerPort"}


def plan_radio(p, pins, pinned, area, conv=None):
    """Station radio like on Goob-Station: a studio in an existing room and receivers on tables around the station."""
    g = p.g

    def tables(tiles, focus, limit=12):
        return [t for _, t in sorted((dist(t, focus), t) for t in tiles if dist(t, focus) <= limit and p.table_ok(t))]

    def fit(tiles, anchor):
        """Where server, rig and vinyl player go in a room: {slot: (tile, facing, on a table)} or a reason.

        The server stands on the floor. Rig and vinyl player go on tables (like on Goob) and take a floor tile
        only if the room has no free table left."""
        held = []

        def floor(focus):
            # against a wall if the room has such a tile, else free standing
            got = p.best(tiles, focus, limit=12, front=1) or p.best(tiles, focus, limit=12, wall=False)
            if got:
                p.taken[got[0]] = "?"
                held.append(got[0])
            return got and (got[0], got[1], False)

        try:
            out = {"radio_server": floor(anchor)}
            if not out["radio_server"]:
                return "no free tile for the server"
            at = out["radio_server"][0]
            free = tables(tiles, at)
            for slot in ("radio_rig", "radio_player"):
                out[slot] = (free.pop(0), (0, -1), True) if free else floor(at)
                if not out[slot]:
                    return "no free table or tile for the " + ("rig" if slot == "radio_rig" else "vinyl player")
            return out
        finally:
            for t in held:
                del p.taken[t]

    # the studio: the first room that has space for server, rig and vinyl player
    studio = what = anchor = None
    tried = []
    seen = set()
    rooms = [([a], name) for anchors, name in STUDIO_ROOMS for a in p.tiles_of(*anchors)]
    if conv and conv.get("at"):
        # a converted room comes first
        rooms.insert(0, ([tuple(int(v) for v in conv["at"])], conv.get("room", "converted room")))
    for anchors, name in rooms:
        for a in anchors:
            room = p.room(a)
            if not room or room in seen:
                continue
            seen.add(room)
            got = fit([t for t in room if dist(t, a) <= 12], a)
            if isinstance(got, str):
                tried.append(f"{name}: {got}")
                continue
            studio, what, anchor = got, name, a
            break
        if studio:
            break

    if not studio and not any(slot in pins for slot, _ in STUDIO):
        why = "; ".join(tried) or "no reporter's office, library, musician's room or theatre on this map"
        for slot in ("radio_server", "radio_rig", "radio_player", "radio_vinyls", "radio_host_spawn"):
            p.skip(slot, why)
        return

    for slot, proto in STUDIO:
        if pinned(slot, proto):
            continue
        if not studio:
            p.skip(slot, "no studio room found")
        elif studio[slot][2]:
            p.put_table(slot, proto, studio[slot][0], studio[slot][1], f"({what}, table)")
        else:
            p.put(slot, proto, studio[slot][0], studio[slot][1], note=f"({what})")
    where = {slot: t for slot, proto, t, _, _ in p.result if proto}
    rig = where.get("radio_rig")
    focus = where.get("radio_server") or rig or anchor
    # the links are saved on the two sources: vinyl player -> rig, server -> rig
    if rig:
        for i, (slot, proto, t, f, extra) in enumerate(p.result):
            if proto and slot in LINK_PORTS:
                link = (f"    - type: DeviceLinkSource\n      linkedPorts:\n        {UID % 'radio_rig'}:\n"
                        f"        - - {LINK_PORTS[slot]}\n          - StationRadioRigPort\n")
                p.result[i] = (slot, proto, t, f, extra + link)

    room = [t for t in (p.room(focus) if focus else ()) if dist(t, focus) <= 12]
    if not pinned("radio_vinyls", "CrateRadioHostVinyls"):
        got = p.best(room, focus, limit=12, wall=False, power=False) if focus else None
        if not got and focus:
            # a small room: a crate can be pushed aside, so any free tile that is not in front of a door will do
            spare = sorted((dist(t, focus), t) for t in room
                           if p.free(t) and t not in p.fronts and all(k.clear for k, _ in g.at.get(t, ()))
                           and not any(g.has(add(t, d), "door") for d in N4))
            got = spare and (spare[0][1], (0, -1))
        if got:
            p.put("radio_vinyls", "CrateRadioHostVinyls", got[0], (0, -1))
            p.fronts.discard(add(got[0], (0, -1)))       # a crate has no front
        else:
            p.skip("radio_vinyls", "no free tile in the studio")
    if not pinned("radio_host_spawn", "SpawnPointRadioHost"):
        free = sorted((dist(t, focus), t) for t in room
                      if p.free(t) and all(k.clear or k.item for k, _ in g.at.get(t, ()))) if focus else []
        if free:
            p.result.append(("radio_host_spawn", "SpawnPointRadioHost", free[0][1], (0, -1), ""))
            p.log(f"  {'radio_host_spawn':17s} {'SpawnPointRadioHost':26s} @ {free[0][1][0]},{free[0][1][1]} ")
        else:
            p.skip("radio_host_spawn", "no free tile in the studio")

    # receivers: one per room, on a table, not right next to another one
    placed = []

    def receiver(slot, tiles, focus, optional=False):
        if pinned(slot, "StationRadioReceiver"):
            placed.extend(t for s, pr, t, _, _ in p.result if s == slot and pr)
            return
        for t in tables(tiles, focus):
            if all(dist(t, o) >= 6 for o in placed):
                placed.append(t)
                return p.put_table(slot, "StationRadioReceiver", t, (0, -1))
        if not optional:
            p.skip(slot, "no free powered table in the room")

    if focus:
        receiver("radio_recv_studio", room, focus, optional=True)
    for name, beacons in RECEIVER_ROOMS:
        at = next((ts[0] for ts in (p.tiles_of(b) for b in beacons) if ts), None)
        slot = "radio_recv_" + name
        if at is None:
            if slot in pins:
                pinned(slot, "StationRadioReceiver")
            continue
        receiver(slot, area((at[0] + 0.5, at[1] + 0.5), 12), at)


def facing_rot(f):
    return FACING[f]


def apply(mf, own, placer, db):
    """True if the file changed."""
    def no_rot(proto):          # Transform.noRot: the game logs an error for such an entity saved with a rotation
        return bool((db.comps(proto).get("Transform") or {}).get("noRot"))

    want = sorted((proto, t, False) for _, proto, t, _, _ in placer.result if proto)
    have = sorted((e.proto, e.tile, no_rot(db.current(e.proto)) and "      rot: " in mf.text[e.start:e.end])
                  for e in own)
    if want == have:
        return False
    mf.remove(own)
    mf.commit()
    mf._parse()
    placed = [r for r in placer.result if r[1]]
    uids = {slot: mf.max_uid + 1 + i for i, (slot, _, _, _, _) in enumerate(placed)}
    for _, proto, t, f, extra in placed:
        extra = re.sub(r"@uid:(\w+)@", lambda m: str(uids[m.group(1)]), extra)
        mf.add(proto, t, 0.0 if no_rot(proto) else facing_rot(f), extra)
    mf.commit()
    return True


def main(argv):
    write = "--write" in argv
    preview = None
    paths = []
    it = iter(argv)
    for a in it:
        if a == "--preview":
            preview = next(it)
        elif not a.startswith("--"):
            paths.append(a)
    if not paths:
        print(__doc__)
        return 1
    pins_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "iss14_placements.json")
    pins = json.load(open(pins_path, encoding="utf-8")) if os.path.exists(pins_path) else {}
    db = ProtoDB()
    for path in paths:
        name = os.path.splitext(os.path.basename(path))[0]
        if name in NOT_STATIONS:
            print(f"== {name}: skipped (not handled by this tool)")
            continue
        print(f"== {name}")
        mf = MapFile(path)
        own, placer = plan(mf, db, pins.get(name), print)
        placed = [r for r in placer.result if r[1]]
        print(f"  -> {len(placed)} placed, {len(placer.result) - len(placed)} not placed, {len(own)} old removed")
        if preview:
            from iss14_map_preview import render_plan
            os.makedirs(preview, exist_ok=True)
            render_plan(mf, db, own, placer, os.path.join(preview, name + ".png"))
        if write:
            print("  written" if apply(mf, own, placer, db) and not mf.save() else "  unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
