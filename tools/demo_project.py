#!/usr/bin/env python3
"""Writes the demonstration projects shown in the site screenshots.

Each scene is one sheet of artwork that shows a family of functions at its best:

  bottega     a plywood sheet of small products on four layers: clock, door
              sign, coasters, gear, key tags, framed photo, ornaments
  rosone      a pierced rosette built from three marks repeated around a centre
  alfabeto    a set of wooden letters, loosely laid out, for the nesting
  meccanismo  three meshing wheels, their plate, a comb bracket and a cam
  skyline     a city in three planes, as they will be stacked
  puzzle      a photo to engrave and cut into interlocking pieces
  tool-<name> what one drawing tool makes, with its clicks numbered (see TOOLS)

  demo_project.py <out.spark> [--scene <name>] [--lang it|en] [--ids <ids.json>]

The file is a real project container: the application loads it like any saved
project. The lettering is outlined from the Roboto font bundled with the
application; the photo is drawn by this script. Standard library only.
"""
import hashlib
import json
import math
import os
import struct
import sys
import zlib

# The application checkout, for the font the scenes are drawn with.
ROOT = os.path.abspath(os.environ.get("SPARKLINE_APP") or os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "SparkLine-Standalone"))
if not os.path.isdir(os.path.join(ROOT, "assets", "fonts")):
    raise SystemExit(f"Application checkout not found at {ROOT}: set SPARKLINE_APP")
FONT = os.path.join(ROOT, "assets", "fonts", "text", "Roboto-Bold.ttf")

# key: (Italian, English). Object keys may end in digits: "tag2" is named by "tag".
NAMES = {
    "job": ("Lavoro 1", "Job 1"),
    "engrave": ("Incisione", "Engrave"), "score": ("Marcatura", "Score"),
    "photo": ("Foto", "Photo"), "cut": ("Taglio", "Cut"),
    "far": ("Piano lontano", "Far plane"), "mid": ("Piano medio", "Middle plane"),
    "near": ("Primo piano", "Near plane"),
    # Workshop sheet
    "bottega": ("Bottega — foglio dimostrativo", "Workshop — demo sheet"),
    "plywood": ("Compensato 300 × 200", "Plywood 300 × 200"),
    "clock": ("Orologio", "Clock"), "clock_face": ("Quadrante", "Clock face"),
    "clock_hole": ("Foro centrale", "Centre hole"), "ticks": ("Tacche", "Tick marks"),
    "numerals": ("Numeri", "Numerals"), "brand": ("Marchio", "Brand"),
    "hour_hand": ("Lancetta delle ore", "Hour hand"), "minute_hand": ("Lancetta dei minuti", "Minute hand"),
    "sign": ("Targa", "Sign"), "sign_border": ("Bordo della targa", "Sign border"),
    "sign_text": ("Scritta", "Lettering"), "flourish": ("Svolazzo", "Flourish"),
    "motif": ("Fogliolina", "Small leaf"), "hex": ("Sottobicchiere esagonale", "Hexagonal coaster"),
    "hex_border": ("Bordo esagonale", "Hexagonal border"), "flower": ("Fiore", "Flower"),
    "round": ("Sottobicchiere tondo", "Round coaster"), "round_border": ("Anello", "Ring"),
    "rose": ("Rosa dei venti", "Compass rose"), "gear": ("Ingranaggio", "Gear"),
    "frame": ("Cornice", "Frame"), "picture": ("Fotografia", "Photograph"),
    "tag": ("Portachiavi", "Key tag"), "tag_star": ("Stella incisa", "Engraved star"),
    "tag_heart": ("Cuore inciso", "Engraved heart"), "tag_drop": ("Goccia incisa", "Engraved drop"),
    "badge_circle": ("Disco", "Disc"), "badge_star": ("Stella", "Star"),
    "heart": ("Cuore", "Heart"), "leaf": ("Foglia", "Leaf"), "leaf_rib": ("Nervatura", "Midrib"),
    # Rosette
    "rosone": ("Rosone traforato", "Pierced rosette"), "panel": ("Pannello 200 × 200", "Panel 200 × 200"),
    "disc": ("Disco", "Disc"), "petal": ("Petalo", "Petal"), "bud": ("Bocciolo", "Bud"),
    "drop": ("Goccia", "Drop"), "pearl": ("Perla", "Pearl"), "ring": ("Anello", "Ring"),
    "guide": ("Cerchio guida", "Guide circle"), "seed": ("Seme", "Seed"), "core": ("Stella centrale", "Centre star"),
    # Alphabet
    "alfabeto": ("Alfabeto di legno", "Wooden alphabet"), "letter": ("Lettera", "Letter"),
    # Mechanism
    "meccanismo": ("Meccanismo a ingranaggi", "Gear mechanism"),
    "wheel": ("Ruota", "Wheel"), "plate": ("Piastra", "Plate"), "pitch": ("Primitive", "Pitch circles"),
    "axes": ("Assi", "Centre lines"), "bracket": ("Staffa a pettine", "Comb bracket"),
    "cam_disc": ("Camma: disco", "Cam: disc"), "cam_lobe": ("Camma: lobo", "Cam: lobe"),
    "spacer": ("Distanziale", "Spacer"),
    # Skyline
    "skyline": ("Città a strati", "Layered skyline"), "sun": ("Sole", "Sun"),
    "towers": ("Torri lontane", "Far towers"), "blocks": ("Palazzi", "Blocks"),
    "houses": ("Case in primo piano", "Front houses"), "windows": ("Finestre", "Windows"),
    "border": ("Cornice", "Frame"),
    # Jigsaw
    "puzzle": ("Puzzle fotografico", "Photo jigsaw"), "pieces": ("Tessere", "Pieces"),
    "outline": ("Contorno", "Outline"),
    # Basic shapes
    "forme": ("Forme di base", "Basic shapes"), "card": ("Rettangolo", "Rectangle"),
    "hexagon": ("Esagono", "Hexagon"), "octagon": ("Ottagono", "Octagon"),
    "triangle": ("Triangolo", "Triangle"), "pointed": ("Stella", "Star"),
    "circle": ("Cerchio", "Circle"), "ellipse": ("Ellisse", "Ellipse"),
    # Blank tags, for the text and code panels
    "insegna": ("Targhette da incidere", "Tags to engrave"), "blank": ("Targhetta", "Tag"),
    "eyelet": ("Occhiello", "Eyelet"), "ornament": ("Fregio", "Ornament"),
    # A grid of tags sharing their edges
    "targhette": ("Griglia di targhette", "Grid of tags"), "plate_tag": ("Targhetta", "Tag"),
    "plate_hole": ("Foro", "Hole"), "plate_star": ("Stella incisa", "Engraved star"),
    # One order made of three Jobs, a material each, with their Pages
    "ordine": ("Ordine per il mercatino", "Order for the craft fair"),
    "job_plywood": ("Compensato 3 mm", "Plywood 3 mm"), "job_acrylic": ("Acrilico 3 mm", "Acrylic 3 mm"),
    "job_birch": ("Betulla 6 mm", "Birch 6 mm"),
    # What a maker would jot down for each material: the notes of the Jobs.
    "note_plywood": ("Pioppo 3 mm, lato chiaro in alto.\nFuoco: 4 mm dal piano. Mascherare prima di incidere.\n"
                     "Consegna: sabato, banco 12.",
                     "Poplar 3 mm, light side up.\nFocus: 4 mm above the bed. Mask before engraving.\n"
                     "Delivery: Saturday, stall 12."),
    "note_acrylic": ("Acrilico colato, togliere la pellicola solo sopra.\nAria assistita al minimo.",
                     "Cast acrylic, peel the film on the top side only.\nAir assist at minimum."),
    "note_birch": ("Betulla 6 mm: due passate sul taglio.\nControllare il fuoco a ogni foglio.",
                   "Birch 6 mm: two passes on the cut.\nCheck the focus on every sheet."),
    "page_clock": ("Orologio e sottobicchieri", "Clock and coasters"), "page_tags": ("Targhette", "Tags"),
    "page_rosette": ("Rosone", "Rosette"), "page_skyline": ("Città a strati", "Layered skyline"),
    "page_gears": ("Ingranaggi", "Gears"), "page_letters": ("Alfabeto", "Alphabet"),
    # One small sheet per drawing tool
    "nodi": ("Nodi", "Nodes"), "shield": ("Scudo", "Shield"), "bracket": ("Staffa", "Bracket"),
    "bow": ("Archetto", "Bow"),
    "riduci": ("Curva importata", "Imported curve"), "curve": ("Contorno", "Outline"),
    "incroci": ("Incroci", "Crossings"), "star": ("Stella intrecciata", "Interlaced star"),
    "ottagono": ("Ottagono", "Octagon"), "octagon": ("Ottagono", "Octagon"),
    "vuoto": ("Foglio vuoto", "Empty sheet"),
    # Two small sheets for the editing commands
    "tratti": ("Sagome e tratti", "Shapes and strokes"), "slot": ("Asola", "Slot"),
    "limit": ("Limite", "Boundary"), "rod": ("Asta", "Rod"), "stroke": ("Tratto", "Stroke"),
    "copie": ("Copie", "Copies"), "curve": ("Curva", "Curve"),
    "strumenti": ("Strumenti di disegno", "Drawing tools"), "offcut": ("Ritaglio 120 × 80", "Offcut 120 × 80"),
    "pentagon": ("Poligono", "Polygon"), "dual": ("Stella doppia", "Dual star"),
    "segment": ("Linea", "Line"), "polyline": ("Polilinea", "Polyline"), "arc": ("Arco", "Arc"),
    "bezier": ("Curva di Bézier", "Bézier curve"), "bspline": ("B-spline", "B-spline"),
    "mark": ("Punto", "Point"), "number": ("Numero", "Number"), "construction": ("Guida", "Guide"),
}
# The stage of a layer is named after its mode, as the application does.
STAGES = {"Line": ("Linea", "Line"), "Fill": ("Riempimento", "Fill"), "Image": ("Immagine", "Image")}

