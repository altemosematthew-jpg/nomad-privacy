"""Gilded atlas: engraved gold maps on near-black, drawn with cairo at 1080 x 1920."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import json, math
import numpy as np, cairocffi as cairo, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import shape, Polygon, MultiPolygon, box
from shapely.ops import unary_union
R = ROOT + "assets"; W, H = 1080, 1920
INK = (.043, .036, .031); LAND = (.094, .080, .064); LAND2 = (.125, .104, .078)
GOLD = (.886, .698, .333); DIM = (.50, .400, .215); IVORY = (.965, .925, .845); PALE = (.80, .745, .64)

# ---------- type ----------
class Face:
    def __init__(s, name):
        p = f"{R}/fonts/{name}.ttf"; s.tt = TTFont(p); s.gs = s.tt.getGlyphSet(); s.order = s.tt.getGlyphOrder(); s.upm = s.tt["head"].unitsPerEm
        s.hb = hb.Font(hb.Face(hb.Blob.from_file_path(p))); s.g = {}; s.run = {}
    def shape(s, text, track=0):
        if not text: return [], 0
        k = (text, track)
        if k not in s.run:
            b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(s.hb, b, {"kern": True, "liga": track == 0}); x = 0; out = []
            for i, p in zip(b.glyph_infos, b.glyph_positions): out.append((s.order[i.codepoint], x + p.x_offset, p.y_offset)); x += p.x_advance + track * s.upm
            s.run[k] = (out, x - track * s.upm)
        return s.run[k]
    def glyph(s, n):
        if n not in s.g: p = DecomposingRecordingPen(s.gs); s.gs[n].draw(p); s.g[n] = p.value
        return s.g[n]
F = {k: Face(v) for k, v in dict(reg="CaslonText-Regular", it="CaslonText-Italic", bold="CaslonText-Bold", disp="CaslonDisplay-Regular", sans="Franklin-SemiBold").items()}
def width(t, size, face="bold", track=0): f = F[face]; return f.shape(t, track)[1] * size / f.upm
def text_path(c, t, x, y, size, face="bold", track=0, align=0):
    f = F[face]; run, w = f.shape(t, track); k = size / f.upm; x -= w * k * align
    for n, gx, gy in run:
        ox, oy = x + gx * k, y - gy * k; cur = (0, 0)
        for op, a in f.glyph(n):
            P = [(ox + q[0] * k, oy - q[1] * k) for q in a if q is not None]
            if op == "moveTo": c.move_to(*P[0]); cur = P[0]
            elif op == "lineTo": c.line_to(*P[0]); cur = P[0]
            elif op == "curveTo": c.curve_to(*P[0], *P[1], *P[2]); cur = P[2]
            elif op == "qCurveTo":
                for i in range(len(P) - 1):
                    q = P[i]; e = P[i + 1] if i == len(P) - 2 else ((P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2)
                    c.curve_to(cur[0] + 2 / 3 * (q[0] - cur[0]), cur[1] + 2 / 3 * (q[1] - cur[1]), e[0] + 2 / 3 * (q[0] - e[0]), e[1] + 2 / 3 * (q[1] - e[1]), *e); cur = e
            elif op in ("closePath", "endPath"): c.close_path()
    return w * k
def text(c, t, x, y, size, face="bold", col=IVORY, a=1, track=0, align=0, halo=0, halo_a=.85):
    if a <= 0 or not t: return 0
    c.new_path(); w = text_path(c, t, x, y, size, face, track, align)
    if halo: c.set_source_rgba(*INK, a * halo_a); c.set_line_width(halo); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*col, a); c.fill(); return w

# ---------- map data ----------
def merc(lat): return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))
def to_m(g):
    def ring(r): return [(x, merc(max(-84, min(84, y)))) for x, y in r.coords]
    ps = [g] if g.geom_type == "Polygon" else [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon"]
    return MultiPolygon([Polygon(ring(p.exterior), [ring(i) for i in p.interiors]) for p in ps if not p.is_empty])
_topo = {}
def countries(res="50m"):
    if res in _topo: return _topo[res]
    g = f"{R}/data/countries-{res}.json"; import gzip, os; t = json.load(open(g) if os.path.exists(g) else gzip.open(g + ".gz", "rt")); sx, sy = t["transform"]["scale"]; tx, ty = t["transform"]["translate"]; arcs = []
    for a in t["arcs"]:
        x = y = 0; o = []
        for dx, dy in a: x += dx; y += dy; o.append((x * sx + tx, y * sy + ty))
        arcs.append(o)
    def ring(ix):
        o = []
        for i in ix: seg = arcs[i] if i >= 0 else arcs[~i][::-1]; o += seg if not o else seg[1:]
        u = [o[0]]
        for x, y in o[1:]:
            while x - u[-1][0] > 180: x -= 360
            while x - u[-1][0] < -180: x += 360
            u.append((x, y))
        return u
    out = {}
    for g in t["objects"]["countries"]["geometries"]:
        if g["type"] not in ("Polygon", "MultiPolygon"): continue
        polys = [g["arcs"]] if g["type"] == "Polygon" else g["arcs"]
        ps = [Polygon(ring(p[0]), [ring(h) for h in p[1:] if len(ring(h)) > 3]).buffer(0) for p in polys if len(ring(p[0])) > 3]
        out[g["properties"]["name"]] = unary_union(ps)
    if "United States of America" in out: out["Alaska"] = out["United States of America"].intersection(unary_union([box(-195, 50.5, -129.9, 73), box(165, 50.5, 180.1, 73)])).buffer(0)
    if "Russia" in out and "Ukraine" in out:   # the source file draws Crimea as Russia; the UN General Assembly recognises it as Ukraine, and so do these maps
        b_ = box(32.3, 44.2, 36.66, 46.25); k = out["Russia"].intersection(b_)
        if not k.is_empty: out["Russia"] = out["Russia"].difference(b_).buffer(0); out["Ukraine"] = unary_union([out["Ukraine"], k.buffer(.02)]).buffer(0)
    U = ("Russia", "Ukraine", "Belarus", "Kazakhstan", "Uzbekistan", "Turkmenistan", "Kyrgyzstan", "Tajikistan", "Georgia", "Armenia", "Azerbaijan", "Moldova", "Lithuania", "Latvia", "Estonia")
    if all(n in out for n in U): out["Soviet Union"] = unary_union([out[n].buffer(.01) for n in U]).buffer(0)   # one shape, for stories from before 1991
    _topo[res] = out; return out
def lake(name):
    for f in json.load(open(f"{R}/data/lakes50.geojson"))["features"]:
        if name.lower() in str(f["properties"].get("name")).lower(): return shape(f["geometry"]).buffer(0)
def rings(g, tol=0):
    g = g.simplify(tol) if tol else g; ps = [g] if g.geom_type == "Polygon" else [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon"]
    return [np.array(r.coords) for p in ps for r in [p.exterior, *p.interiors] if len(r.coords) > 3]

class Region:
    """All shapes for one part of the world, in map units, ready to draw."""
    def __init__(s, lon0, lat0, lon1, lat1, water=(.15, .32, .52, .76, 1.05, 1.4), res="50m", tol=.006):
        b = box(lon0, lat0, lon1, lat1); s.c = {}
        for n, g in countries(res).items():
            q = g.intersection(b)
            if not q.is_empty: s.c[n] = to_m(q.buffer(0))
        s.land = unary_union([g.buffer(.004) for g in s.c.values()]); s.tol = tol; mb = to_m(b).buffer(-.05)
        s.land_r = rings(s.land, tol); s.c_r = {n: rings(g, tol) for n, g in s.c.items()}
        s.water = [rings(s.land.buffer(d).simplify(.02).intersection(mb), 0) for d in water]
class Cam:
    def __init__(s, lon, lat, scale, cx=W / 2, cy=880): s.x, s.y, s.s, s.cx, s.cy = lon, merc(lat), scale, cx, cy
    def pt(s, lon, lat): return s.cx + (lon - s.x) * s.s, s.cy - (merc(lat) - s.y) * s.s
    def arr(s, a): return np.stack([s.cx + (a[:, 0] - s.x) * s.s, s.cy - (a[:, 1] - s.y) * s.s], 1)
def ease(t): t = max(0., min(1., t)); return t * t * t * (t * (6 * t - 15) + 10)
def out(t): t = max(0., min(1., t)); return 1 - (1 - t) ** 3
def ramp(t, a, b): return max(0., min(1., (t - a) / (b - a))) if b > a else float(t >= a)
def pulse(t, a, b, f=.25): return ramp(t, a, a + f) * (1 - ramp(t, b - f, b))
def cam_path(keys, t):
    """keys = [(time, lon, lat, scale)] with smooth moves between them."""
    if t <= keys[0][0]: k = keys[0]; return Cam(*k[1:])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = ease((t - a[0]) / (b[0] - a[0])); return Cam(a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u))
    return Cam(*keys[-1][1:])
def path(c, rs, cam, pad=260):
    for a in rs:
        p = cam.arr(a)
        if p[:, 0].max() < -pad or p[:, 0].min() > W + pad or p[:, 1].max() < -pad or p[:, 1].min() > H + pad: continue
        # skip points closer than half a pixel
        if len(p) > 40:
            d = np.abs(np.diff(p, axis=0)).max(1); keep = np.concatenate([[True], np.cumsum(d) // .7 != np.concatenate([[0], np.cumsum(d)[:-1]]) // .7]); p = p[keep]
        L = p.tolist(); c.move_to(*L[0])
        for q in L[1:]: c.line_to(*q)
        c.close_path()
def hatch(c, cam, anchor, gap=13, width_=1.5, col=GOLD, a=.5, slope=1.0):
    """Engraver's hatching across the current clip, pinned to a map point so it travels with the land."""
    ax, ay = cam.pt(*anchor); off = (ax + ay * slope) % gap; x = -H * slope - gap + off; c.new_path()
    while x < W + H * slope: c.move_to(x + H * slope, 0); c.line_to(x, H); x += gap
    c.set_line_width(width_); c.set_source_rgba(*col, a); c.stroke()
