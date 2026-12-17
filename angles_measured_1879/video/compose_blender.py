"""Overlay captions, leader lines and insets on the Blender frames.
python3 compose_blender.py tour      cap/btour_raw    -> cap/btour
python3 compose_blender.py measure   cap/bmeasure_raw -> cap/bmeasure"""
import json, math, re, sys
from multiprocessing import Pool
from pathlib import Path
import cairo

D = Path(__file__).resolve().parent
W, H, FPS = 1920, 1080, 30
INK, DIM, GOLD, CY, AM = (0.95, 0.95, 0.93), (0.64, 0.66, 0.7), (0.88, 0.70, 0.33), (0.43, 0.82, 0.9), (1.0, 0.65, 0.27)
BEBAS, SANS, MONO = "Bebas Neue", "Noto Sans", "JetBrains Mono"
SRC = "Ibáñez & Perrier (1886)"
ease = lambda u: u * u * (3 - 2 * u)
clamp = lambda x: max(0.0, min(1.0, x))

def text(c, x, y, s, size, col, font=SANS, a=1.0, anchor="l", bold=False):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); w = c.text_extents(s).x_advance
    c.move_to(x - (w / 2 if anchor == "c" else w if anchor == "r" else 0), y); c.set_source_rgba(*col, a); c.show_text(s); return w

def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()

def tw(c, s, size, font):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size); return c.text_extents(s).x_advance
def card_w(c, title, items, src, w=0):
    return max([w, tw(c, title.upper(), 40, BEBAS) + 60] + [tw(c, s, 25, SANS) + 80 for s in items] + [tw(c, src or "", 17, SANS) + 60])
def card(c, x, y, title, items, src, a, accent=GOLD, w=0):
    w = card_w(c, title, items, src, w)
    h = 78 + 42 * len(items) + (34 if src else 0)
    rrect(c, x, y, w, h, 12); c.set_source_rgba(0.04, 0.05, 0.07, 0.82 * a); c.fill()
    c.rectangle(x, y + 10, 5, h - 20); c.set_source_rgba(*accent, a); c.fill()
    text(c, x + 28, y + 52, title.upper(), 40, accent, BEBAS, a)
    for i, s in enumerate(items):
        c.arc(x + 34, y + 84 + 42 * i, 3.5, 0, 2 * math.pi); c.set_source_rgba(*DIM, a); c.fill()
        text(c, x + 48, y + 92 + 42 * i, s, 25, INK, SANS, a)
    if src: text(c, x + 28, y + h - 16, src, 17, DIM, SANS, a)
    return h

def caps():
    s = (D / "capture.py").read_text(); body = s[s.index("TOUR = ["):s.index("\n]\n", s.index("TOUR = [")) + 3]
    env = dict(cap=lambda t, i, src: (t, i, src), SRC=SRC); exec(body, env)
    out = {}
    for key, *_rest, html in env["TOUR"]:
        if key is None:
            t = re.search(r"<h2>(.*?)</h2>", html).group(1); it = re.findall(r"<li>(.*?)</li>", html)
            sm = re.search(r"class='src'>(.*?)</div>", html); out.setdefault("_none", []).append((t, it, sm.group(1).replace("&amp;", "&") if sm else ""))
        else:
            t, it, src = html
            def fix(i):
                p = i.split(" ≈ "); return p[0] + (" about " + ", or ".join(p[1:]) if len(p) > 1 else "")
            out[key] = (t, [fix(i) for i in it], src)
    return out
CAPS = caps()