# Processing settings a scene can pick from: palette key, colour, mode, speed, power.
LAYER_KINDS = {
    "engrave": ("Blue", [26, 89, 255], "Fill", 3000.0, 35.0),
    "score": ("Green", [51, 204, 77], "Line", 1800.0, 18.0),
    "photo": ("Orange", [255, 115, 13], "Image", 3000.0, 40.0),
    "far": ("Cyan", [26, 204, 230], "Line", 260.0, 85.0),
    "mid": ("Purple", [179, 64, 230], "Line", 260.0, 85.0),
    "near": ("Red", [255, 31, 51], "Line", 260.0, 85.0),
    "cut": ("Red", [255, 31, 51], "Line", 240.0, 85.0),
}


# ---- paths in millimetres ---------------------------------------------------

class Path:
    def __init__(self):
        self.ops = []
        self.at = (0.0, 0.0)

    def M(self, x, y):
        self.ops.append(("M", (x, y)))
        self.at = (x, y)
        return self

    def L(self, x, y):
        self.ops.append(("L", (x, y)))
        self.at = (x, y)
        return self

    def Q(self, a, b):
        self.ops.append(("Q", a, b))
        self.at = b
        return self

    def C(self, a, b, c):
        self.ops.append(("C", a, b, c))
        self.at = c
        return self

    def Z(self):
        self.ops.append(("Z",))
        return self

    def arc(self, cx, cy, r, start, end, move=False):
        """Circular arc in degrees; positive angles turn clockwise on screen."""
        pieces = max(1, math.ceil(abs(end - start) / 90.0))
        step = math.radians(end - start) / pieces
        k = 4.0 / 3.0 * math.tan(step / 4.0)
        a = math.radians(start)
        first = (cx + r * math.cos(a), cy + r * math.sin(a))
        (self.M if move else self.L)(*first)
        for _ in range(pieces):
            b = a + step
            p0 = (cx + r * math.cos(a), cy + r * math.sin(a))
            p3 = (cx + r * math.cos(b), cy + r * math.sin(b))
            self.C((p0[0] - k * r * math.sin(a), p0[1] + k * r * math.cos(a)),
                   (p3[0] + k * r * math.sin(b), p3[1] - k * r * math.cos(b)), p3)
            a = b
        return self

    def circle(self, cx, cy, r):
        return self.arc(cx, cy, r, 0, 360, move=True).Z()

    def polygon(self, points):
        self.M(*points[0])
        for point in points[1:]:
            self.L(*point)
        return self.Z()

    def rounded(self, x, y, w, h, r):
        self.arc(x + w - r, y + r, r, -90, 0, move=True)
        self.arc(x + w - r, y + h - r, r, 0, 90)
        self.arc(x + r, y + h - r, r, 90, 180)
        self.arc(x + r, y + r, r, 180, 270)
        return self.Z()

    def add(self, other):
        self.ops.extend(other.ops)
        return self

    def bounds(self):
        xs, ys = [], []
        at = (0.0, 0.0)
        for op in self.ops:
            if op[0] in ("M", "L"):
                points = [op[1]]
            elif op[0] == "Q":
                points = [quad(at, op[1], op[2], t / 24) for t in range(1, 25)]
            elif op[0] == "C":
                points = [cubic(at, op[1], op[2], op[3], t / 24) for t in range(1, 25)]
            else:
                continue
            for x, y in points:
                xs.append(x)
                ys.append(y)
            at = op[-1]
        return min(xs), min(ys), max(xs), max(ys)

    def geometry(self):
        """Origin, size and the operations normalised to that box."""
        x0, y0, x1, y1 = self.bounds()
        w, h = max(x1 - x0, 1e-6), max(y1 - y0, 1e-6)
        unit = lambda p: [round((p[0] - x0) / w, 9), round((p[1] - y0) / h, 9)]
        ops = []
        for op in self.ops:
            if op[0] == "Z":
                ops.append("Z")
            elif op[0] in ("M", "L"):
                ops.append({op[0]: unit(op[1])})
            else:
                ops.append({op[0]: [unit(p) for p in op[1:]]})
        return [round(x0, 6), round(y0, 6)], [round(w, 6), round(h, 6)], {"Path": {"ops": ops}}


def quad(p0, p1, p2, t):
    u = 1 - t
    return (u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
            u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1])


def cubic(p0, p1, p2, p3, t):
    u = 1 - t
    return (u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1])


def polar(cx, cy, r, degrees):
    a = math.radians(degrees)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def star(cx, cy, outer, inner, points=5, turn=-90.0):
    return Path().polygon([polar(cx, cy, outer if i % 2 == 0 else inner, turn + i * 180.0 / points)
                           for i in range(points * 2)])


def heart(cx, cy, w, h):
    x, y = cx - w / 2, cy - h / 2
    p = lambda u, v: (x + u * w, y + v * h)
    return (Path().M(*p(0.5, 1.0))
            .C(p(0.18, 0.76), p(0.0, 0.52), p(0.0, 0.3))
            .C(p(0.0, 0.1), p(0.14, 0.0), p(0.27, 0.0))
            .C(p(0.38, 0.0), p(0.46, 0.07), p(0.5, 0.18))
            .C(p(0.54, 0.07), p(0.62, 0.0), p(0.73, 0.0))
            .C(p(0.86, 0.0), p(1.0, 0.1), p(1.0, 0.3))
            .C(p(1.0, 0.52), p(0.82, 0.76), p(0.5, 1.0)).Z())


def leaf(x, y, w, h):
    p = lambda u, v: (x + u * w, y + v * h)
    return (Path().M(*p(0.5, 0.0))
            .C(p(0.95, 0.22), p(1.05, 0.62), p(0.5, 1.0))
            .C(p(-0.05, 0.62), p(0.05, 0.22), p(0.5, 0.0)).Z())


def drop(cx, cy, w, h):
    x, y = cx - w / 2, cy - h / 2
    p = lambda u, v: (x + u * w, y + v * h)
    return (Path().M(*p(0.5, 0.0))
            .C(p(0.62, 0.3), p(1.0, 0.48), p(1.0, 0.7))
            .C(p(1.0, 0.88), p(0.78, 1.0), p(0.5, 1.0))
            .C(p(0.22, 1.0), p(0.0, 0.88), p(0.0, 0.7))
            .C(p(0.0, 0.48), p(0.38, 0.3), p(0.5, 0.0)).Z())


def gear(cx, cy, outer, root, teeth, turn=0.0):
    """The toothed outline only: the caller adds bore and openings."""
    path, pitch = Path(), 360.0 / teeth
    points = []
    for i in range(teeth):
        a = i * pitch - 90 + turn
        points += [polar(cx, cy, root, a - pitch * 0.30), polar(cx, cy, outer, a - pitch * 0.14),
                   polar(cx, cy, outer, a + pitch * 0.14), polar(cx, cy, root, a + pitch * 0.30)]
    return path.polygon(points)


def hand(x, y, length, width):
    """A clock hand lying on its side: round hub with a hole, tapering to a point."""
    hub = width * 0.9
    cy = y + hub
    path = Path().arc(x + hub, cy, hub, 35, 325, move=True)
    path.L(x + length - 1.2, cy - 0.9)
    path.arc(x + length - 1.2, cy, 0.9, -90, 90)
    path.Z()
    path.circle(x + hub, cy, 1.6)
    return path


# ---- lettering from the bundled TrueType font --------------------------------