_rng = np.random.default_rng(5)
def _surface(rgba): h, w = rgba.shape[:2]; return cairo.ImageSurface.create_for_data(bytearray(rgba.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)
def _make_overlay():
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (W * .82)) ** 2 + ((yy - H * .47) / (H * .66)) ** 2); v = np.clip((d - .55) / .75, 0, 1) ** 1.5 * .62
    top = np.clip(1 - yy / 330, 0, 1) ** 1.4 * .45; bot = np.clip((yy - 1420) / 400, 0, 1) ** 1.2 * .72; a = 1 - (1 - v) * (1 - top) * (1 - bot); z = np.zeros((H, W, 4), np.uint8); z[..., 3] = (a * 255).astype(np.uint8)
    n = _rng.normal(0, 1, (H // 2, W // 2)); n = np.kron(n, np.ones((2, 2)))[:H, :W]; g = np.clip(np.abs(n) * 7, 0, 20).astype(np.uint8); w = np.zeros((H, W, 4), np.uint8); lit = n > 0
    w[..., 3] = g; [w.__setitem__((..., i), np.where(lit, g * v0 // 255, 0)) for i, v0 in enumerate((150, 190, 215))]; return _surface(z), _surface(w)
SHADE, GRAIN = _make_overlay()

def base_map(c, reg, cam, dim=1.0, grat=5):
    c.set_source_rgb(*INK); c.paint()
    for i, w in enumerate(reg.water):
        c.new_path(); path(c, w, cam); c.set_line_width(1.5); c.set_source_rgba(*DIM, dim * (.62, .46, .34, .24, .16, .10)[i]); c.stroke()
    c.new_path(); path(c, reg.land_r, cam); c.set_source_rgb(*LAND); c.fill()
    c.new_path(); [path(c, r, cam) for r in reg.c_r.values()]; c.set_line_width(1.6); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgba(*DIM, .72 * dim); c.stroke()
    c.new_path(); path(c, reg.land_r, cam); c.set_line_width(2.4); c.set_source_rgba(*DIM, .95 * dim); c.stroke()
    lon_a, lon_b = cam.x - cam.cx / cam.s, cam.x + (W - cam.cx) / cam.s; c.new_path()
    for lo in range(int(lon_a // grat) * grat, int(lon_b) + grat, grat): x = cam.pt(lo, 0)[0]; c.move_to(x, 0); c.line_to(x, H)
    for la in range(-80, 85, grat):
        y = cam.pt(0, la)[1]
        if -5 < y < H + 5: c.move_to(0, y); c.line_to(W, y)
    c.set_line_width(1); c.set_source_rgba(*DIM, .20 * dim); c.stroke()
def finish(c, cam, plate=None, grat=5, a=1):
    c.set_source_surface(SHADE); c.paint(); c.set_source_surface(GRAIN); c.paint()
    # neatline: the ruled border of an atlas plate, with ticks that slide as the map moves
    m = 34; c.new_path(); c.rectangle(m, m, W - 2 * m, H - 2 * m); c.set_line_width(2); c.set_source_rgba(*GOLD, .62 * a); c.stroke(); c.rectangle(m + 11, m + 11, W - 2 * m - 22, H - 2 * m - 22); c.set_line_width(1); c.set_source_rgba(*GOLD, .40 * a); c.stroke()
    lon_a, lon_b = cam.x - cam.cx / cam.s, cam.x + (W - cam.cx) / cam.s; c.new_path()
    for lo in range(int(lon_a) - 1, int(lon_b) + 2):
        x = cam.pt(lo, 0)[0]
        if m + 14 < x < W - m - 14: L = 11 if lo % grat else 22; c.move_to(x, m); c.line_to(x, m + L); c.move_to(x, H - m); c.line_to(x, H - m - L)
    for la in range(-80, 81):
        y = cam.pt(0, la)[1]
        if m + 14 < y < H - m - 14: L = 11 if la % grat else 22; c.move_to(m, y); c.line_to(m + L, y); c.move_to(W - m, y); c.line_to(W - m - L, y)
    c.set_line_width(1.6); c.set_source_rgba(*GOLD, .62 * a); c.stroke()
    if plate:
        w = width(plate, 25, "reg", .22); text(c, plate, W / 2, 236, 25, "reg", GOLD, .95 * a, track=.22, align=.5, halo=12); c.new_path()
        for sgn in (-1, 1): x = W / 2 + sgn * (w / 2 + 26); c.move_to(x, 228); c.line_to(x + sgn * 74, 228)
        c.set_line_width(1.4); c.set_source_rgba(*GOLD, .55 * a); c.stroke()

# ---------- captions ----------
def chunks(meta, skip=(), most=19):
    """Break the shown words into short one-line captions that never mix two sentences."""
    o = []
    for li, ln in enumerate(meta["lines"]):
        if li in skip: continue
        cur = []
        for i, (w, t) in enumerate(ln["shown"]):
            if cur and len(" ".join(x[0] for x in cur) + " " + w) > most: o.append(cur); cur = []
            cur.append((w, t))
            if w[-1] in ".,?!" and (len(" ".join(x[0] for x in cur)) > 8): o.append(cur); cur = []
        if cur: o.append(cur)
        if o: o[-1] = o[-1] + [("__end", ln["end"])]
    res = []
    for i, k in enumerate(o):
        ws = [x for x in k if x[0] != "__end"]; end = k[-1][1] + .28 if k[-1][0] == "__end" else o[i + 1][0][1]; res.append((ws, end))
    return res
def caption(c, cs, t, y=1392, size=74):
    for ws, end in cs:
        t0 = ws[0][1] - .06
        if t0 <= t < end:
            full = " ".join(w for w, _ in ws); sz = min(size, size * 850 / max(1, width(full, size))); sp = width(" ", sz) or sz * .25; tot = sum(width(w, sz) for w, _ in ws) + sp * (len(ws) - 1)
            a = out(ramp(t, t0, t0 + .10)); x = W / 2 - tot / 2; now = max([i for i, (_, s) in enumerate(ws) if s - .04 <= t] or [0])
            for i, (w, _) in enumerate(ws): text(c, w, x, y + (1 - a) * 12, sz, "bold", GOLD if i == now else IVORY, a * (1 if i <= now else .62), halo=15); x += width(w, sz) + sp
            return

def fill_country(c, cam, rs, a, h_a=.42, gap=13, anchor=(-65, -18), glow=1):
    if a <= 0: return
    c.save(); c.new_path(); path(c, rs, cam); c.set_source_rgba(*LAND2, a); c.fill_preserve(); c.clip(); hatch(c, cam, anchor, gap, 1.4, GOLD, h_a * a); c.restore()
    c.new_path(); path(c, rs, cam); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for w, k in ((16, .10 * glow), (8, .16 * glow), (3.4, 1)): c.set_line_width(w); c.set_source_rgba(*GOLD, k * a); c.stroke_preserve()
    c.new_path()