def tour_frame(args):
    i, fr, an, total = args
    key, f, n, ax, ay = an
    src = cairo.ImageSurface.create_from_png(str(fr)); c = cairo.Context(src)
    fin = ease(clamp(f / (0.9 * FPS))) * ease(clamp((n - f) / (0.6 * FPS)))
    if key in ("intro", "outro"):
        t, it, s = CAPS["_none"][0 if key == "intro" else 1]
        card(c, 70 - 40 * (1 - fin), 70, t, it, s, fin, CY)
    else:
        t, it, s = CAPS[key]
        h = 78 + 42 * len(it) + 34; cx, cy = 70 - 40 * (1 - fin), H - 70 - h
        if ay is not None and ay > 0.62 and ax < 0.5: cy = 70
        card(c, cx, cy, t, it, s, fin)
        if ax is not None and 0 < ax < 1 and 0 < ay < 1:
            px, py = ax * W, ay * H
            ex, ey = cx + card_w(c, t, it, s), cy + (h / 2)
            grow = ease(clamp((f - 0.4 * FPS) / (0.7 * FPS)))
            mx, my = ex + (px - ex) * grow, ey + (py - ey) * grow
            c.set_line_width(2); c.set_source_rgba(*GOLD, 0.9 * fin); c.move_to(ex, ey); c.line_to(mx, my); c.stroke()
            if grow > 0.98:
                pulse = 0.5 + 0.5 * math.sin(f / FPS * 4.0)
                for r, al in ((10, 0.95), (22 + 10 * pulse, 0.5 * (1 - pulse) + 0.15)):
                    c.arc(px, py, r, 0, 2 * math.pi); c.set_source_rgba(*GOLD, al * fin); c.set_line_width(2.5); c.stroke()
                c.arc(px, py, 4, 0, 2 * math.pi); c.set_source_rgba(*GOLD, fin); c.fill()
    # running part index along the bottom
    keys = [k for k in ["foot", "level", "limb", "clampSS", "alidade", "micro", "prism", "uprights", "scope", "ocular", "drum", "vcircle"]]
    if key in keys:
        x0 = W - 70 - 12 * 26
        for j, k in enumerate(keys):
            c.arc(x0 + j * 26, H - 40, 6 if k == key else 4, 0, 2 * math.pi)
            c.set_source_rgba(*(GOLD if k == key else DIM), 0.9 if k == key else 0.4); c.fill()
    src.write_to_png(str(D / "cap" / "btour" / f"f{i:05d}.png"))

