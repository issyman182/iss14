#!/usr/bin/env python3
"""iss14: draws parts of a station map with the game's own sprites, for checking planned device placements.

Used by iss14_place_devices.py --preview DIR (one PNG per map). Stand-alone:

    python Tools/iss14_map_preview.py Resources/Maps/packed.yml X Y [RADIUS] out.png

It is a schematic, not the game renderer: no lighting, no decals, no smoothed wall edges; cables and pipes under
the floor are left out.
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iss14_maplib import MapFile, ProtoDB, Grid, ROOT, tile_of
from PIL import Image, ImageDraw, ImageFont

PX = 32
TEXTURES = os.path.join(ROOT, "Resources", "Textures")
DEPTHS = ["LowFloors", "ThickPipe", "ThickWire", "ThinPipe", "ThinWire", "BelowFloor", "FloorTiles", "FloorObjects",
          "Puddles", "HighFloorObjects", "DeadMobs", "SmallMobs", "Walls", "WallTops", "Objects", "SmallObjects",
          "WallMountedItems", "Items", "Mobs", "OverMobs", "Doors", "BlastDoors", "Overdoors", "Effects", "Ghosts",
          "Overlays"]
DIRS = {0: 0, 2: 1, 1: 2, 3: 3}      # quarter turns counter-clockwise from south -> rsi direction (S, N, E, W)


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf",
              "/System/Library/Fonts/Supplemental/Arial Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def first(v):
    """Prototypes made with CreateVariants carry a list of values per variant: draw the first."""
    if isinstance(v, dict):
        vals = v.get("values") or [x[0] for x in v.get("sequences") or () if x]
        return vals[0] if vals else None
    return v


class Sprites:
    def __init__(self, db: ProtoDB):
        self.db = db
        self.rsi = {}
        self.frames = {}
        self.tile_img = {}

    def _rsi(self, path):
        got = self.rsi.get(path)
        if got is None:
            got = {}
            try:
                with open(os.path.join(TEXTURES, path, "meta.json"), encoding="utf-8-sig") as f:
                    meta = json.load(f)
                size = (meta["size"]["x"], meta["size"]["y"])
                got = {s["name"]: (s.get("directions", 1), len(s["delays"][0]) if s.get("delays") else 1, size)
                       for s in meta["states"]}
            except (OSError, ValueError, KeyError):
                pass
            self.rsi[path] = got
        return got

    def frame(self, rsi, state, quarter):
        """Image of one state for a rotation given in quarter turns (None if the state does not exist)."""
        key = (rsi, state, quarter)
        if key in self.frames:
            return self.frames[key]
        img = None
        info = self._rsi(rsi).get(state)
        if info:
            dirs, per_dir, (w, h) = info
            try:
                sheet = Image.open(os.path.join(TEXTURES, rsi, state + ".png")).convert("RGBA")
                idx = (DIRS[quarter] if dirs >= 4 else 0) * per_dir
                cols = max(1, sheet.width // w)
                img = sheet.crop(((idx % cols) * w, (idx // cols) * h, (idx % cols) * w + w, (idx // cols) * h + h))
                if dirs == 1 and quarter:
                    img = img.rotate(90 * quarter)
            except OSError:
                img = None
        self.frames[key] = img
        return img

    def tile(self, name):
        if name not in self.tile_img:
            img = None
            sprite, _ = self.db.tiles.get(name, (None, 1))
            if sprite:
                try:
                    img = Image.open(os.path.join(ROOT, "Resources", sprite.lstrip("/"))).convert("RGBA")
                    img = img.crop((0, 0, PX, PX))
                except OSError:
                    img = None
            self.tile_img[name] = img
        return self.tile_img[name]

    def entity(self, proto, rot):
        """[image, ...] bottom to top for an entity, and its draw depth."""
        c = self.db.comps(proto)
        sp = c.get("Sprite")
        if not sp or "SubFloorHide" in c:
            return [], 0
        depth = first(sp.get("drawdepth", "Objects"))
        depth = DEPTHS.index(depth) if depth in DEPTHS else DEPTHS.index("Objects")
        quarter = int(round(rot / (math.pi / 2))) % 4
        if sp.get("noRot"):
            quarter = 0
        base = first(sp.get("sprite"))
        if base and base.startswith("Markers/") or "Marker" in proto:
            return [], depth
        layers = sp.get("layers") or [{"state": sp.get("state")}]
        if "Firelock" in c:                 # open (retracted) in a normal round
            layers = [{"state": "open"}] if "open" in self._rsi(base or "") else layers[:1]
        out = []
        for layer in layers:
            if not isinstance(layer, dict) or layer.get("visible", True) is False:
                continue
            rsi = first(layer.get("sprite", base))
            state = first(layer.get("state"))
            if state is True:
                state = "on"
            elif state is False:
                state = "off"
            if not rsi:
                continue
            states = self._rsi(rsi)
            if state is None or str(state) not in states:
                icon = (c.get("Icon") or {}).get("state")
                state = next((s for s in (icon, "full", "icon") if s in states), None) if len(layers) == 1 else None
            if state is None:
                continue
            img = self.frame(rsi, str(state), quarter)
            if img is not None:
                out.append(img)
        return out, depth

    def offset(self, proto, rot):
        """Sprite offset in tiles, turned with the entity."""
        off = (self.db.comps(proto).get("Sprite") or {}).get("offset")
        if not off:
            return 0.0, 0.0
        try:
            ox, oy = (float(v) for v in str(off).split(","))
        except ValueError:
            return 0.0, 0.0
        return (ox * math.cos(rot) - oy * math.sin(rot), ox * math.sin(rot) + oy * math.cos(rot))


def draw_region(grid: Grid, sprites: Sprites, x0, y0, x1, y1, extra=()):
    """Tiles x0..x1, y0..y1 (inclusive). extra: [(proto, tile, rot)] drawn in addition to the map's entities."""
    w, h = x1 - x0 + 1, y1 - y0 + 1
    im = Image.new("RGBA", (w * PX, h * PX), (8, 8, 16, 255))
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            name = grid.tiles.get((x, y))
            if name is None:
                continue
            t = sprites.tile(name)
            at = ((x - x0) * PX, (y1 - y) * PX)
            if t is not None:
                im.paste(t, at)
            else:
                ImageDraw.Draw(im).rectangle([at, (at[0] + PX - 1, at[1] + PX - 1)], fill=(60, 60, 70, 255))
    todo = []
    for (x, y), l in grid.at.items():
        if x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1:
            for k, e in l:
                todo.append((k.proto, e.pos, e.rot, k))
    for proto, t, rot in extra:
        todo.append((proto, (t[0] + 0.5, t[1] + 0.5), rot, grid.kind(proto)))
    drawn = []
    for proto, pos, rot, k in todo:
        imgs, depth = sprites.entity(proto, rot)
        if k.spawner and not imgs:
            imgs = None
        ox, oy = sprites.offset(proto, rot)
        pos = (pos[0] + ox, pos[1] + oy)
        drawn.append((depth, pos[1] * -1, proto, pos, imgs, k))
    drawn.sort(key=lambda d: (d[0], d[1]))
    d = ImageDraw.Draw(im)
    for depth, _, proto, pos, imgs, k in drawn:
        cx, cy = (pos[0] - x0) * PX, (y1 + 1 - pos[1]) * PX
        if imgs is None:                # random spawner: something will stand here in the round
            d.rectangle([cx - 11, cy - 11, cx + 11, cy + 11], outline=(150, 150, 160, 255))
            d.text((cx - 4, cy - 7), "?", fill=(170, 170, 180, 255))
            continue
        for img in imgs:
            layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
            layer.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2)))
            im.alpha_composite(layer)
    return im