class Font:
    def __init__(self, path):
        with open(path, "rb") as file:
            self.data = file.read()
        count = struct.unpack(">H", self.data[4:6])[0]
        self.tables = {}
        for i in range(count):
            tag, _sum, offset, length = struct.unpack(">4sIII", self.data[12 + i * 16:28 + i * 16])
            self.tables[tag.decode()] = (offset, length)
        head = self.tables["head"][0]
        self.units = struct.unpack(">H", self.data[head + 18:head + 20])[0]
        self.long_loca = struct.unpack(">h", self.data[head + 50:head + 52])[0] == 1
        self.metrics = struct.unpack(">H", self.data[self.tables["hhea"][0] + 34:self.tables["hhea"][0] + 36])[0]
        self.cmap = self.read_cmap()

    def read_cmap(self):
        base = self.tables["cmap"][0]
        count = struct.unpack(">H", self.data[base + 2:base + 4])[0]
        for i in range(count):
            platform, encoding, offset = struct.unpack(">HHI", self.data[base + 4 + i * 8:base + 12 + i * 8])
            at = base + offset
            if struct.unpack(">H", self.data[at:at + 2])[0] != 4 or platform not in (0, 3):
                continue
            segments = struct.unpack(">H", self.data[at + 6:at + 8])[0] // 2
            read = lambda start, signed=False: struct.unpack(
                ">" + ("h" if signed else "H") * segments, self.data[start:start + segments * 2])
            ends = read(at + 14)
            starts = read(at + 16 + segments * 2)
            deltas = read(at + 16 + segments * 4, signed=True)
            ranges_at = at + 16 + segments * 6
            ranges = read(ranges_at)
            table = {}
            for s in range(segments):
                for code in range(starts[s], min(ends[s], 0xFFFE) + 1):
                    if ranges[s] == 0:
                        glyph = (code + deltas[s]) & 0xFFFF
                    else:
                        where = ranges_at + s * 2 + ranges[s] + (code - starts[s]) * 2
                        glyph = struct.unpack(">H", self.data[where:where + 2])[0]
                        if glyph:
                            glyph = (glyph + deltas[s]) & 0xFFFF
                    table[code] = glyph
            return table
        raise SystemExit("the font has no Unicode character map this script can read")

    def advance(self, glyph):
        at = self.tables["hmtx"][0] + min(glyph, self.metrics - 1) * 4
        return struct.unpack(">H", self.data[at:at + 2])[0]

    def contours(self, glyph):
        loca, glyf = self.tables["loca"][0], self.tables["glyf"][0]
        if self.long_loca:
            start, end = struct.unpack(">II", self.data[loca + glyph * 4:loca + glyph * 4 + 8])
        else:
            start, end = (2 * v for v in struct.unpack(">HH", self.data[loca + glyph * 2:loca + glyph * 2 + 4]))
        if start == end:
            return []
        at = glyf + start
        count = struct.unpack(">h", self.data[at:at + 2])[0]
        if count < 0:
            raise SystemExit("composite glyphs are not supported: use plain letters and digits")
        ends = struct.unpack(">" + "H" * count, self.data[at + 10:at + 10 + count * 2])
        at += 10 + count * 2
        at += 2 + struct.unpack(">H", self.data[at:at + 2])[0]
        total = ends[-1] + 1
        flags = []
        while len(flags) < total:
            flag = self.data[at]
            at += 1
            flags.append(flag)
            if flag & 8:
                flags.extend([flag] * self.data[at])
                at += 1

        def coordinates(short, same):
            nonlocal at
            values, value = [], 0
            for flag in flags:
                if flag & short:
                    delta = self.data[at]
                    at += 1
                    value += delta if flag & same else -delta
                elif not flag & same:
                    value += struct.unpack(">h", self.data[at:at + 2])[0]
                    at += 2
                values.append(value)
            return values

        xs = coordinates(2, 16)
        ys = coordinates(4, 32)
        result, first = [], 0
        for last in ends:
            result.append([(xs[i], ys[i], bool(flags[i] & 1)) for i in range(first, last + 1)])
            first = last + 1
        return result

    def text(self, content, x, baseline, cap_height, spacing=0.0):
        """Outline of a line of text starting at x; returns the path and its width."""
        scale = cap_height / (self.units * 0.711)  # Roboto capitals are 0.711 em tall
        path, pen = Path(), x
        for character in content:
            glyph = self.cmap.get(ord(character), 0)
            for contour in self.contours(glyph):
                place = lambda p: (pen + p[0] * scale, baseline - p[1] * scale)
                # Start on an on-curve point; two off-curve points imply one between them.
                points = contour
                if not points[0][2]:
                    if points[-1][2]:
                        points = [points[-1]] + points[:-1]
                    else:
                        middle = ((points[0][0] + points[-1][0]) / 2, (points[0][1] + points[-1][1]) / 2, True)
                        points = [middle] + points
                path.M(*place(points[0]))
                control = None
                for point in points[1:] + [points[0]]:
                    if point[2]:
                        if control is None:
                            path.L(*place(point))
                        else:
                            path.Q(place(control), place(point))
                            control = None
                    else:
                        if control is not None:
                            middle = ((control[0] + point[0]) / 2, (control[1] + point[1]) / 2)
                            path.Q(place(control), place(middle))
                        control = point
                path.Z()
            pen += self.advance(glyph) * scale + spacing
        return path, pen - spacing - x

    def centred(self, content, cx, baseline, cap_height, spacing=0.0):
        _path, width = self.text(content, 0, 0, cap_height, spacing)
        return self.text(content, cx - width / 2, baseline, cap_height, spacing)[0]


# ---- the photo: a mountain lake at sunset -----------------------------------

def photo(width, height):
    def noise(x, seed):
        def knot(i):
            v = math.sin(i * 127.1 + seed * 311.7) * 43758.5453
            return v - math.floor(v)
        i, f = math.floor(x), x - math.floor(x)
        f = f * f * (3 - 2 * f)
        return knot(i) * (1 - f) + knot(i + 1) * f

    def ridge(x, seed, base, tall):
        u = x / width
        value = (noise(u * 3 + seed, seed) * 0.6 + noise(u * 9 + seed, seed + 1) * 0.28
                 + noise(u * 27 + seed, seed + 2) * 0.12)
        return base - value * tall

    horizon = height * 0.66
    sun = (width * 0.64, height * 0.40, height * 0.085)
    ridges = [(1.0, horizon - 4, height * 0.36, (120, 122, 150)),
              (4.0, horizon + 1, height * 0.26, (82, 84, 112)),
              (7.0, horizon + 4, height * 0.15, (46, 50, 70))]
    lines = [[ridge(x, seed, base, tall) for x in range(width)] for seed, base, tall, _c in ridges]
    trees = {}
    for i in range(26):
        centre = (noise(i * 1.7, 20) * 0.5 + (0.0 if i % 2 else 0.5)) * width * 0.98
        tall = height * (0.10 + 0.13 * noise(i * 2.3, 21))
        for dx in range(-int(tall * 0.24), int(tall * 0.24) + 1):
            x = int(centre + dx)
            if 0 <= x < width:
                # Stacked boughs: the edge of the tree steps in and out.
                reach = 1 - abs(dx) / (tall * 0.24)
                top = tall * reach * (0.82 + 0.18 * math.sin(reach * 22))
                trees[x] = max(trees.get(x, 0.0), top)

    def sky(x, y):
        t = max(0.0, min(1.0, y / horizon))
        top, low = (38, 54, 104), (250, 176, 112)
        colour = [top[i] + (low[i] - top[i]) * t ** 1.5 for i in range(3)]
        distance = math.hypot(x - sun[0], y - sun[1])
        if distance < sun[2]:
            return (255, 244, 214)
        glow = math.exp(-((distance - sun[2]) / (height * 0.2)))
        colour = [colour[i] + ((255, 226, 170)[i] - colour[i]) * glow * 0.75 for i in range(3)]
        cloud = noise(x / 46 + y / 9, 31) * noise(x / 17, 32)
        band = math.exp(-((y - height * 0.22) / (height * 0.07)) ** 2)
        mix = max(0.0, cloud - 0.32) * 1.6 * band
        return [colour[i] + ((255, 214, 190)[i] - colour[i]) * mix for i in range(3)]

    def land(x, y):
        """Colour above the waterline, or None where only sky shows."""
        colour = None
        for line, (_s, _b, _t, shade) in zip(lines, ridges):
            if y >= line[x]:
                haze = max(0.0, 1 - (y - line[x]) / (height * 0.2)) * 0.3
                colour = [shade[i] + (235 - shade[i]) * haze * (0.5 if shade[0] < 60 else 1) for i in range(3)]
        ground = horizon + 4 - trees.get(x, 0.0)
        if y >= ground:
            colour = (22, 28, 38)
        return colour

    rows = bytearray()
    for y in range(height):
        for x in range(width):
            if y < horizon + 4:
                colour = land(x, y) or sky(x, y)
            else:
                depth = (y - horizon - 4) / (height - horizon - 4)
                ripple = math.sin(y * 1.9 + math.sin(x / 13.0) * 2.2) * (1.5 + 5 * depth)
                mirror_x = int(max(0, min(width - 1, x + ripple)))
                mirror_y = int(max(0, (horizon + 4) - (y - horizon - 4) * 1.5))
                colour = land(mirror_x, mirror_y) or sky(mirror_x, mirror_y)
                colour = [c * (0.80 - 0.28 * depth) + 14 for c in colour]
                if abs(x + ripple - sun[0]) < sun[2] * (0.5 + depth) and math.sin(y * 2.4) > 0.1:
                    colour = [min(255, c + 70) for c in colour]
            rows += bytes(int(max(0, min(255, c))) for c in colour) + b"\xff"
    return bytes(rows)