# ---------------- measurement ----------------
TURN = 60 + 51 / 60 + 12.2 / 3600
def dms(x):
    s = round(x * 3600, 1); d = int(s // 3600); m = int(s % 3600 // 60); return f"{d}° {m:02d}′ {s % 60:04.1f}″"

def glow(c, x, y, r, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, 1, 0.98, 0.9, a); g.add_color_stop_rgba(0.15, 1, 0.9, 0.65, 0.55 * a); g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def inset(c, cx, cy, R, a, draw, label):
    c.save(); c.arc(cx, cy, R, 0, 2 * math.pi); c.clip(); draw(); c.restore()
    c.arc(cx, cy, R, 0, 2 * math.pi); c.set_source_rgba(*GOLD, a); c.set_line_width(4); c.stroke()
    text(c, cx, cy + R + 40, label, 26, GOLD, SANS, a, "c")

def eyepiece_view(c, cx, cy, R, rem_arcsec, slide, a):
    """Lit field, black wires (pp. 5-6); the light is rem_arcsec right of the right wire at slide 0; the square slides onto it."""
    k = 16.0  # px per arcsec in the inset
    c.set_source_rgba(0.10, 0.14, 0.2, a); c.paint()
    sq = 29.2 * k; off = 5.53 * slide
    base = cx - 40  # the right wire starts left of centre so the split happens mid-inset
    lx = base + rem_arcsec * k + 5.53 * k; ly = cy
    wx = base + off * k
    glow(c, lx, ly, 70, a)
    c.set_source_rgba(0, 0, 0, a); c.set_line_width(9)
    for x in (wx - sq, wx):
        c.move_to(x, cy - R); c.line_to(x, cy + R)
    for y in (cy - sq / 2, cy + sq / 2):
        c.move_to(cx - R, y); c.line_to(cx + R, y)
    c.stroke()

def microscope_view(c, cx, cy, R, parts, a):
    c.set_source_rgba(0.86, 0.87, 0.88, a); c.paint()
    px = 260  # px per division (0.1 g)
    idx = cx + 60; frac = 33.0 / 250  # index sits 0.132 of a division above the 67.60 mark
    mark = idx - frac * px
    for k in range(-3, 4):
        x = mark + k * px; c.set_source_rgba(0.08, 0.07, 0.06, a); c.set_line_width(7)
        c.move_to(x, cy - R); c.line_to(x, cy + (60 if k else 110)); c.stroke()
        text(c, x, cy + 150, f"{67.6 + 0.1 * k:.2f} g", 30, (0.08, 0.07, 0.06), SANS, a, "c")
    c.set_source_rgba(0.75, 0.1, 0.1, 0.5 * a); c.set_line_width(2); c.set_dash([8, 8]); c.move_to(idx, cy - R); c.line_to(idx, cy + R); c.stroke(); c.set_dash([])
    wx = idx + (mark - idx) * (parts / 33.0)
    c.set_source_rgba(0.8, 0.1, 0.1, a); c.set_line_width(3)
    for d in (-11, 11):
        c.move_to(wx + d, cy - R); c.line_to(wx + d, cy + R)
    c.stroke()

def measure_frame(args):
    i, fr, st, total = args
    t = st["t"]; src = cairo.ImageSurface.create_from_png(str(fr)); c = cairo.Context(src)
    T = total / FPS
    # the two lights
    wide = clamp(1 - (t - 9.0) / 0.6) if t < 12 else clamp((t - 20.8) / 0.8)
    for key, lab in (("l1", "M'Sabiha light"), ("l2", "Tetica light")):
        x, y, z = st[key]
        if z > 0 and 0 < x < 1 and 0 < y < 1:
            glow(c, x * W, y * H, 38, 0.95)
            text(c, x * W, y * H - 34, lab, 22, INK, SANS, 0.9 * wide, "c")
    # title + live turn
    a0 = clamp(t / 0.8) * clamp((T - t) / 0.6)
    card(c, 60, 60, "Filhaoussen, night: one angle", [f"Alidade turned: {dms(st['az'])}",
         "From the M'Sabiha light to the Tetica light"], "", a0 * clamp(1 - (t - 9.2) / 0.5) if t < 20 else a0 * clamp((t - 21) / 0.5), CY, 720)
    # eyepiece inset: light enters during the end of the turn, then the wire square slides onto it
    ea = clamp((t - 6.5) / 0.6) * clamp((15.0 - t) / 0.5)
    if ea > 0:
        rem = (TURN - st["az"]) * 3600
        cx, cy, R = 1520, 470, 300
        inset(c, cx, cy, R, ea, lambda: eyepiece_view(c, cx, cy, R, rem, st["eye"], ea), "Through the eyepiece: the wire splits the light")
        text(c, cx, cy + R + 82, f"eyepiece drum {st['eye'] * 3.24:4.2f} parts × 1.707″ = {st['eye'] * 5.53:4.2f}″", 24, CY, MONO, ea, "c")
        ex, ey = st["eyep"][0] * W, st["eyep"][1] * H
        if t > 9.6 and 0 < st["eyep"][0] < 1 and st["eyep"][2] > 0:
            c.set_source_rgba(*GOLD, 0.8 * ea); c.set_line_width(2); c.move_to(cx - R, cy); c.line_to(ex, ey); c.stroke()
            c.arc(ex, ey, 9, 0, 2 * math.pi); c.stroke()
    # microscope inset
    ma = clamp((t - 14.6) / 0.6) * clamp((21.0 - t) / 0.5)
    if ma > 0:
        cx, cy, R = 1520, 470, 300; parts = 33.0 * st["mic"]
        inset(c, cx, cy, R, ma, lambda: microscope_view(c, cx, cy, R, parts, ma), "Microscope A: double wire onto the mark below")
        text(c, cx, cy + R + 82, f"microscope drum {parts:4.1f} parts × 4 cc = {parts * 4 / 10000:.5f} g", 24, AM, MONO, ma, "c")
        mx, my = st["micp"][0] * W, st["micp"][1] * H
        if 0 < st["micp"][0] < 1 and st["micp"][2] > 0:
            c.set_source_rgba(*GOLD, 0.8 * ma); c.set_line_width(2); c.move_to(cx - R, cy); c.line_to(mx, my); c.stroke()
            c.arc(mx, my, 9, 0, 2 * math.pi); c.stroke()
    # result
    ra = clamp((t - 20.6) / 0.7)
    if ra > 0:
        card(c, 60, H - 330, "Circle + drum = full direction", ["Circle: 67.60 g + 33.0 × 4 cc = 67.61320 g",
             "Eyepiece drum: + 3.24 × 1.707″ = + 0.00171 g", "Turn from M'Sabiha to Tetica: 67.61491 g = 60° 51′ 12″",
             "Printed for Filhaoussen: 60° 51′ 12.2″ (p. 88)"], SRC + ", pp. 4–9, 88. Drum values illustrate the reading.", ra, GOLD, 900)
    src.write_to_png(str(D / "cap" / "bmeasure" / f"f{i:05d}.png"))

if __name__ == "__main__":
    mode, raw = sys.argv[1], D / sys.argv[2]
    outdir = D / "cap" / ("btour" if mode == "tour" else "bmeasure"); outdir.mkdir(parents=True, exist_ok=True)
    frames = sorted(raw.glob("f*.png"))
    if mode == "tour":
        an = json.load(open(raw / "anchors.json"))
        jobs = [(i, fr, an[int(fr.stem[1:])], len(an)) for i, fr in enumerate(frames)]
        fn = tour_frame
    else:
        st = json.load(open(raw / "state.json"))["frames"]
        jobs = [(i, fr, st[int(fr.stem[1:])], len(st)) for i, fr in enumerate(frames)]
        fn = measure_frame
    if len(sys.argv) > 3: jobs = [j for j in jobs if j[0] in {int(x) for x in sys.argv[3].split(",")}]
    with Pool(12) as p: p.map(fn, jobs, chunksize=8)
    print(mode, len(jobs))