LABELS = {"slot_1": "Slot machine", "slot_2": "Slot machine", "slot_highroller": "High roller slot",
          "atm_casino": "ATM", "chip_exchanger": "Chip exchanger", "atm_hop": "ATM (HoP line)",
          "register_bar": "Cash register (bar)", "register_kitchen": "Cash register (kitchen)",
          "fine_terminal": "Legal terminal", "board_service": "Task board (service)",
          "board_cargo": "Task board (cargo)", "board_engineering": "Task board (engineering)",
          "board_medical": "Task board (medical)", "board_science": "Task board (science)",
          "board_security": "Task board (security)", "service_console": "Service order console"}
GREEN, RED, AMBER = (40, 255, 90, 255), (255, 40, 40, 255), (255, 190, 90, 255)


def render_plan(mf: MapFile, db: ProtoDB, own, placer, out, scale=2, pad=6):
    """One PNG: a panel per group of new devices (numbered, green), old positions marked with a red cross."""
    from iss14_place_devices import FACING
    grid = placer.g
    sprites = Sprites(db)
    placed = [(i + 1, s, p, t, f) for i, (s, p, t, f, _) in enumerate(r for r in placer.result if r[1])]
    missing = [(s, why) for s, p, _, _, why in placer.result if not p]
    groups = []
    for item in placed:
        for grp in groups:
            if any(abs(item[3][0] - o[3][0]) <= 8 and abs(item[3][1] - o[3][1]) <= 8 for o in grp):
                grp.append(item)
                break
        else:
            groups.append([item])
    name = os.path.splitext(os.path.basename(mf.path))[0]
    f_big, f_small, f_num = font(26), font(18), font(20)
    s = PX * scale
    panels = []
    for grp in groups:
        xs = [g[3][0] for g in grp]
        ys = [g[3][1] for g in grp]
        x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
        im = draw_region(grid, sprites, x0, y0, x1, y1, [(p, t, FACING[f]) for _, _, p, t, f in grp])
        im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        d = ImageDraw.Draw(im)
        for e in own:
            x, y = e.tile
            if x0 <= x <= x1 and y0 <= y <= y1:
                px, py = (x - x0) * s, (y1 - y) * s
                d.line([px + 14, py + 14, px + s - 14, py + s - 14], fill=RED, width=5)
                d.line([px + s - 14, py + 14, px + 14, py + s - 14], fill=RED, width=5)
        for n, slot, _, t, _ in grp:
            px, py = (t[0] - x0) * s, (y1 - t[1]) * s
            d.rectangle([px, py, px + s - 1, py + s - 1], outline=GREEN, width=4)
            label = str(n)
            tw = d.textlength(label, font=f_num)
            d.rectangle([px, py, px + tw + 9, py + 24], fill=(0, 0, 0, 230))
            d.text((px + 5, py + 1), label, fill=GREEN, font=f_num)
        legend = "     ".join(f"{n}  {LABELS.get(slot, slot)}  ({t[0]}, {t[1]})" for n, slot, _, t, _ in grp)
        lines = []
        for part in legend.split("     "):                # wrap the legend to the panel width
            if lines and d.textlength(lines[-1] + "     " + part, font=f_small) < im.width - 12:
                lines[-1] += "     " + part
            else:
                lines.append(part)
        panels.append((im, lines))
    head_h = 52 + (30 + 24 * len(missing) if missing else 0)
    # flow the panels into rows
    max_w = 2700
    rows, x = [[]], 0
    for im, lines in panels:
        if rows[-1] and x + im.width > max_w:
            rows.append([])
            x = 0
        rows[-1].append((im, lines, x))
        x += im.width + 20
    row_h = [max(im.height + 26 * len(lines) for im, lines, _ in row) + 30 for row in rows if row]
    width = max([x + im.width for row in rows for im, _, x in row] + [900])
    total = Image.new("RGBA", (width, head_h + sum(row_h)), (20, 22, 30, 255))
    d = ImageDraw.Draw(total)
    d.text((12, 10), f"{name}: {len(placed)} devices   green = new   red cross = old position", fill="white",
           font=f_big)
    y = 52
    if missing:
        d.text((12, y), "Not placed (no tile passes the rules):", fill=AMBER, font=f_small)
        y += 26
        for slot, why in missing:
            d.text((30, y), f"{LABELS.get(slot, slot)}: {why}", fill=AMBER, font=f_small)
            y += 24
    y = head_h
    for row, h in zip([r for r in rows if r], row_h):
        for im, lines, x in row:
            yy = y
            for line in lines:
                d.text((x + 6, yy + 2), line, fill=(120, 255, 150, 255), font=f_small)
                yy += 26
            total.paste(im, (x, yy))
        y += h
    total.convert("RGB").save(out, optimize=True)


if __name__ == "__main__":
    if len(sys.argv) < 5:
        print(__doc__)
        sys.exit(1)
    mf = MapFile(sys.argv[1])
    db = ProtoDB()
    cx, cy = int(sys.argv[2]), int(sys.argv[3])
    r = int(sys.argv[4]) if len(sys.argv) > 5 else 10
    im = draw_region(Grid(mf, db), Sprites(db), cx - r, cy - r, cx + r, cy + r)
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).convert("RGB").save(sys.argv[-1])