def png(width, height, rgba):
    def chunk(tag, body):
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body))
    raw = b"".join(b"\x00" + rgba[y * width * 4:(y + 1) * width * 4] for y in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# ---- the scenes --------------------------------------------------------------

class Sheet:
    """One page of artwork with the layers it uses, in processing order."""

    def __init__(self, title, page, size, layers, image=None):
        self.title, self.page, self.size, self.layers, self.image = title, page, size, layers, image
        self.objects, self.ids, self.groups = [], {}, []

    def put(self, key, layer, geometry, origin=None, size=None, filled=False, source=None):
        if isinstance(geometry, Path):
            origin, size, geometry = geometry.geometry()
        colour = LAYER_KINDS[layer][1]
        number = len(self.objects) + 1
        self.objects.append({
            "id": number, "name": key, "origin": origin, "size": size, "color": colour,
            "fill": colour if filled else None, "stroke_width_mm": 0.35, "visible": True,
            "geometry": geometry, "layer_id": self.layers.index(layer), "page_id": 0,
            "processing_assigned": True,
        })
        if source:
            # What the object was drawn from: the tool's panel reads it back.
            self.objects[-1]["content_source"] = source
        self.ids[key] = number
        return number

    def group(self, key, members):
        self.groups.append((key, [self.ids[member] for member in members]))


def petal(cx, cy, inner, outer, width, angle):
    """A pointed leaf lying along a ray from the centre."""
    base, tip = polar(cx, cy, inner, angle), polar(cx, cy, outer, angle)
    middle = polar(cx, cy, inner + (outer - inner) * 0.45, angle)
    a = math.radians(angle + 90)
    side = (math.cos(a) * width, math.sin(a) * width)
    return (Path().M(*base).Q((middle[0] + side[0], middle[1] + side[1]), tip)
            .Q((middle[0] - side[0], middle[1] - side[1]), base).Z())


def bottega(font):
    sheet = Sheet("bottega", "plywood", (300.0, 200.0), ["engrave", "score", "photo", "cut"], image=(480, 360))

    # Wall clock, top left.
    cx, cy, radius = 66.0, 66.0, 55.0
    sheet.put("clock_face", "cut", "Ellipse", [cx - radius, cy - radius], [radius * 2, radius * 2])
    sheet.put("clock_hole", "cut", "Ellipse", [cx - 3, cy - 3], [6.0, 6.0])
    ticks = Path()
    for minute in range(60):
        inner = 44.5 if minute % 15 == 0 else 46.5 if minute % 5 == 0 else 49.5
        ticks.M(*polar(cx, cy, inner, minute * 6)).L(*polar(cx, cy, 51.5, minute * 6))
    sheet.put("ticks", "score", ticks)
    numerals = Path()
    for label, angle in (("12", -90), ("3", 0), ("6", 90), ("9", 180)):
        x, y = polar(cx, cy, 35.5, angle)
        numerals.add(font.centred(label, x, y + 5.0, 10.0, 0.3))
    sheet.put("numerals", "engrave", numerals, filled=True)
    sheet.put("brand", "engrave", font.centred("SPARKLINE", cx, cy + 20.5, 3.4, 0.9), filled=True)
    sheet.group("clock", ["clock_face", "clock_hole", "ticks", "numerals", "brand"])

    # Door sign, top right.
    sheet.put("sign", "cut", Path().rounded(134, 10, 158, 46, 7).circle(144.5, 33, 2.2).circle(281.5, 33, 2.2))
    sheet.put("sign_border", "score", Path().rounded(137.5, 13.5, 151, 39, 4.5))
    sheet.put("sign_text", "engrave", font.centred("ATELIER", 213, 38.0, 15.0, 3.2), filled=True)
    flourish = Path().M(170, 46.5)
    for i in range(4):
        x = 170 + i * 21.5
        flourish.C((x + 5.4, 43.2), (x + 5.4, 43.2), (x + 10.75, 46.5))
        flourish.C((x + 16.1, 49.8), (x + 16.1, 49.8), (x + 21.5, 46.5))
    sheet.put("flourish", "score", flourish)
    sheet.put("motif", "engrave", leaf(161.5, 43.5, 3.6, 6.0), filled=True)

    # Hexagonal coaster with an engraved flower.
    hx, hy, hr = 164.0, 92.0, 30.0
    sheet.put("hex", "cut", Path().polygon([polar(hx, hy, hr, 60 * i) for i in range(6)]))
    sheet.put("hex_border", "score", Path().polygon([polar(hx, hy, hr - 3.5, 60 * i) for i in range(6)]))
    # One outline, not six petals meeting in the centre.
    flower = Path().M(*polar(hx, hy, 3.2, 0))
    for i in range(6):
        middle = 60 * i + 30
        flower.Q(polar(hx, hy, 11.5, middle - 26), polar(hx, hy, 19.0, middle))
        flower.Q(polar(hx, hy, 11.5, middle + 26), polar(hx, hy, 3.2, middle + 30))
    sheet.put("flower", "engrave", flower.Z(), filled=True)

    # Round coaster with a compass rose.
    rx, ry = 226.0, 92.0
    sheet.put("round", "cut", "Ellipse", [rx - 27, ry - 27], [54.0, 54.0])
    sheet.put("round_border", "score", Path().circle(rx, ry, 23.5).circle(rx, ry, 21.8))
    rose = Path().polygon([polar(rx, ry, (19.5, 4.6, 11.5, 4.6)[i % 4], 22.5 * i - 90) for i in range(16)])
    sheet.put("rose", "engrave", rose, filled=True)

    wheel = gear(274.0, 92.0, 19.0, 15.2, 14).circle(274.0, 92.0, 3.0)
    for i in range(6):
        wheel.circle(*polar(274.0, 92.0, 8.8, i * 60), 2.3)
    sheet.put("gear", "cut", wheel)

    # Framed photo.
    sheet.put("frame", "cut", "Rectangle", [134.0, 128.0], [78.0, 62.0])
    sheet.put("picture", "photo", {"Image": {"width": 480, "height": 360, "rgba": []}}, [139.0, 133.0], [68.0, 51.0])

    # Key tags with engraved symbols.
    for index, symbol in enumerate(("tag_star", "tag_heart", "tag_drop")):
        x = 220.0 + index * 26.0
        sheet.put(f"tag{index + 1}", "cut", Path().rounded(x, 128, 22, 46, 6).circle(x + 11, 136, 2.6))
        mark = (star(x + 11, 157, 7.0, 3.0), heart(x + 11, 157, 11.0, 11.0), drop(x + 11, 157, 9.0, 13.0))[index]
        sheet.put(symbol, "engrave", mark, filled=True)
    sheet.put("tag4", "cut", Path().rounded(222, 178, 70, 14, 7).circle(229.5, 185, 2.4))

    # Clock hands and ornaments, bottom left.
    sheet.put("hour_hand", "cut", hand(10, 128, 40, 4.4))
    sheet.put("minute_hand", "cut", hand(58, 128.6, 58, 3.8))
    sheet.put("badge_circle", "cut", "Ellipse", [12.0, 146.0], [38.0, 38.0])
    sheet.put("badge_star", "cut", star(31, 165, 24.0, 11.5, points=8, turn=-90))
    sheet.put("heart", "cut", heart(78, 167, 34, 31))
    sheet.put("leaf", "cut", leaf(102, 146, 26, 44))
    sheet.put("leaf_rib", "score", Path().M(115, 150).C((116.5, 163), (116.5, 175), (115, 186)))
    return sheet


def rosone(font):
    """A pierced rosette: three marks repeated around a centre."""
    sheet = Sheet("rosone", "panel", (200.0, 200.0), ["engrave", "score", "cut"])
    cx = cy = 100.0
    sheet.put("disc", "cut", "Ellipse", [cx - 92, cy - 92], [184.0, 184.0])
    for index in range(16):
        angle = index * 22.5
        sheet.put(f"petal{index + 1}", "cut", petal(cx, cy, 45, 78, 7.4, angle))
        sheet.put(f"bud{index + 1}", "engrave", petal(cx, cy, 56, 76, 3.0, angle + 11.25), filled=True)
        sheet.put(f"drop{index + 1}", "engrave", petal(cx, cy, 40, 20, 4.6, angle + 11.25), filled=True)
    pearls = Path()
    for index in range(32):
        pearls.circle(*polar(cx, cy, 84.5, index * 11.25), 2.1)
    sheet.put("pearl", "cut", pearls)
    inner = Path()
    for index in range(8):
        inner.add(petal(cx, cy, 6.5, 18, 5.2, index * 45))
    sheet.put("core", "cut", inner.circle(cx, cy, 3.2))
    sheet.put("ring", "score", Path().circle(cx, cy, 42.5).circle(cx, cy, 80.2).circle(cx, cy, 88.6))
    sheet.put("guide", "score", Path().circle(cx, cy, 30.0))
    sheet.put("seed", "engrave", petal(cx, cy - 30.0, -2.6, 2.6, 1.5, 0), filled=True)
    return sheet


def alfabeto(font):
    """A set of wooden letters, laid out loosely: the nesting packs them."""
    sheet = Sheet("alfabeto", "plywood", (300.0, 200.0), ["cut"])
    cap, per_row, cell = 31.0, 9, 32.0
    for index, character in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
        column, row = index % per_row, index // per_row
        outline, width = font.text(character, 0, 0, cap)
        x = 8 + column * cell + (cell - width) / 2 + (cell / 2 if row == 2 else 0)
        sheet.put(f"letter{index + 1}", "cut", font.text(character, x, 48 + row * 62, cap)[0])
    return sheet


def meccanismo(font):
    """Three meshing wheels, their plate, a comb bracket and a cam."""
    sheet = Sheet("meccanismo", "plywood", (300.0, 200.0), ["score", "cut"])
    module = 2.5
    wheels = [(24, (58.0, 62.0), 0.0), (16, (108.0, 62.0), 11.25)]
    third = polar(108.0, 62.0, module * (16 + 12) / 2, 62)
    wheels.append((12, third, 13.0))
    pitch, axes = Path(), Path()
    for index, (teeth, (x, y), turn) in enumerate(wheels):
        radius = module * teeth / 2
        wheel = gear(x, y, radius + module * 0.9, radius - module * 1.1, teeth, turn).circle(x, y, 3.0)
        spokes = 6 if teeth > 20 else 5 if teeth > 14 else 0
        for spoke in range(spokes):
            wheel.add(petal(x, y, radius * 0.28, radius * 0.72, radius * 0.16, spoke * 360 / spokes + turn))
        sheet.put(f"wheel{index + 1}", "cut", wheel)
        pitch.circle(x, y, radius)
        axes.M(x - radius - 5, y).L(x + radius + 5, y).M(x, y - radius - 5).L(x, y + radius + 5)
    sheet.put("pitch", "score", pitch)
    sheet.put("axes", "score", axes)

    # The plate carries the three axles at the same centre distances.
    dx, dy = 122.0, 4.0
    plate = Path().rounded(162, 22, 128, 92, 9)
    for corner in ((171, 31), (281, 31), (171, 105), (281, 105)):
        plate.circle(*corner, 2.1)
    for _teeth, (x, y), _turn in wheels:
        plate.circle(x + dx - 6, y + dy, 3.0)
    plate.rounded(250, 50, 22, 7, 3.5).rounded(250, 78, 22, 7, 3.5)
    sheet.put("plate", "cut", plate)

    # Comb bracket: square inside corners, where a dog-bone relief belongs.
    x0, y0, points = 16.0, 138.0, []
    points.append((x0, y0))
    for tooth in range(5):
        left = x0 + 10 + tooth * 22
        points += [(left, y0), (left, y0 + 14), (left + 10, y0 + 14), (left + 10, y0)]
    points += [(x0 + 118, y0), (x0 + 118, y0 + 44), (x0, y0 + 44)]
    sheet.put("bracket", "cut", Path().polygon(points))

    sheet.put("cam_disc", "cut", "Ellipse", [156.0, 136.0], [48.0, 48.0])
    sheet.put("cam_lobe", "cut", Path().rounded(178, 147, 52, 26, 13))
    sheet.put("spacer1", "cut", Path().circle(258, 148, 12).circle(258, 148, 3.0))
    sheet.put("spacer2", "cut", Path().circle(278, 176, 9).circle(278, 176, 3.0))
    sheet.put("spacer3", "cut", Path().circle(250, 178, 7).circle(250, 178, 3.0))
    return sheet


def skyline(font):
    """A city in three planes, drawn over each other as they will be stacked."""
    sheet = Sheet("skyline", "plywood", (300.0, 200.0), ["engrave", "far", "mid", "near"])

    def chance(index, seed):
        value = math.sin(index * 12.9898 + seed * 78.233) * 43758.5453
        return value - math.floor(value)

    left, right, ground = 14.0, 286.0, 176.0
    sheet.put("border", "near", Path().rounded(8, 8, 284, 184, 6))
    sheet.put("sun", "far", "Ellipse", [196.0, 26.0], [44.0, 44.0])

    def plane(key, layer, seed, low, high, narrow, wide, roofs):
        path, x, index = Path().M(left, ground), left, 0
        windows = Path()
        while x < right - 1:
            width = min(narrow + chance(index, seed) * (wide - narrow), right - x)
            if right - x - width < narrow * 0.6:
                width = right - x
            top = ground - (low + chance(index, seed + 1) * (high - low))
            style = int(chance(index, seed + 2) * roofs)
            path.L(x, top)
            if style == 1:      # pitched roof
                path.L(x + width / 2, top - width * 0.42).L(x + width, top)
            elif style == 2:    # stepped crown with a mast
                path.L(x + width * 0.3, top).L(x + width * 0.3, top - 7).L(x + width * 0.47, top - 7)
                path.L(x + width * 0.47, top - 19).L(x + width * 0.53, top - 19).L(x + width * 0.53, top - 7)
                path.L(x + width * 0.7, top - 7).L(x + width * 0.7, top).L(x + width, top)
            elif style == 3:    # dome
                path.arc(x + width / 2, top, width / 2, 180, 360)
            else:
                path.L(x + width, top)
            if key == "houses":
                columns = max(1, int((width - 4) / 5.5))
                rows = max(1, int((ground - top - 6) / 8))
                margin = (width - columns * 5.5 + 2.5) / 2
                for row in range(rows):
                    for column in range(columns):
                        if chance(index * 31 + row * 7 + column, seed + 3) < 0.72:
                            wx, wy = x + margin + column * 5.5, top + 5 + row * 8
                            windows.polygon([(wx, wy), (wx + 3, wy), (wx + 3, wy + 4.5), (wx, wy + 4.5)])
            x += width
            index += 1
        path.L(right, ground).Z()
        sheet.put(key, layer, path)
        if windows.ops:
            sheet.put("windows", "engrave", windows, filled=True)

    plane("towers", "far", 3, 78, 138, 13, 22, 4)
    plane("blocks", "mid", 11, 48, 96, 16, 30, 4)
    plane("houses", "near", 23, 22, 52, 20, 34, 2)
    return sheet


def puzzle(font):
    """A photo to engrave, then cut into interlocking pieces."""
    sheet = Sheet("puzzle", "plywood", (300.0, 200.0), ["photo", "cut"], image=(720, 480))
    x0, y0, cell, columns, rows = 30.0, 20.0, 40.0, 6, 4
    sheet.put("picture", "photo", {"Image": {"width": 720, "height": 480, "rgba": []}},
              [x0, y0], [cell * columns, cell * rows])

    def knob(path, start, along, across, sign):
        """One piece edge from start, `along` being the edge vector."""
        at = lambda u, v: (start[0] + along[0] * u + across[0] * v * sign, start[1] + along[1] * u + across[1] * v * sign)
        path.L(*at(0.36, 0))
        path.C(at(0.44, 0), at(0.42, -0.10), at(0.38, -0.14))
        path.C(at(0.30, -0.22), at(0.36, -0.32), at(0.50, -0.32))
        path.C(at(0.64, -0.32), at(0.70, -0.22), at(0.62, -0.14))
        path.C(at(0.58, -0.10), at(0.56, 0), at(0.64, 0))
        path.L(*at(1, 0))

    pieces = Path()
    side = lambda i, j: 1 if math.sin(i * 7.3 + j * 3.1) > 0 else -1
    for row in range(1, rows):
        pieces.M(x0, y0 + row * cell)
        for column in range(columns):
            knob(pieces, (x0 + column * cell, y0 + row * cell), (cell, 0), (0, cell), side(column, row))
    for column in range(1, columns):
        pieces.M(x0 + column * cell, y0)
        for row in range(rows):
            knob(pieces, (x0 + column * cell, y0 + row * cell), (0, cell), (cell, 0), side(row + 5, column + 2))
    sheet.put("pieces", "cut", pieces)
    sheet.put("outline", "cut", Path().rounded(x0, y0, cell * columns, cell * rows, 3))
    return sheet


def forme(font):
    """The basic shapes; the rectangle is a native one, with a panel of its own."""
    sheet = Sheet("forme", "plywood", (300.0, 200.0), ["score", "cut"])
    sheet.put("card", "cut", "Rectangle", [22.0, 24.0], [120.0, 76.0])
    ring = lambda cx, cy, r, sides, turn=-90.0: Path().polygon(
        [polar(cx, cy, r, turn + index * 360.0 / sides) for index in range(sides)])
    sheet.put("hexagon", "cut", ring(196, 62, 36, 6, 0.0))
    sheet.put("octagon", "cut", ring(262, 150, 28, 8, 22.5))
    sheet.put("triangle", "cut", ring(258, 58, 30, 3))
    sheet.put("pointed", "cut", star(196, 150, 34, 14, 5))
    sheet.put("circle", "cut", "Ellipse", [24.0, 122.0], [58.0, 58.0])
    sheet.put("ellipse", "cut", "Ellipse", [92.0, 130.0], [62.0, 42.0])
    return sheet


def insegna(font):
    """Blank tags: the text and code panels place their own drawing on the first."""
    sheet = Sheet("insegna", "plywood", (300.0, 200.0), ["engrave", "cut"])
    for index in range(3):
        y = 8.0 + index * 64.0
        sheet.put(f"blank{index + 1}", "cut", Path().rounded(10, y, 200, 56, 8))
        sheet.put(f"eyelet{index + 1}", "cut", "Ellipse", [194.0, y + 23.0], [10.0, 10.0])
    sheet.put("ornament1", "engrave", star(254, 36, 22, 9, 5), filled=True)
    sheet.put("ornament2", "engrave", heart(254, 100, 40, 36), filled=True)
    sheet.put("ornament3", "engrave", star(254, 164, 22, 13, 8), filled=True)
    return sheet


def targhette(font):
    """Twelve tags edge to edge: every inner edge is shared by two of them."""
    sheet = Sheet("targhette", "plywood", (300.0, 200.0), ["engrave", "cut"])
    # Holes before their tags and the path order switched on: the panel shows
    # what sharing the edges and ordering the paths save.
    sheet.optimization = {"enabled": True, "remove_shared_cuts": True, "inner_first": True,
                          "reduce_travel": True, "best_start": True, "best_direction": True}
    width, height, columns, rows = 60.0, 40.0, 4, 3
    x0, y0 = (300.0 - width * columns) / 2, (200.0 - height * rows) / 2
    for row in range(rows):
        for column in range(columns):
            number = row * columns + column + 1
            x, y = x0 + column * width, y0 + row * height
            sheet.put(f"plate_tag{number}", "cut",
                      Path().M(x, y).L(x + width, y).L(x + width, y + height).L(x, y + height).Z())
            sheet.put(f"plate_hole{number}", "cut", "Ellipse", [x + 6.0, y + height / 2 - 3.0], [6.0, 6.0])
            sheet.put(f"plate_star{number}", "engrave", star(x + 36, y + height / 2, 11, 4.6, 5), filled=True)
    return sheet


# ---- one small sheet per drawing tool ----------------------------------------

def spline(points):
    """The curve the B-spline tool draws through its points: a cubic through
    every point, with chord lengths as parameter (src/drawing.rs)."""
    n = len(points)
    h = [math.dist(points[i], points[i + 1]) for i in range(n - 1)]
    slope = [((points[i + 1][0] - points[i][0]) / h[i], (points[i + 1][1] - points[i][1]) / h[i])
             for i in range(n - 1)]
    a, b, c, rhs = [0.0] * n, [2.0] * n, [0.0] * n, [None] * n
    c[0], rhs[0] = 1.0, (3 * slope[0][0], 3 * slope[0][1])
    a[-1], rhs[-1] = 1.0, (3 * slope[-1][0], 3 * slope[-1][1])
    for i in range(1, n - 1):
        a[i], b[i], c[i] = h[i], 2 * (h[i - 1] + h[i]), h[i - 1]
        rhs[i] = tuple(3 * (h[i] * slope[i - 1][k] + h[i - 1] * slope[i][k]) for k in (0, 1))
    for i in range(1, n):
        m = a[i] / b[i - 1]
        b[i] -= m * c[i - 1]
        rhs[i] = tuple(rhs[i][k] - m * rhs[i - 1][k] for k in (0, 1))
    d = [None] * n
    d[-1] = tuple(rhs[-1][k] / b[-1] for k in (0, 1))
    for i in range(n - 2, -1, -1):
        d[i] = tuple((rhs[i][k] - c[i] * d[i + 1][k]) / b[i] for k in (0, 1))
    path = Path().M(*points[0])
    for i in range(n - 1):
        p, q, t = points[i], points[i + 1], h[i] / 3
        path.C((p[0] + d[i][0] * t, p[1] + d[i][1] * t), (q[0] - d[i + 1][0] * t, q[1] - d[i + 1][1] * t), q)
    return path


def oval(cx, cy, major, minor, turn):
    """An ellipse whose major axis is turned by `turn` degrees, and a function
    giving the point at a distance along its two axes."""
    a = math.radians(turn)
    at = lambda u, v: (cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a))
    k = 0.5522847498
    path = Path().M(*at(major, 0))
    for (u1, v1), (u2, v2), (u3, v3) in (
            ((major, k * minor), (k * major, minor), (0, minor)),
            ((-k * major, minor), (-major, k * minor), (-major, 0)),
            ((-major, -k * minor), (-k * major, -minor), (0, -minor)),
            ((k * major, -minor), (major, -k * minor), (major, 0))):
        path.C(at(u1, v1), at(u2, v2), at(u3, v3))
    return path.Z(), at


TOOLS = ("rectangle", "triangle", "polygon", "hexagon", "octagon", "star", "dual-star",
         "circle", "circle-diameter", "circle-three", "ellipse", "ellipse-axis", "ellipse-center",
         "line", "polyline", "arc-three", "arc-center", "bezier", "bspline")


def strumento(font, tool):
    """What one drawing tool makes, on a small sheet of its own. The numbered
    points are part of the drawing: they mark where the tool takes its clicks,
    in order (for a tool that is dragged, 1 is the press and 2 the release)."""
    sheet = Sheet("strumenti", "offcut", (120.0, 80.0), ["engrave", "score", "cut"])
    cx, cy = 60.0, 40.0
    marks, guides = [], []  # (x, y, side of the number in degrees); paths

    def shape(key, geometry, origin=None, size=None, source=None):
        sheet.put(key, "cut", geometry, origin, size, source=source)
        sheet.ids["shape"] = sheet.ids[key]

    line = lambda *points: Path().M(*points[0]).L(*points[1])
    regular = {"triangle": (3, "triangle", 30.0, -90.0, 6.0), "polygon": (5, "pentagon", 29.0, -90.0, 2.5),
               "hexagon": (6, "hexagon", 29.0, -60.0, 0.0), "octagon": (8, "octagon", 29.0, -67.5, 0.0)}
    if tool == "rectangle":
        shape("card", "Rectangle", [24.0, 16.0], [72.0, 48.0])
        marks = [(24, 16, 225), (96, 64, 45)]
    elif tool in regular:
        sides, key, radius, turn, drop = regular[tool]
        centre, corner = (cx, cy + drop), polar(cx, cy + drop, radius, turn)
        corners = [polar(centre[0], centre[1], radius, turn + index * 360.0 / sides) for index in range(sides)]
        shape(key, Path().polygon(corners), source={"Drawing": {
            "kind": {"RegularPolygon": {"sides": sides}}, "points": [list(centre), list(corner)], "closed": True}})
        guides = [line(centre, corner)]
        marks = [(centre[0], centre[1], 160), (corner[0], corner[1], turn)]
    elif tool == "star":
        shape("pointed", star(cx, cy + 3, 31, 15.5, 5))
        guides = [line((cx, cy + 3), (cx, cy - 28))]
        marks = [(cx, cy + 3, 160), (cx, cy - 28, 0)]
    elif tool == "dual-star":
        centre = (cx, cy + 2)
        shape("dual", Path().polygon([
            polar(centre[0], centre[1], 32 * (1.0, 0.35, 0.7, 0.35)[index % 4], -90 + index * 18.0)
            for index in range(20)]))
        guides = [line(centre, (cx, cy - 30))]
        marks = [(centre[0], centre[1], 160), (cx, cy - 30, 0)]
    elif tool in ("circle", "circle-diameter", "circle-three"):
        shape("circle", "Ellipse", [cx - 27.0, cy - 27.0], [54.0, 54.0])
        on = lambda degrees: polar(cx, cy, 27, degrees)
        if tool == "circle":
            guides = [line((cx, cy), on(-35))]
            marks = [(cx, cy, 160), on(-35) + (-35,)]
        elif tool == "circle-diameter":
            guides = [line(on(160), on(-20))]
            marks = [on(160) + (160,), on(-20) + (-20,)]
        else:
            marks = [on(-140) + (-140,), on(-25) + (-25,), on(95) + (95,)]
    elif tool == "ellipse":
        shape("ellipse", "Ellipse", [22.0, 18.0], [76.0, 44.0])
        guides = [Path().polygon([(22, 18), (98, 18), (98, 62), (22, 62)])]
        marks = [(22, 18, 225), (98, 62, 45)]
    elif tool == "ellipse-axis":
        path, at = oval(cx, cy, 38, 19, -18)
        shape("ellipse", path)
        guides = [line(at(-38, 0), at(38, 0))]
        marks = [at(-38, 0) + (162,), at(38, 0) + (-18,)]
    elif tool == "ellipse-center":
        path, at = oval(cx, cy, 36, 21, 14)
        shape("ellipse", path)
        guides = [line(at(0, 0), at(36, 0)), line(at(0, 0), at(0, -21))]
        marks = [at(0, 0) + (150,), at(36, 0) + (14,), at(0, -21) + (-76,)]
    elif tool == "line":
        shape("segment", line((24, 58), (96, 22)))
        marks = [(24, 58, 180), (96, 22, 0)]
    elif tool == "polyline":
        points = [(16, 58), (38, 24), (60, 54), (82, 22), (104, 50)]
        path = Path().M(*points[0])
        for point in points[1:]:
            path.L(*point)
        # Kept as a drawing, so a double click reopens its points.
        shape("polyline", path, source={"Drawing": {
            "kind": "Polyline", "points": [list(point) for point in points], "closed": False}})
        marks = [point + (side,) for point, side in zip(points, (180, -90, 90, -90, 0))]
    elif tool == "arc-three":
        on = lambda degrees: polar(cx, 72, 48, degrees)
        shape("arc", Path().arc(cx, 72, 48, -150, -30, move=True))
        marks = [on(-150) + (180,), on(-90) + (-90,), on(-30) + (0,)]
    elif tool == "arc-center":
        centre = (cx, 62.0)
        on = lambda degrees: polar(centre[0], centre[1], 42, degrees)
        shape("arc", Path().arc(centre[0], centre[1], 42, -160, -35, move=True))
        guides = [line(centre, on(-160)), line(centre, on(-35))]
        marks = [centre + (90,), on(-160) + (180,), on(-35) + (0,)]
    elif tool == "bezier":
        nodes = [(16, 54), (44, 24), (78, 56), (104, 28)]
        pull = [(0, 0), (15, 0), (15, 0), (0, 0)]  # the drag that pulls a node's handles out
        path = Path().M(*nodes[0])
        for index in range(3):
            p, q, a, b = nodes[index], nodes[index + 1], pull[index], pull[index + 1]
            path.C((p[0] + a[0], p[1] + a[1]), (q[0] - b[0], q[1] - b[1]), q)
        shape("bezier", path)
        for node, (dx, dy) in zip(nodes, pull):
            if dx or dy:
                ends = (node[0] - dx, node[1] - dy), (node[0] + dx, node[1] + dy)
                guides += [line(*ends)] + [Path().circle(x, y, 0.9) for x, y in ends]
        marks = [node + (side,) for node, side in zip(nodes, (180, -90, 90, 0))]
    elif tool == "bspline":
        points = [(16, 52), (36, 24), (60, 52), (84, 24), (104, 52)]
        shape("bspline", spline(points))
        marks = [point + (side,) for point, side in zip(points, (180, -90, 90, -90, 0))]
    else:
        raise SystemExit(f"unknown drawing tool {tool!r}")
    for index, guide in enumerate(guides):
        sheet.put(f"construction{index + 1}", "score", guide)
    for index, (x, y, side) in enumerate(marks):
        sheet.put(f"mark{index + 1}", "engrave", Path().circle(x, y, 1.5), filled=True)
        nx, ny = polar(x, y, 6.4, side)
        sheet.put(f"number{index + 1}", "engrave", font.centred(str(index + 1), nx, ny + 2.4, 4.8), filled=True)
    return sheet


def nodi(font):
    """A sheet for the node tool: a closed outline with corners and one smooth
    node, and two open paths whose ends can be joined, closed or extended."""
    sheet = Sheet("nodi", "offcut", (120.0, 80.0), ["engrave", "score", "cut"])
    sheet.put("shield", "cut", Path().M(18, 16).L(64, 16).L(64, 36).C((64, 52), (54, 66), (41, 66))
              .C((28, 66), (18, 52), (18, 36)).Z())
    sheet.put("bracket", "cut", Path().M(78, 18).L(102, 18).L(102, 38))
    sheet.put("bow", "cut", Path().M(78, 62).C((84, 46), (96, 46), (102, 62)))
    sheet.ids["shape"] = sheet.ids["shield"]
    return sheet


def riduci(font):
    """A sheet for the two node reductions: one closed outline traced with far
    more nodes than its shape needs, as an imported curve often is."""
    sheet = Sheet("riduci", "offcut", (120.0, 80.0), ["engrave", "score", "cut"])
    outline = Path()
    count = 180
    for step in range(count):
        angle = 2.0 * math.pi * step / count
        radius = 24.0 + 5.0 * math.sin(3.0 * angle) + 1.5 * math.cos(7.0 * angle)
        x, y = 60.0 + 1.5 * radius * math.cos(angle), 40.0 + radius * math.sin(angle)
        outline = outline.L(x, y) if step else outline.M(x, y)
    sheet.put("curve", "cut", outline.Z())
    sheet.ids["shape"] = sheet.ids["curve"]
    return sheet


def incroci(font):
    """A sheet for the crossing commands: a five-pointed star drawn as one
    pentagram, whose sides cross each other, and a straight line through it,
    both in the same object."""
    sheet = Sheet("incroci", "offcut", (120.0, 80.0), ["engrave", "score", "cut"])
    tips = [(60.0 + 32.0 * math.sin(2.0 * math.pi * k / 5.0), 42.0 + 32.0 * math.cos(2.0 * math.pi * k / 5.0))
            for k in range(5)]
    star = Path().M(*tips[0])
    for k in (2, 4, 1, 3):
        star = star.L(*tips[k])
    sheet.put("star", "cut", star.Z().M(20, 38).L(100, 38))
    sheet.ids["shape"] = sheet.ids["star"]
    return sheet


def ottagono(font):
    """A sheet for the span commands: one octagon, whose sides can be copied
    or detached a few at a time."""
    sheet = Sheet("ottagono", "offcut", (120.0, 80.0), ["engrave", "score", "cut"])
    corners = [(60.0 + 30.0 * math.cos(math.pi * (2 * k + 1) / 8.0), 40.0 + 30.0 * math.sin(math.pi * (2 * k + 1) / 8.0))
               for k in range(8)]
    outline = Path().M(*corners[0])
    for corner in corners[1:]:
        outline = outline.L(*corner)
    sheet.put("octagon", "cut", outline.Z())
    sheet.ids["shape"] = sheet.ids["octagon"]
    return sheet


def vuoto(font):
    """An empty sheet with an engraving and a cutting layer: the assistant
    draws on it from a request in words."""
    return Sheet("vuoto", "offcut", (120.0, 80.0), ["engrave", "cut"])


def tratti(font):
    """A sheet for the commands that combine and trim: a disc and a slot that
    overlap, a rod that stops short of a boundary line, and two open strokes
    whose ends nearly meet."""
    sheet = Sheet("tratti", "offcut", (120.0, 80.0), ["engrave", "score", "cut"])
    sheet.put("disc", "cut", "Ellipse", [12.0, 10.0], [40.0, 40.0])
    sheet.put("slot", "cut", Path().rounded(38, 20, 46, 20, 10))
    sheet.put("limit", "cut", Path().M(100, 10).L(100, 70))
    sheet.put("rod", "cut", Path().M(66, 54).L(86, 54))
    sheet.put("stroke1", "cut", Path().M(10, 72).L(26, 62).L(38, 62))
    sheet.put("stroke2", "cut", Path().M(44, 62).L(58, 72))
    return sheet


def copie(font):
    """A sheet for linked copies and arrays: one small star with room around
    it, and an open curve to lay copies along."""
    sheet = Sheet("copie", "offcut", (120.0, 80.0), ["engrave", "score", "cut"])
    sheet.put("seed", "cut", star(16, 16, 8, 3.5, 5))
    sheet.put("curve", "score", Path().M(14, 66).C((38, 50), (74, 84), (98, 60)))
    return sheet


class Workspace:
    """A project of several Jobs, each with its own layers and its own Pages.
    `jobs` lists (job name, [(page name, sheet), ...])."""

    def __init__(self, title, jobs):
        self.title, self.jobs = title, jobs


def ordine(font):
    """One order, three materials: the sheets of the other scenes gathered as
    the Pages of three Jobs, laid out as the application does (a row per Job)."""
    return Workspace("ordine", [
        ("job_plywood", [("page_clock", bottega(font)), ("page_tags", targhette(font)),
                         ("page_rosette", rosone(font))]),
        # A Job keeps one layer per palette colour: the skyline's planes and a
        # plain cut cannot share one, so the acrylic Job has a single Page.
        ("job_acrylic", [("page_skyline", skyline(font))]),
        ("job_birch", [("page_letters", alfabeto(font)), ("page_gears", meccanismo(font))]),
    ])


SCENES = {"bottega": bottega, "rosone": rosone, "alfabeto": alfabeto, "meccanismo": meccanismo,
          "skyline": skyline, "puzzle": puzzle, "forme": forme, "insegna": insegna, "targhette": targhette,
          "ordine": ordine, "nodi": nodi, "tratti": tratti, "copie": copie, "riduci": riduci, "incroci": incroci, "ottagono": ottagono, "vuoto": vuoto}
# One scene per drawing tool: "tool-rectangle", "tool-star", …
SCENES.update({f"tool-{tool}": (lambda font, tool=tool: strumento(font, tool)) for tool in TOOLS})
# Distance between the Pages of the workspace, as in src/workspace_canvas.rs.
PAGE_GAP = 20.0


# ---- the project file --------------------------------------------------------

def layer(index, key, name, column, job=0):
    palette, colour, mode, speed, power = LAYER_KINDS[key]
    recipe = {
        "mode": mode, "speed_mm_min": speed, "power_percent": power, "passes": 1,
        "sample_interval_mm": 0.1,
        "fill": {"spacing_mm": 0.1, "angle_degrees": 0.0, "bidirectional": True, "cross_hatch": False,
                 "overscan_mm": 0.0, "rule": "even_odd"},
        "cut": {"kerf_offset_mm": 0.0, "perforation": {"enabled": False, "cut_mm": 0.1, "skip_mm": 0.1},
                "overcut_mm": 0.0, "lead_in_mm": 0.0, "lead_out_mm": 0.0,
                "bridges": {"mode": "Disabled", "width_mm": 1.0, "power_percent": 0.0}},
    }
    if mode == "Image":
        # A photograph is engraved as dots: the image panel opens on this choice.
        recipe["image_tone"] = {"invert": False, "brightness": 0.0, "contrast": 0.15, "gamma": 1.0,
                                "threshold": 0.5, "dither": "FloydSteinberg"}
    return {"id": index, "job_id": job, "name": name, "color": colour, "palette_key": palette, "enabled": True,
            "program": {"stages": [{"id": index + 1, "name": STAGES[mode][column], "enabled": True,
                                    "recipe": recipe}],
                        "global_passes": 1}}


SNAPPING = {
    "enabled": True, "endpoint": True, "midpoint": True, "center": True, "intersections": True,
    "perpendicular": True, "tangent": False, "nearest": False, "grid": False, "grid_step_mm": 1.0,
    "bbox_corners": False, "bbox_edges": False, "bbox_midpoints": False, "bbox_center": False,
    "page_edges": False, "page_center": False, "alignment": False, "equal_spacing": False,
    "rotation_angles": False, "rotation_alignment": False, "rotation_step_degrees": 15,
}
_fonts, _photos = {}, {}


def write(out, language="it", scene="bottega", ids_out=None):
    """Writes one scene as a project; returns the object ids of its first Page
    by key, with its layers under "layers"."""
    column = ("it", "en").index(language)
    name = lambda key: NAMES[key.rstrip("0123456789")][column]
    if FONT not in _fonts:
        _fonts[FONT] = Font(FONT)
    built = SCENES[scene](_fonts[FONT])
    # A single sheet is a project with one Job and one Page.
    plan = built.jobs if isinstance(built, Workspace) else [("job", [(built.page, built)])]
    jobs, pages, layers, objects, groups, pictures, ids = [], [], [], [], [], [], {}
    row_y = 0.0
    for job_id, (job_key, sheets) in enumerate(plan):
        # The layers of a Job: those its sheets use, in processing order.
        keys = []
        for _, sheet in sheets:
            keys += [key for key in sheet.layers if key not in keys]
        first_layer = len(layers)
        layers += [layer(first_layer + index, key, name(key), column, job_id) for index, key in enumerate(keys)]
        job = {"id": job_id, "name": name(job_key), "active_layer": len(layers) - 1}
        if job_key.replace("job_", "note_") in NAMES:
            job["notes"] = name(job_key.replace("job_", "note_"))
        x = 0.0
        for page_key, sheet in sheets:
            page_id, shift = len(pages), len(objects)
            pages.append({"id": page_id, "job_id": job_id, "name": name(page_key), "size": list(sheet.size),
                          "origin": [x, row_y], "visible": True})
            x += sheet.size[0] + PAGE_GAP
            counts = {}
            for item in sheet.objects:
                base = item["name"].rstrip("0123456789")
                counts[base] = counts.get(base, 0) + 1
            for item in sheet.objects:
                key = item["name"]
                base = key.rstrip("0123456789")
                item["name"] = name(key) + (" " + key[len(base):] if counts[base] > 1 and key != base else "")
                item["id"] += shift
                item["page_id"] = page_id
                item["layer_id"] = first_layer + keys.index(sheet.layers[item["layer_id"]])
            objects += sheet.objects
            groups += [{"id": len(groups) + index + 1, "page_id": page_id, "name": name(key),
                        "member_ids": [member + shift for member in members]}
                       for index, (key, members) in enumerate(sheet.groups)]
            if sheet.image:
                pictures.append((sheet.image, sheet.ids["picture"] + shift))
            if getattr(sheet, "optimization", None):
                job["optimization"] = {"version": 1, "settings": sheet.optimization}
            if not ids:
                ids = dict(sheet.ids, layers={key: first_layer + index for index, key in enumerate(keys)})
        jobs.append(job)
        row_y += max(sheet.size[1] for _, sheet in sheets) + PAGE_GAP
    # Job notes came with schema 38; the other scenes stay on the schema they were written for.
    schema = 38 if any("notes" in job for job in jobs) else 36
    document = {
        "version": schema, "name": name(built.title), "snapping": SNAPPING,
        "jobs": jobs, "pages": pages, "groups": groups,
        "variable_templates": [], "linked_artwork": [], "next_link_id": 1, "next_job_id": len(jobs),
        "next_page_id": len(pages), "next_group_id": len(groups) + 1, "active_job": 0, "active_page": 0,
        "objects": objects, "next_id": len(objects) + 1,
        "layers": layers, "next_layer_id": len(layers), "next_stage_id": len(layers) + 1,
    }
    assets, bindings, records = [], [], b""
    for image, picture in pictures:
        width, height = image
        if image not in _photos:
            _photos[image] = photo(width, height)
        rgba = _photos[image]
        asset = hashlib.sha256(b"SparkLine asset v1\0" + bytes([1]) + struct.pack("<II", width, height) + rgba).hexdigest()
        bindings.append({"asset_id": asset, "location": {"slot": "geometry_image", "object_id": picture}})
        if any(known["id"] == asset for known in assets):
            continue
        payload = png(width, height, rgba)
        assets.append({"id": asset, "kind": "rgba_png", "width": width, "height": height, "raw_len": len(rgba)})
        records += (bytes.fromhex(asset) + bytes([1]) + struct.pack("<IIQQ", width, height, len(rgba), len(payload))
                    + hashlib.sha256(payload).digest() + payload)
    manifest = json.dumps({"container_version": 5, "document_schema": schema, "document": document,
                           "assets": assets, "bindings": bindings},
                          ensure_ascii=False, separators=(",", ":")).encode()
    with open(out, "wb") as file:
        file.write(b"SPARKPK5" + struct.pack("<II", len(manifest), len(assets))
                   + hashlib.sha256(manifest).digest() + manifest + records)
    if ids_out:
        with open(ids_out, "w") as file:
            json.dump(ids, file, indent=1)
    return ids


def main(arguments):
    if not arguments or arguments[0] in ("-h", "--help"):
        print(__doc__)
        return
    option = lambda flag, default: arguments[arguments.index(flag) + 1] if flag in arguments else default
    ids = write(arguments[0], option("--lang", "it"), option("--scene", "bottega"), option("--ids", None))
    print(f"{arguments[0]}: scene {option('--scene', 'bottega')}, {len(ids) - 1} objects, "
          f"language {option('--lang', 'it')}")


if __name__ == "__main__":
    main(sys.argv[1:])
