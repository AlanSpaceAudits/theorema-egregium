"""Follow-up to Four Peaks Across the Sea: how the 1879 angles were measured, intrinsic and extrinsic.
python3 render.py            render all parts
python3 render.py NAME t ... stills
python3 render.py --list"""
import math, subprocess, sys
from multiprocessing import Pool
from pathlib import Path

import cairo

D = Path(__file__).resolve().parent
from canvas import Canvas, ramp, ease, W, H, FPS, INK, DIM, CY, YL, GR, RD, PAN, EDGE, BEBAS, SANS, MONO  # noqa: E402

A = D / "assets"
AM = (255, 165, 70)          # computed: amber
PK = (233, 30, 144)          # theodolite / levelled horizon: magenta (as in the SE sim)
GOLD = (240, 180, 41)        # chords
BOOK = "Ibáñez, C., & Perrier, F. (1886). Jonction géodésique et astronomique de l'Algérie avec l'Espagne, exécutée en commun en 1879. Paris: Imprimerie nationale."
GAUSS = "Gauss, C. F. (1902). General investigations of curved surfaces of 1827 and 1825 (J. C. Morehead & A. M. Hiltebeitel, Trans.). Princeton: Princeton University Library."
IB65 = "Ibáñez, C. (1865). Base centrale de la triangulation géodésique d'Espagne. Madrid: Rivadeneyra."
FER = "Ferrero, A. (1899). Rapport sur les triangulations présenté à la douzième Conférence générale à Stuttgart en 1898. Florence: Barbèra."

_IMG = {}
def img(cv, name, cx, cy, mw, mh, a=1.0, frame=True):
    if a <= 0:
        return
    if name not in _IMG:
        _IMG[name] = cairo.ImageSurface.create_from_png(str(A / f"{name}.png"))
    s = _IMG[name]
    k = min(mw / s.get_width(), mh / s.get_height())
    w, h = s.get_width() * k, s.get_height() * k
    if frame:
        cv.rrect(cx - w / 2 - 6, cy - h / 2 - 6, w + 12, h + 12, 6, EDGE, a * 0.6)
    c = cv.c
    c.save(); c.translate(cx - w / 2, cy - h / 2); c.scale(k, k)
    c.set_source_surface(s, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint_with_alpha(a); c.restore()

def head(cv, t, s, sub=None):
    cv.text(60, 92, s, 76, INK, BEBAS, a=ramp(t, 0))
    if sub:
        cv.text(62, 134, sub, 26, DIM, a=ramp(t, 0.3))

def foot(cv, s, a=1.0):
    cv.text(60, H - 22, s, 18, DIM, a=a)

def rows(cv, t, x, y, items, size=30, gap=50):
    for i, it in enumerate(items):
        cv.text(x, y + i * gap, it[2], size, it[1], it[3] if len(it) > 3 else SANS, a=ramp(t, it[0]))

def card(cv, x, y, w, h, a, col=EDGE):
    cv.rrect(x, y, w, h, 14, PAN, a * 0.95)
    cv.rrect(x, y, 6, h, 3, col, a)

def wrap(s, n):
    out, ln = [], ""
    for wd in s.split():
        if len(ln) + len(wd) + 1 > n:
            out.append(ln); ln = wd
        else:
            ln = (ln + " " + wd).strip()
    return out + [ln]

def para(cv, x, y, s, size, col, a, n=60, gap=None):
    for i, ln in enumerate(wrap(s, n)):
        cv.text(x, y + i * (gap or size * 1.35), ln, size, col, a=a)

# ---------------- scenes ----------------
def s_title(cv, t, T):
    # cards come up as the narration names each topic (times from the S02 take)
    cv.clear()
    cv.text(W / 2, 118, "HOW THE ANGLES WERE MEASURED", 96, INK, BEBAS, "c", ramp(t, 0.2))
    cv.text(W / 2, 176, "Intrinsic and extrinsic curvature in the 1879 Spain–Algeria junction  ·  a follow-up to Four Peaks Across the Sea", 28, CY, SANS, "c", ramp(t, 0.6))
    items = [(2.6, "pl1_map", "Spain–Algeria, 1879"),
             (7.4, "p088_excess", "Every triangle over 180°"),
             (13.2, "pl2_circle", "How the angles were read"),
             (17.8, "h_map", "Gauss's Hanover survey"),
             (20.3, "gq20", "Theorema Egregium"),
             (27.3, "leg_note", "Legendre's theorem"),
             (29.1, None, "What a flat surface would need")]
    cells = [(270, 420), (730, 420), (1190, 420), (1650, 420), (500, 770), (960, 770), (1420, 770)]
    for (t0, name, cap), (cx, cy) in zip(items, cells):
        a = ramp(t, t0)
        if a <= 0:
            continue
        cv.rrect(cx - 215, cy - 150, 430, 340, 14, PAN, a * 0.95)
        if name:
            img(cv, name, cx, cy - 10, 390, 250, a)
        else:
            tri = [(cx - 190, cy + 80), (cx + 20, cy + 80), (cx - 110, cy - 110)]
            cv.line(tri + [tri[0]], YL, a, 3)
            cv.text(cx + 50, cy - 10, "A + B + C", 30, INK, SANS, "l", a)
            cv.text(cx + 50, cy + 30, "= 180°", 30, YL, SANS, "l", a)
        cv.text(cx, cy + 162, cap, 26, YL, SANS, "c", a)

def s_recap(cv, t, T):
    cv.clear(); head(cv, t, "WHERE WE LEFT OFF", "four summits, four triangles, every one over 180°")
    img(cv, "pl1_map", 470, 600, 700, 800, ramp(t, 0.6))
    img(cv, "p088_excess", 1340, 420, 920, 300, ramp(t, 1.6))
    rows(cv, t, 900, 680, [(2.6, CY, "Each triangle's measured angles sum to 180° + 43″ to 71″"),
                           (3.6, CY, "The four corner angles of the quadrilateral: 360° + 115.45″"),
                           (4.6, INK, "A plane allows exactly 180° and 360°"),
                           (6.0, YL, "This video: what exactly was measured, and how")], 30, 58)
    foot(cv, BOOK + " pp. 88, 274; Plate I.", ramp(t, 1))

def s_two(cv, t, T):
    cv.clear(); head(cv, t, "TWO KINDS OF MEASUREMENT", "both were made at the 1879 stations")
    a1, a2 = ramp(t, 0.8), ramp(t, 3.0)
    card(cv, 80, 200, 860, 640, a1, PK)
    cv.text(120, 270, "HORIZONTAL ANGLES", 56, PK, BEBAS, a=a1)
    for i, s in enumerate(["The turn of the telescope from one station's light to the next",
                           "Read on the level circle, at each station, about its own plumb line",
                           "Three stations, three angles: a closed figure on the surface",
                           "Angle sum minus 180° = spherical excess"]):
        para(cv, 120, 340 + i * 110, s, 30, INK, a1, 50)
    cv.text(120, 800, "INTRINSIC", 64, PK, BEBAS, a=ramp(t, 5.0))
    card(cv, 980, 200, 860, 640, a2, CY)
    cv.text(1020, 270, "VERTICAL ANGLES", 56, CY, BEBAS, a=a2)
    for i, s in enumerate(["How far one light stands above or below level",
                           "One sight line from one station: no closed figure",
                           "Compares the surface with a straight line through the air",
                           "Depends on the light travelling straight (refraction)"]):
        para(cv, 1020, 340 + i * 110, s, 30, INK, a2, 50)
    cv.text(1020, 800, "EXTRINSIC", 64, CY, BEBAS, a=ramp(t, 6.0))
    foot(cv, BOOK + " pp. 1–9, 83.", ramp(t, 1))

TERMS = [("Plumb line (zenith)", "The local vertical at a station, shown by a hanging weight or a level bubble."),
         ("Level plane", "The plane square to the plumb line at that station. The instrument's circle lies in it."),
         ("Horizontal angle", "The angle between two lights, read in the level plane: the angle between two vertical planes through the plumb line."),
         ("Chord", "The straight line through space joining two stations. No levelled instrument measures angles between chords."),
         ("Spherical excess", "The amount the three horizontal angles of a triangle exceed 180°. On a sphere it equals area ÷ R²."),
         ("Intrinsic", "Found from lengths and angles measured on the surface alone, with no outside reference (Gauss)."),
         ("Extrinsic", "Depends on how the surface sits in space, measured against straight lines outside it."),
         ("Central / inscribed angle", "Central: d ÷ R, the arc's angle at the centre. Inscribed: half of it, the dip of a sight line below level.")]

def s_kgauss(cv, t, T):
    cv.clear(); head(cv, t, "CURVATURE IN GAUSS'S OWN WORDS", "what K is, what it is for a sphere and a plane, and how lengths on the surface give it")
    rows_ = [("gq47", "Abstract, p. 47: K from the two extreme radii", 0.5),
             ("gq95", "1825, p. 95: the sphere", 2.5),
             ("gq20", "Art. 12, p. 20: the theorem", 4.5),
             ("gq28", "Art. 19, p. 28: K from the spread m of shortest lines", 6.5)]
    y = 175
    for n, cap, ts in rows_:
        a = ramp(t, ts)
        s = cairo.ImageSurface.create_from_png(str(A / f"{n}.png"))
        h = 880 * s.get_height() / s.get_width()
        cv.text(70, y + 22, cap, 22, YL, a=a)
        img(cv, n, 70 + 440, y + 36 + h / 2, 880, h, a)
        y += h + 70
    card(cv, 1010, 175, 850, 820, ramp(t, 1.0), PK)
    rows(cv, t, 1050, 240, [(1.2, INK, "K = 1 / (R₁ × R₂)"),
                            (3.0, INK, "Sphere: R₁ = R₂ = R, so K = 1 / R²"),
                            (3.6, INK, "Plane: K = 0"),
                            (5.0, PK, "Bend without stretching: K stays the same"),
                            (7.0, INK, "K = −(1/m) × ∂²m/∂p²", "DejaVu Sans"),
                            (7.6, DIM, "   m: spread between two shortest lines"),
                            (8.0, DIM, "   p: distance along them from their start"),
                            (8.4, DIM, "   the change in the rate of change of the spread"),
                            (10.0, CY, "On a sphere: excess ε = K × area"),
                            (10.6, CY, "so R = √(area ÷ ε)", "DejaVu Sans")], 30, 72)
    foot(cv, GAUSS + " pp. 20, 28, 47, 95.", ramp(t, 1))

def _geo(P, Q, n=48):
    om = math.acos(max(-1, min(1, sum(a * b for a, b in zip(P, Q)))))
    if om < 1e-9:
        return [P, Q]
    so = math.sin(om)
    return [tuple((math.sin((1 - u) * om) * a + math.sin(u * om) * b) / so for a, b in zip(P, Q)) for u in (i / n for i in range(n + 1))]

def _chain(cv, pts, col, a, w=3.0, step=18):
    cv.line(pts, col, a, w)
    acc, nxt = 0.0, step
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        while L > 0 and acc + L >= nxt:
            u = (nxt - acc) / L; x, y = x0 + u * (x1 - x0), y0 + u * (y1 - y0)
            nx, ny = -(y1 - y0) / L * 7, (x1 - x0) / L * 7
            cv.line([(x - nx, y - ny), (x + nx, y + ny)], col, a, 2)
            nxt += step
        acc += L

def segs(cv, x, y, parts, size, a, font=SANS):
    for txt, col in parts:
        x += cv.text(x, y, txt, size, col, font, a=a)

KR = 6371.0
def _eq(p):
    x = p / KR; cA = (math.cos(x) - math.cos(x) ** 2) / math.sin(x) ** 2
    h = x / 2
    return math.acos(cA), math.acos(math.cos(h) ** 2 + math.sin(h) ** 2 * cA) * KR

KSIM_T = dict(legs=0.5, s1=0.5, s2=2.0, ratio=2.5, grow0=4.0, grow1=16.0, card=17.0, rform=17.0, readR=2.5, kflat=17.0, foot=16.5)

def s_ksim(cv, t, T, tm=KSIM_T):
    cv.clear(); head(cv, t, "TWO LEGS, TWO ARCS: FLAT AND ON A SPHERE", "legs p from one point, 60° apart; arcs walked at a fixed distance from that point: s₁ at p, s₂ at p/2")
    pmax = math.pi * KR / 2
    p0 = tm.get('p0', 500)
    p = p0 + (pmax - p0) * ease(min(1, max(0, (t - tm['grow0']) / (tm['grow1'] - tm['grow0']))))
    A_ = math.pi / 3
    a, a1, a2, b = ramp(t, tm['legs']), ramp(t, tm['s1']), ramp(t, tm['s2']), ramp(t, tm['ratio'])
    rpx = 285; k = rpx / KR
    # flat panel: legs and arcs around the apex
    cv.text(470, 215, "FLAT  (K = 0)", 40, INK, BEBAS, "c", a)
    ax, ay = 470, 265
    fp = lambda d, th: (ax + d * k * math.sin(th), ay + d * k * math.cos(th))
    arc = lambda d: [fp(d, -A_ / 2 + A_ * i / 48) for i in range(49)]
    _chain(cv, [fp(0, 0), fp(p, -A_ / 2)], CY, a); _chain(cv, [fp(0, 0), fp(p, A_ / 2)], CY, a)
    _chain(cv, arc(p), GOLD, a1); _chain(cv, arc(p / 2), PK, a2)
    cv.text(fp(p / 2, -A_ / 2)[0] - 30, fp(p / 2, -A_ / 2)[1] + 30, "p", 30, CY, anchor="r", a=a)
    cv.text(ax, fp(p, 0)[1] + 44, "s₁", 30, GOLD, anchor="c", a=a1)
    cv.text(ax, fp(p / 2, 0)[1] - 16, "s₂", 30, PK, anchor="c", a=a2)
    # sphere panel
    cx, cy, e = 1450, 520, math.radians(38)
    cv.text(cx, 215, "SPHERE  (K = 1/R²)", 40, INK, BEBAS, "c", a)
    cv.circle(cx, cy, rpx, EDGE, a, w=2)
    up = (-math.sin(e), 0, math.cos(e))
    def pr(P):
        return (cx + P[1] * rpx, cy - (P[0] * up[0] + P[2] * up[2]) * rpx)
    for lat in range(-60, 90, 30):
        ring = [(math.cos(math.radians(lat)) * math.cos(math.radians(g)), math.cos(math.radians(lat)) * math.sin(math.radians(g)), math.sin(math.radians(lat))) for g in range(0, 361, 6)]
        vis = [pr(q) for q in ring if q[0] * math.cos(e) + q[2] * math.sin(e) > 0]
        if len(vis) > 2:
            cv.line(vis, EDGE, a * 0.6, 1)
    def pt(d, lam):
        x = d / KR
        return (math.sin(x) * math.cos(lam), math.sin(x) * math.sin(lam), math.cos(x))
    sarc = lambda d: [pr(pt(d, -A_ / 2 + A_ * i / 48)) for i in range(49)]
    for lam in (-A_ / 2, A_ / 2):
        _chain(cv, [pr(pt(p * i / 48, lam)) for i in range(49)], CY, a)
    _chain(cv, sarc(p), GOLD, a1); _chain(cv, sarc(p / 2), PK, a2)
    lp, b1, b2 = pr(pt(p / 2, -A_ / 2)), pr(pt(p, 0)), pr(pt(p / 2, 0))
    cv.text(lp[0] - 26, lp[1] + 34, "p", 30, CY, anchor="r", a=a)
    cv.text(b1[0], b1[1] + 44, "s₁", 30, GOLD, anchor="c", a=a1)
    cv.text(b2[0], b2[1] - 18, "s₂", 30, PK, anchor="c", a=a2)
    # lengths: flat arcs d × angle; sphere arcs R sin(d/R) × angle
    f1, f2 = p * A_, p / 2 * A_
    g1, g2 = KR * math.sin(p / KR) * A_, KR * math.sin(p / 2 / KR) * A_
    rho = g1 / (2 * g2)
    sk = 2 / p * math.acos(min(1.0, rho))
    rows(cv, t, 110, 830, [(tm['legs'] + 2, CY, f"legs p = {p:,.0f} km"), (tm['s1'] + 2, GOLD, f"arc s₁ = {f1:,.0f} km"),
                           (tm['s2'] + 0.5, PK, f"arc s₂ = {f2:,.0f} km")], 28, 44)
    rows(cv, t, 1370, 830, [(tm['legs'] + 2, CY, f"legs p = {p:,.0f} km"), (tm['s1'] + 2, GOLD, f"arc s₁ = {g1:,.0f} km"),
                            (tm['s2'] + 0.5, PK, f"arc s₂ = {g2:,.0f} km")], 28, 44)
    for x, v in ((110, "1.000"), (1370, f"{rho:.3f}")):
        segs(cv, x, 962, [("s₁", GOLD), (" ÷ 2", INK), ("s₂", PK), (" = " + v, YL)], 28, b)
    segs(cv, 350, 962, [("  K = 0", YL)], 28, b)
    rr = ramp(t, tm['readR'])
    cv.text(1660, 918, f"R = {1 / sk:,.0f} km", 22, YL, a=rr)
    cv.text(1660, 962, f"K = {1e8 * sk * sk:.2f}×10⁻⁸ /km²", 22, YL, a=rr)
    c, c2, c3 = ramp(t, tm['card']), ramp(t, tm['rform']), ramp(t, tm['kflat'])
    cv.rrect(470, 780, 860, 215, 12, PAN, c * 0.95)
    segs(cv, 900 - 300, 825, [("arc on a sphere = angle × R × sin(", INK), ("p", CY), (" ÷ R)", INK), ("    flat: angle × ", DIM), ("p", CY)], 22, c, "DejaVu Sans")
    segs(cv, 900 - 230, 873, [("R = ", INK), ("p", CY), (" ÷ [ 2 × arccos(", INK), ("s₁", GOLD), (" ÷ 2", INK), ("s₂", PK), (") ]", INK)], 28, c2, "DejaVu Sans")
    cv.text(900, 918, "only measured lengths go in", 24, DIM, "DejaVu Sans", "c", c2)
    segs(cv, 900 - 330, 962, [("K = 1/R²     ", INK), ("flat: ", DIM), ("s₁", GOLD), (" = 2", DIM), ("s₂", PK), (", arccos 1 = 0: no finite R, K = 0", DIM)], 24, c3, "DejaVu Sans")
    foot(cv, "Each arc walked at a fixed distance from the starting point, as with a chain swung around it. Sample lengths generated on a 6,371 km sphere.", ramp(t, tm['foot']))

def s_terms(cv, t, T):
    cv.clear(); head(cv, t, "TERMS USED IN THIS VIDEO", "so the words mean one thing each")
    for i, (k, v) in enumerate(TERMS):
        col, row = i % 2, i // 2
        x, y = 80 + col * 900, 200 + row * 200
        a = ramp(t, 0.6 + i * 1.1)
        card(cv, x, y, 860, 180, a, PK if i in (2, 4, 5) else CY if i in (6, 7) else GOLD if i == 3 else EDGE)
        cv.text(x + 30, y + 54, k.upper(), 38, INK, BEBAS, a=a)
        para(cv, x + 30, y + 96, v, 24, DIM if i != 3 else INK, a, 64)

def s_gauss(cv, t, T):
    cv.clear(); head(cv, t, "GAUSS DREW THIS LINE IN 1827", "his own summary of the Disquisitiones")
    img(cv, "gauss_p48", 520, 600, 860, 860, ramp(t, 0.5))
    a = ramp(t, 2.0)
    card(cv, 1000, 190, 860, 760, a, PK)
    para(cv, 1040, 250, "\"…two essentially different relations must be distinguished, namely, on the one hand, those that presuppose a definite form of the surface in space; on the other hand, those that are independent of the various forms which the surface may assume.\"", 28, INK, a, 52)
    para(cv, 1040, 570, "\"…the consideration of figures constructed upon the surface, their angles, their areas and their integral curvatures, the joining of the points by means of shortest lines, and the like, also belong to this case.\"", 28, PK, ramp(t, 5.0), 52)
    cv.text(1040, 900, "Angles and areas on the surface: independent of the form.", 26, YL, a=ramp(t, 8.0))
    foot(cv, GAUSS + " p. 48 (Gauss's Abstract).", ramp(t, 1))

def s_gauss13(cv, t, T):
    cv.clear(); head(cv, t, "BENDING WITHOUT STRETCHING", "Art. 13: the curvature cannot be bent away")
    img(cv, "gauss_p21", 520, 600, 860, 860, ramp(t, 0.5))
    a = ramp(t, 1.8)
    card(cv, 1000, 190, 860, 400, a, PK)
    para(cv, 1040, 250, "\"…a plane surface and a surface developable on a plane, e.g., cylindrical surfaces, conical surfaces, etc., are to be regarded as essentially identical.\"", 28, INK, a, 52)
    b = ramp(t, 4.5)
    card(cv, 1000, 620, 860, 330, b, CY)
    para(cv, 1040, 680, "Roll a flat sheet into a cylinder. Along the curl it drops away from a straight sight line, as a sphere does. Triangles drawn on it still sum to 180°.", 28, INK, b, 52)
    cv.text(1040, 900, "Drop sees the bending. The angle sum sees the curvature.", 26, YL, a=ramp(t, 8.0))
    foot(cv, GAUSS + " pp. 20–21, Arts. 12–13.", ramp(t, 1))

def s_plate(cv, t, T):
    cv.clear(); head(cv, t, "THE INSTRUMENT", "Plate II: Brunner's reiterating azimuth circle")
    img(cv, "pl2_circle", W / 2, 590, 1500, 860, ramp(t, 0.4))
    foot(cv, BOOK + " Plate II.", ramp(t, 1))

def _light(cv, x, y, r, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, 1, 0.99, 0.91, a); g.add_color_stop_rgba(0.35, 1, 0.91, 0.66, a); g.add_color_stop_rgba(1, 1, 0.86, 0.59, 0)
    cv.c.new_sub_path(); cv.c.arc(x, y, r, 0, 2 * math.pi); cv.c.set_source(g); cv.c.fill()

def _field(cv, x, y, w, h, a):
    cv.rrect(x, y, w, h, 10, (27, 36, 51), a)

def _lens(cv, cx, cy, r, a, draw):
    c = cv.c; c.save(); c.new_sub_path(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip()
    cv.rrect(cx - r, cy - r, 2 * r, 2 * r, 0, (27, 36, 51), a); draw(); c.restore()
    cv.circle(cx, cy, r, YL, a, False, 3)

def s_steps(cv, t, T):
    cv.clear(); head(cv, t, "ONE DIRECTION, STEP BY STEP", "at night the field is lit and the wires show black; the light is a point")
    cxs = [330, 960, 1590]; WB = (0, 0, 0); LY = 470; SQ = 180
    for i, (cx, ttl) in enumerate(zip(cxs, ["1 · light in the field, beside the wire", "2 · turn the eyepiece drum: the wire splits the light", "3 · turn each microscope drum onto a mark"])):
        a = ramp(t, 0.6 + [0, 2.2, 9.0][i])
        if i < 2: _field(cv, cx - 280, 190, 560, 560, a)
        cv.text(cx, 790, ttl, 26, YL, anchor="c", a=a)
    a = ramp(t, 0.6); x0 = cxs[0]; LX0 = x0 + SQ / 2 + 34
    _light(cv, LX0, LY, 18, a)
    for dx in (-SQ / 2, SQ / 2): cv.line([(x0 + dx, 200), (x0 + dx, 740)], WB, a, 3)
    for dy in (-SQ / 2, SQ / 2): cv.line([(x0 - 270, LY + dy), (x0 + 270, LY + dy)], WB, a, 3)
    cv.text(x0, 720, "light 5.5″ right of the wire", 22, INK, MONO, "c", a)
    a = ramp(t, 2.8); x1 = cxs[1]; u = ease(min(max((t - 3.4) / 3.0, 0), 1)); s = 34 * u
    LX1 = x1 + SQ / 2 + 34
    _light(cv, LX1, LY, 18, a)
    for dx in (-SQ / 2, SQ / 2):
        cv.line([(x1 + dx, 200), (x1 + dx, 740)], DIM, a * 0.6, 1.5, dash=[6, 6])
        cv.line([(x1 + dx + s, 200), (x1 + dx + s, 740)], WB, a, 3)
    for dy in (-SQ / 2, SQ / 2): cv.line([(x1 - 270, LY + dy), (x1 + 270, LY + dy)], WB, a, 3)
    al = ramp(t, 3.4)
    def mag():
        k = 5; _light(cv, x1 + 150 + (LX1 - (x1 + SQ / 2 + s)) * 3, 290, 80, al)
        cv.c.rectangle(x1 + 150 - 7, 190, 14, 200); cv.c.set_source_rgba(0, 0, 0, al); cv.c.fill()
    _lens(cv, x1 + 150, 290, 90, al, mag)
    done = ramp(t, 6.6)
    cv.text(x1 + 150, 405, "equal halves either side" if u > 0.98 else "magnified", 20, YL if u > 0.98 else DIM, anchor="c", a=al)
    cv.text(x1, 720, f"eyepiece drum: {u * 3.24:4.2f} parts × 1.707″ = {u * 5.53:4.2f}″", 22, CY, MONO, "c", a)
    cv.text(x1 - 260, 640, "repeat 6, 8 or 10 times; take the mean", 20, INK, a=done)
    a = ramp(t, 9.6); x2 = cxs[2]
    cv.rrect(x2 - 270, 200, 540, 540, 6, (217, 221, 226), a)
    for k, dx in enumerate((-180, 0, 180)):
        cv.line([(x2 + dx, 250), (x2 + dx, 600 if k != 1 else 640)], (17, 17, 17), a, 4)
        cv.text(x2 + dx, 680, f"{78.4 + k * 0.1:.2f} g", 24, (17, 17, 17), anchor="c", a=a)
    v = ease(min(max((t - 10.4) / 2.6, 0), 1)); IDX = -56; wx = IDX + (-180 - IDX) * v
    cv.line([(x2 + IDX, 220), (x2 + IDX, 720)], (200, 30, 30), a * 0.5, 1.5, dash=[5, 5])
    for dx in (-7, 7): cv.line([(x2 + wx + dx, 220), (x2 + wx + dx, 720)], (200, 30, 30), a, 2.5)
    parts = 250 * (IDX + 180) / 180 * v
    cv.text(x2, 725, f"microscope drum: {parts:5.1f} parts × 4 cc", 22, (0, 120, 90), MONO, "c", a)
    cv.text(x2 + IDX + 8, 236, "index", 18, (150, 30, 30), a=a * (1 - v * 0.5))
    rows(cv, t, 160, 880, [(13.6, INK, "Mark 78.40 g + 172.2 × 0.0004 g = 78.46888 g on this microscope. The four are averaged."),
                           (15.2, YL, "Circle reading + eyepiece drum = the full direction to the light.")], 28, 52)
    foot(cv, BOOK + " pp. 4–9. Values are an example; cc = centesimal second.", ramp(t, 1))

def s_sum(cv, t, T):
    cv.clear(); head(cv, t, "CIRCLE + DRUM = FULL DIRECTION", "two micrometers, added: one reads the circle, one reads the light")
    a = ramp(t, 0.5); card(cv, 90, 190, 520, 420, a, CY)
    cv.text(130, 250, "CIRCLE READING", 40, CY, BEBAS, a=a)
    rows(cv, t, 130, 310, [(0.9, INK, "A   78.46888 g"), (1.2, INK, "B   178.46902 g"), (1.5, INK, "C   278.46875 g"), (1.8, INK, "D   378.46895 g")], 28, 46)
    cv.text(130, 520, "mean  78.46890 g", 32, CY, MONO, a=ramp(t, 2.4))
    cv.text(130, 570, "each = mark + microscope drum", 22, DIM, a=ramp(t, 2.4))
    cv.text(660, 420, "+", 90, YL, BEBAS, "c", ramp(t, 3.2))
    b = ramp(t, 3.4); card(cv, 710, 190, 520, 420, b, YL)
    cv.text(750, 250, "EYEPIECE DRUM", 40, YL, BEBAS, a=b)
    rows(cv, t, 750, 310, [(3.8, INK, "mean of 8 pointings"), (4.2, INK, "3.24 parts × 1.707″"), (4.6, INK, "= 5.53″ = 0.00171 g")], 28, 46)
    cv.text(750, 520, "+0.00171 g", 32, YL, MONO, a=ramp(t, 5.0))
    cv.text(750, 570, "where the wire split the light", 22, DIM, a=ramp(t, 5.0))
    cv.text(1280, 420, "=", 90, YL, BEBAS, "c", ramp(t, 5.8))
    c = ramp(t, 6.0); card(cv, 1330, 190, 500, 420, c, PK)
    cv.text(1370, 250, "FULL DIRECTION", 40, PK, BEBAS, a=c)
    cv.text(1370, 340, "78.47061 g", 44, INK, MONO, a=ramp(t, 6.4))
    cv.text(1370, 400, "= 70° 37′ 24.8″", 34, INK, MONO, a=ramp(t, 6.8))
    cv.text(1370, 470, "plus small corrections:", 22, DIM, a=ramp(t, 7.2))
    cv.text(1370, 505, "level tilt i cot Z, collimation C", 22, DIM, a=ramp(t, 7.2))
    rows(cv, t, 110, 720, [(8.6, INK, "Do the same on the next light. Their difference is the horizontal angle at this station:"),
                           (9.8, CY, "     angle = direction to light 2 − direction to light 1"),
                           (11.2, INK, "The circle's zero is arbitrary and cancels. Every angle is read in this station's own level plane."),
                           (12.6, YL, "Three stations, three angles, one triangle: the sum is 180° + ε.")], 30, 62)
    foot(cv, "Ibáñez & Perrier (1886), pp. 4–9: L = L′ + i cot Z ± 2K(V − V₀) + C. Values are an example.", ramp(t, 1))

def s_plumb(cv, t, T):
    cv.clear(); head(cv, t, "EACH STATION HAS ITS OWN LEVEL", "the plumb line fixes the horizontal plane at that station only")
    import math as m
    cx, cy, R = 700, 1500, 1150
    a = ramp(t, 0.5)
    c = cv.c; c.new_sub_path(); c.arc(cx, cy, R, m.radians(-130), m.radians(-50)); c.set_source_rgba(0.35, 0.45, 0.4, a); c.set_line_width(4); c.stroke()
    for i, ang in enumerate((-112, -90, -68)):
        th = m.radians(ang); px, py = cx + R * m.cos(th), cy + R * m.sin(th)
        ux, uy = m.cos(th), m.sin(th)
        ai = ramp(t, 1.0 + i * 0.8)
        cv.line([(px, py), (px + ux * 160, py + uy * 160)], (138, 180, 248), ai, 3)
        cv.line([(px - uy * 170, py + ux * 170), (px + uy * 170, py - ux * 170)], PK, ai, 4)
        cv.circle(px, py, 9, INK, ai, True)
        cv.line([(px, py), (px - ux * 230, py - uy * 230)], (138, 180, 248), ai * 0.35, 1.5, dash=[5, 7])
    cv.text(cx, 1000, "plumb lines meet at the centre", 24, (138, 180, 248), anchor="c", a=ramp(t, 3.4))
    b = ramp(t, 3.0)
    card(cv, 1180, 200, 680, 700, b, PK)
    for i, s in enumerate(["Every station is levelled to its own plumb line.",
                           "Its circle lies in its own level plane (magenta).",
                           "On a sphere each level plane is tilted against the others.",
                           "Each horizontal angle is read in its own tilted plane, so the three of them do not belong to one flat triangle.",
                           "Their sum is 180° + area ÷ R².",
                           "On a plane every plumb line is parallel: one level plane, sum 180°."]):
        para(cv, 1220, 255 + i * 112 + (30 if i > 3 else 0), s, 26, INK if i < 5 else CY, ramp(t, 3.0 + i * 1.3), 44)
    foot(cv, "Tilt of the level planes drawn far larger than real; 1879 stations differ by up to 2.4°.", ramp(t, 1))

def s_chords(cv, t, T):
    cv.clear(); head(cv, t, "\"THEY ONLY MEASURE CHORDS\"", "a recent GeoGebra video, and what it actually measured")
    a = ramp(t, 0.6)
    card(cv, 80, 190, 860, 720, a, GOLD)
    cv.text(120, 255, "WHAT THE VIDEO MEASURED", 48, GOLD, BEBAS, a=a)
    for i, s in enumerate(["GeoGebra's Angle(C, E, D) in 3D: the angle in the plane through the three points.",
                           "Any three points define one plane, so those angles always sum to 180°, on a sphere, above it or anywhere.",
                           "Equilateral test, 60° sides: 60° + 60° + 60° = 180.000°.",
                           "That is the triangle of chords. No levelled instrument reads it."]):
        para(cv, 120, 320 + i * 135, s, 28, INK, ramp(t, 0.8 + i * 1.2), 52)
    b = ramp(t, 6.0)
    card(cv, 980, 190, 860, 720, b, PK)
    cv.text(1020, 255, "WHAT THE AZIMUTH CIRCLE MEASURES", 44, PK, BEBAS, a=b)
    for i, s in enumerate(["The angle between two vertical planes, each through that station's own plumb line.",
                           "Same equilateral triangle: 70.529° at each corner, 211.586° in all.",
                           "Excess 31.586° = area ÷ R², the same from the side lengths alone (L'Huilier).",
                           "Legendre then subtracts ε ÷ 3 from each measured angle to solve the sides. Nothing is added."]):
        para(cv, 1020, 320 + i * 135, s, 28, INK, ramp(t, 6.2 + i * 1.3), 52)
    cv.text(W / 2, 980, "The excess is in the readings before any calculation: 1879's observed angles sum to 180° + ε, closing within 2″.", 28, YL, anchor="c", a=ramp(t, 12.0))
    foot(cv, "Ibáñez & Perrier (1886), pp. 86–88, 274. Values from the spherical-excess sim.", ramp(t, 1))

def s_tplanes(cv, t, T):
    cv.clear()
    f = D / "cap" / "tplanes_raw" / f"f{min(int(t * FPS), 449):05d}.png"
    bg = cairo.ImageSurface.create_from_png(str(f)); cv.c.set_source_surface(bg, 0, 0); cv.c.paint()
    head(cv, t, "THREE STATIONS, THREE LEVEL PLANES", "each azimuth circle is levelled to its own station's plumb line")
    for (ts, col, txt, y) in ((1.2, INK, "Each station's plumb line points to the centre.", 230),
                              (3.2, CY, "Levelling the circle makes its horizontal plane square to that plumb line: the tangent plane at that station.", 360),
                              (7.6, INK, "No two of the three planes are parallel. Each pair meets in a line, and all three lines meet in one point above the triangle.", 540),
                              (10.6, YL, "Each horizontal angle is read in its own station's plane. The three angles are not in one plane, and they sum to 180° + area ÷ R².", 740)):
        para(cv, 80, y, txt, 30, col, ramp(t, ts), 36)
    foot(cv, "Curvature drawn far larger than real; the plumb lines of the 1879 stations differ by up to 2.4°.", ramp(t, 1))

def s_theta(cv, t, T):
    cv.clear()
    f = D / "cap" / "theta_raw" / f"f{min(int(t * FPS), 539):05d}.png"
    if f.exists():
        bg = cairo.ImageSurface.create_from_png(str(f)); cv.c.set_source_surface(bg, 0, 0); cv.c.paint()
    head(cv, t, "THE ANGLE BETWEEN TWO PLUMB LINES", "M'Sabiha and Tetica: ground distance against sky angle")
    items = ((0.8, INK, "225.712 km apart on the ground: triangulated from the measured base (p. 92)."),
             (3.4, CY, "Each station levels its own circle: its level plane is square to its own plumb line."),
             (5.2, INK, "Each plumb line points to its own zenith among the stars. Latitudes from the stars (pp. 258, 269), longitude difference from light-signal transits (p. 241)."),
             (9.0, YL, "Angle between the plumb lines: cos θ = sin φ₁ sin φ₂ + cos φ₁ cos φ₂ cos Δλ, θ = 2.028935°"),
             (11.2, CY, "The two level planes tilt toward each other by the same θ."),
             (13.8, YL, "225.712 km ÷ 2.028935° = 111.247 km per degree.  R = s ÷ θ = 6,374 km."))
    cv.c.set_source_rgba(0.04, 0.05, 0.07, 0.72); cv.c.rectangle(0, 0, 620, H); cv.c.fill()
    head(cv, t, "THE ANGLE BETWEEN TWO PLUMB LINES", "M'Sabiha and Tetica: ground distance against sky angle")
    y = 190
    for ts, col, txt in items:
        a = ramp(t, ts); n = len(wrap(txt, 38))
        if a > 0: para(cv, 60, y, txt, 27, col, a, 38)
        y += n * 27 * 1.35 + 26
    foot(cv, "θ drawn ×20. Ibáñez & Perrier (1886), pp. 92, 241, 258, 269.", ramp(t, 1))

REF = dict(R=6371000.0, h1=1137.0, h2=3481.0, d=269927.0, P=850.0, T=290.0)   # Filhaoussen, Mulhacén (pp. iii-iv, 92)
def refr_k(t):
    seq = [(0, 0.0), (2.0, 0.0), (4.0, 0.13), (5.5, 0.13), (7.0, 0.1674), (9.0, 0.1674), (11.0, -0.83), (24.0, -0.83), (26.0, 0.1674)]
    for (a, ka), (b, kb) in zip(seq, seq[1:]):
        if t <= b: return ka + (kb - ka) * ease(min(max((t - a) / max(b - a, 1e-6), 0), 1))
    return seq[-1][1]
def s_refr(cv, t, T):
    import math as _m
    cv.clear(); head(cv, t, "REFRACTION ON THE LONGEST LINE", "the light on the far summit seen from the near one, 269.9 km across the sea, at night")
    R, h1, h2, d = REF["R"], REF["h1"], REF["h2"], REF["d"]; g = d / (2 * R)
    k = refr_k(t); flat = ease(min(max((t - 12.0) / 1.5, 0), 1)) * (1 - ease(min(max((t - 24.0) / 1.5, 0), 1)))
    x0, x1, base, VE = 110, 1810, 640, 20
    sx = (x1 - x0) / d; sy = sx * VE
    bul = lambda x: x * (d - x) / (2 * R)
    lin = lambda x: h1 * (1 - x / d) + h2 * x / d
    X = lambda x: x0 + x * sx; Y = lambda h: base - h * sy
    xs = [d * i / 300 for i in range(301)]
    sea = [bul(x) * (1 - flat) for x in xs]
    ray = [lin(x) + k * bul(x) for x in xs]
    # sea
    cv.c.set_source_rgba(0.10, 0.25, 0.42, 0.9); cv.c.move_to(X(0), Y(-800))
    for x, h in zip(xs, sea): cv.c.line_to(X(x), Y(h))
    cv.c.line_to(X(d), Y(-800)); cv.c.close_path(); cv.c.fill()
    cv.line([(X(x), Y(h)) for x, h in zip(xs, sea)], CY, 1, 2)
    # peaks
    for xp, hp, side in ((0, h1, 1), (d, h2, -1)):
        hb = bul(xp) * (1 - flat)
        cv.c.set_source_rgba(0.35, 0.3, 0.25, 1); cv.c.move_to(X(xp), Y(hp)); cv.c.line_to(X(xp + side * 9000), Y(hb)); cv.c.line_to(X(xp), Y(hb)); cv.c.close_path(); cv.c.fill()
    # straight sight line, then the refracted ray
    cv.line([(X(0), Y(h1)), (X(d), Y(h2))], DIM, 0.6, 1)
    clr = [r - s_ for r, s_ in zip(ray, sea)]; i_m = min(range(len(clr)), key=lambda i: clr[i])
    under = [i for i in range(len(clr)) if clr[i] < 0]
    cv.line([(X(x), Y(h)) for x, h in zip(xs, ray)], YL, 1, 3)
    if under:
        cv.c.new_path(); cv.c.set_source_rgba(1, 0.3, 0.3, 1); cv.c.arc(X(xs[under[0]]), Y(sea[under[0]]), 9, 0, 7); cv.c.fill()
    cv.c.new_path(); cv.c.set_source_rgba(1, 1, 1, 1); cv.c.arc(X(0), Y(h1), 6, 0, 7); cv.c.fill(); cv.c.new_path(); cv.c.arc(X(d), Y(h2), 9, 0, 7); cv.c.fill()
    cv.text(X(0) + 12, Y(h1) - 14, "observer, 1,137 m", 22, INK); cv.text(X(d) - 260, Y(h2) - 16, "arc light, 3,481 m", 22, INK, anchor="l")
    cv.text(x0, 170, ("FLAT SURFACE" if flat > 0.5 else "GLOBE, R = 6,371 km") + "    heights drawn ×20", 26, PK if flat > 0.5 else CY, BEBAS)
    # readouts
    e1 = _m.degrees(_m.atan((h2 - h1) / d) - (1 - k) * g * (1 - flat) + k * g * flat) * 60
    lapse = (k * REF["T"] ** 2 / (503 * REF["P"]) - 0.0343) * 1000
    cyy = 760
    card(cv, 60, cyy - 50, 880, 300, 1, YL)
    cv.text(100, cyy, f"k = {k:+.3f}", 40, YL, BEBAS)
    cmin = clr[i_m]
    cv.text(100, cyy + 52, f"lowest point of the ray above the sea: {cmin:,.0f} m, {xs[i_m] / 1000:.0f} km out" if cmin >= 0 else f"ray runs into the sea {xs[under[0]] / 1000:.0f} km out", 26, INK if cmin >= 0 else RD)
    ea = abs(e1) * 60; cv.text(100, cyy + 96, f"light seen at {'−' if e1 < 0 else '+'}{int(ea // 60)}′ {ea % 60:02.0f}″ below level" .replace(" below level", " below level" if e1 < 0 else " above level").replace("−", "", 1) if True else "", 26, INK)
    cv.text(600, cyy + 96, "measured: 30′ 47″ below", 24, CY)
    ok = k >= 0.10
    cv.text(100, cyy + 140, f"air temperature change needed: {lapse:+.0f} °C per km of height", 26, INK if ok else RD)
    cv.text(100, cyy + 184, "normal night air" if ok else ("steeper than 34 °C/km: denser air on top, it overturns" if k < 0 else "steeper than dry air allows: it overturns"), 24, CY if ok else RD)
    # slider
    sx0, sx1, sy0 = 1000, 1820, 760
    cv.line([(sx0, sy0), (sx1, sy0)], DIM, 1, 3)
    K = lambda v: sx0 + (v + 1) / 2 * (sx1 - sx0)
    for v, lab in ((-0.83, "−0.83"), (0, "0"), (0.13, "0.13"), (0.17, "0.17")):
        cv.line([(K(v), sy0 - 12), (K(v), sy0 + 12)], DIM, 1, 2); cv.text(K(v), sy0 + 40 + (22 if v == 0.17 else 0), lab, 20, DIM, anchor="c")
    cv.text(sx0, sy0 - 26, "k = −1", 18, DIM); cv.text(sx1 - 50, sy0 - 26, "k = +1", 18, DIM)
    cv.c.new_path(); cv.c.set_source_rgba(1, 0.77, 0.16, 1); cv.c.arc(K(k), sy0, 11, 0, 7); cv.c.fill()
    a = ramp(t, 17.0)
    if a > 0:
        card(cv, 1000, 840, 820, 210, a, PK)
        para(cv, 1030, 890, "Same measured angle, two readings. Globe: k = 0.15 to 0.18, normal night air. Flat: k = −0.82 to −0.85, which is the globe value minus 1, and needs 196 to 202 °C per km.", 24, INK, a, 62)
    foot(cv, "Heights and distance: Ibáñez & Perrier (1886), pp. iii–iv, 83, 92. Ray, angles and temperature change computed here; air at the ray 850 hPa, 290 K.", ramp(t, 1))

def s_fp_transit(cv, t, T):
    cv.clear(); head(cv, t, "THE TRANSITS, FROM FOUR PEAKS ACROSS THE SEA", "how the two stations timed the same stars and compared clocks with light, covered at 5:41 to 8:49 of the first video")
    for i, (n, cap) in enumerate((("fp_flash", "Clocks compared by light flashes across the sea (pp. 193–241)"),
                                  ("fp_ceti", "β Ceti crossing M'Sabiha, then Tetica; where it is due south (Google Earth)"),
                                  ("fp_parallel", "One turn of the stars, one parallel: 140.25 km × 230.41"))):
        a = ramp(t, 0.5 + i * 1.6); x = 60 + i * 610
        img(cv, n, x + 290, 470, 580, 330, a)
        para(cv, x + 10, 680, cap, 22, YL, a, 46)
    rows(cv, t, 80, 800, [(5.5, INK, "Each station set its sidereal clock by the stars, then the clocks were compared by flashes of light."),
                          (6.5, CY, "The same star crosses M'Sabiha's meridian 6m 14.979s before Tetica's: 1° 33′ 44.7″ of longitude (p. 241)."),
                          (7.5, INK, "Latitudes came from star zenith distances at each station (pp. 258, 269).")], 26, 54)
    foot(cv, "Four Peaks Across the Sea (2026), 5:41–8:49. Ibáñez & Perrier (1886), pp. 193–241, 258, 269. Star field: Stellarium. Imagery: Google Earth.", ramp(t, 1))

def s_scale(cv, t, T):
    cv.clear(); head(cv, t, "LENGTHS COME FROM THE GROUND", "one line measured with bars, the rest by angles")
    steps = [("bvii", "1858 · Madridejos: a 14½ km line measured with a bar apparatus compared with the metric standard", "Ibáñez (1865), p. VII"),
             ("b266_tri", "First triangle: base 14,662.889 m and three measured angles give 7,457.747 m and 7,549.860 m by the law of sines", "Ibáñez (1865), p. 266"),
             ("ferrero_bases", "Arcos (1876) and Cartagena (1879) bases, each enlarged to a first-order side", "Ferrero (1899), p. XXXIV"),
             ("p087_base", "Mulhacén–Tetica = 82,827.196 m, weighted from the three bases by 1/21, 1/15, 1/9", "Ibáñez & Perrier (1886), p. 87")]
    for i, (im, txt, src) in enumerate(steps):
        a = ramp(t, 0.6 + i * 3.2)
        x = 80 + (i % 2) * 900; y = 180 + (i // 2) * 420
        img(cv, im, x + 230, y + 170, 420, 320, a)
        para(cv, x + 470, y + 80, txt, 26, INK, a, 30)
        cv.text(x + 470, y + 330, src, 20, DIM, a=a)
    cv.text(W / 2, 1010, "a ÷ sin A = b ÷ sin B = c ÷ sin C : measured angles carry the measured base to every side", 30, YL, anchor="c", a=ramp(t, 13.5))

def s_leg_intro(cv, t, T):
    cv.clear(); head(cv, t, "ADRIEN-MARIE LEGENDRE, 1752–1833", "the theorem every triangulation used to turn measured angles into distances")
    img(cv, "leg_boilly", 250, 500, 360, 560, ramp(t, 0.4))
    cv.text(250, 815, "Watercolour by J.-L. Boilly, 1820", 19, DIM, anchor="c", a=ramp(t, 0.6))
    cv.text(250, 840, "(Institut de France)", 19, DIM, anchor="c", a=ramp(t, 0.6))
    img(cv, "leg_arms", 650, 480, 360, 520, ramp(t, 1.2), frame=False)
    cv.text(650, 790, "His arms as Knight of the Empire:", 19, DIM, anchor="c", a=ramp(t, 1.4))
    cv.text(650, 815, "a globe measured with compasses,", 19, DIM, anchor="c", a=ramp(t, 1.4))
    cv.text(650, 840, "a lighthouse on a rock in the sea", 19, DIM, anchor="c", a=ramp(t, 1.4))
    img(cv, "leg_note", 1360, 420, 960, 270, ramp(t, 2.4))
    a = ramp(t, 3.4)
    card(cv, 880, 610, 980, 300, a, YL)
    para(cv, 920, 668, "Legendre, Trigonometry, Appendix § V: \"The very slightly curved spherical triangle, whose angles are A, B, C and whose sides are a, b, c, always corresponds to a rectilinear triangle, whose sides a, b, c are of the same lengths, and whose opposite angles are A − e/3, B − e/3, C − e/3.\"", 25, INK, a, 68)
    foot(cv, "Legendre (1787), Mémoires de l'Académie Royale de Paris, p. 358, as cited and quoted in Gauss (1902), notes, p. 77. Arms: Gretaz, Wikimedia Commons, CC BY-SA 3.0. Portrait: public domain.", ramp(t, 1))

def s_leg_how(cv, t, T):
    cv.clear(); head(cv, t, "LEGENDRE'S REDUCTION: FROM ANGLES TO DISTANCES", "take a third of the excess off each angle, then solve with ordinary plane trigonometry")
    img(cv, "b92_t1", 470, 330, 820, 300, ramp(t, 0.4))
    cv.text(470, 500, "p. 92: spherical angles, plane angles and sides of the first triangle", 19, DIM, anchor="c", a=ramp(t, 0.6))
    img(cv, "leg_abs49", 470, 700, 820, 260, ramp(t, 1.2))
    cv.text(470, 850, "Gauss, Abstract, p. 49", 19, DIM, anchor="c", a=ramp(t, 1.4))
    a = ramp(t, 2.0)
    card(cv, 930, 175, 930, 820, a, CY)
    cv.text(970, 233, "FILHAOUSSEN · TETICA · MULHACÉN", 36, CY, BEBAS, a=a)
    rows(cv, t, 970, 290, [(2.4, INK, "Measured angles (spherical):"),
                           (2.8, INK, "   17° 52′ 27.101″   89° 39′ 16.140″   72° 29′ 10.924″"),
                           (3.4, INK, "Sum 180° 0′ 54.165″, so the excess ε = 54.165″"),
                           (4.4, YL, "1. Take ε ÷ 3 = 18.055″ off each angle:"),
                           (5.0, YL, "   17° 52′ 09.046″   89° 38′ 58.085″   72° 28′ 52.869″"),
                           (5.6, DIM, "   these add to exactly 180°"),
                           (6.6, YL, "2. Plane law of sines from the base side 82,827.20 m:"),
                           (7.4, CY, "   Filhaoussen–Mulhacén = 82,827.20 × sin 89° 38′ 58.085″"),
                           (7.8, CY, "      ÷ sin 17° 52′ 09.046″ = 269,926.94 m"),
                           (8.8, CY, "   Tetica–Filhaoussen = 257,412.29 m"),
                           (9.8, INK, "Printed on p. 92: 269,926.93 m and 257,412.28 m")], 25, 50)
    foot(cv, "Ibáñez & Perrier (1886), p. 92; Gauss (1902), Abstract, p. 49. Sides recomputed here from the printed angles.", ramp(t, 1))

def s_leg_long(cv, t, T):
    cv.clear(); head(cv, t, "THE LONG WAY: STRAIGHT SPHERICAL TRIGONOMETRY", "the same side, Filhaoussen–Mulhacén, without Legendre's reduction")
    a = ramp(t, 0.5)
    card(cv, 60, 175, 820, 560, a, YL)
    cv.text(100, 233, "LEGENDRE", 38, YL, BEBAS, a=a)
    rows(cv, t, 100, 300, [(1.0, INK, "1. ε ÷ 3 = 18.055″"),
                           (1.6, INK, "2. Angles minus 18.055″"),
                           (2.2, INK, "3. a = c × sin T′ ÷ sin F′"),
                           (2.8, YL, "   = 269,926.94 m")], 28, 64)
    b = ramp(t, 3.6)
    card(cv, 920, 175, 940, 760, b, CY)
    cv.text(960, 233, "SPHERE, NO REDUCTION", 38, CY, BEBAS, a=b)
    rows(cv, t, 960, 290, [(4.0, INK, "1. Radius R = 6,370,943 m (mean radius at 36° N)"),
                           (4.6, INK, "2. Base as an angle: c ÷ R = 0.013000776 rad"),
                           (5.2, INK, "3. sin(c ÷ R) = 0.0130004093"),
                           (5.8, INK, "4. sin T = sin 89° 39′ 16.140″ = 0.9999818172"),
                           (6.4, INK, "5. sin F = sin 17° 52′ 27.101″ = 0.3069280008"),
                           (7.0, INK, "6. sin(a ÷ R) = (3) × (4) ÷ (5) = 0.0423557737"),
                           (7.6, INK, "7. a ÷ R = arcsin(6) = 0.0423684484 rad"),
                           (8.2, INK, "8. a = R × (7)"),
                           (8.8, CY, "   = 269,926.97 m"),
                           (9.6, DIM, "Ten-figure sines and an arcsine, for every side")], 25, 58)
    c = ramp(t, 10.6)
    card(cv, 60, 770, 820, 230, c, PK)
    rows(cv, t, 100, 830, [(10.8, YL, "Same side to 3 cm in 270 km."),
                           (11.6, AM, "No reduction at all (measured angles, plane sines):"),
                           (12.2, AM, "269,853.82 m, 73 m short.")], 26, 52)
    foot(cv, "Computed here from the p. 92 angles of Ibáñez & Perrier (1886). R: Bessel 1841, mean radius at the quadrilateral's latitude.", ramp(t, 1))

def s_leg_notflat(cv, t, T):
    cv.clear(); head(cv, t, "THE REDUCED TRIANGLES DO NOT MAKE A FLAT MAP", "each triangle gets its own plane triangle with the sphere's sides; they cannot be laid down together")
    img(cv, "leg_art27", 470, 330, 820, 170, ramp(t, 0.4))
    cv.text(470, 440, "Gauss, Disquisitiones, Art. 27, p. 42", 19, DIM, anchor="c", a=ramp(t, 0.6))
    a = ramp(t, 1.2)
    card(cv, 930, 175, 930, 470, a, CY)
    cv.text(970, 233, "AT MULHACÉN, THREE TRIANGLES MEET", 36, CY, BEBAS, a=a)
    rows(cv, t, 970, 290, [(1.6, INK, "Tetica to Filhaoussen should equal"),
                           (1.6, INK, "Tetica to M'Sabiha + M'Sabiha to Filhaoussen"),
                           (2.8, CY, "Spherical angles:  72° 29′ 10.924″ = 50° 00′ 25.050″ + 22° 28′ 45.874″"),
                           (3.6, CY, "   exact, 0.000″ apart"),
                           (4.8, AM, "Reduced plane angles:  72° 28′ 52.869″ against"),
                           (5.2, AM, "   50° 00′ 10.551″ + 22° 28′ 22.293″ = 72° 28′ 32.844″"),
                           (6.0, AM, "   20.0″ apart")], 24, 46)
    b = ramp(t, 7.4)
    card(cv, 60, 680, 1800, 320, b, YL)
    rows(cv, t, 100, 740, [(7.6, INK, "Legendre's plane triangle keeps the sphere's side lengths and changes the angles. It is a way to compute sides,"),
                           (8.4, INK, "triangle by triangle, on a sphere. Put the reduced triangles together and they will not close at the stations."),
                           (9.6, YL, "One flat network through these stations needs different angles and different sides:"),
                           (10.2, YL, "the changes shown in \"What a flat surface would need\", up to 32″ per angle and 9.8 m across the sea.")], 26, 56)
    foot(cv, "Ibáñez & Perrier (1886), p. 92; Gauss (1902), Art. 27, p. 42. Station sums computed here.", ramp(t, 1))

def s_area(cv, t, T):
    cv.clear(); head(cv, t, "EXCESS AGAINST AREA", "the intrinsic test, from angles and ground lengths only")
    hdr = ["Triangle", "Excess (p. 88)", "Closure"]
    data = [("Filhaoussen · Tetica · Mulhacén", "54.165″", "+0.261″"), ("M'Sabiha · Mulhacén · Filhaoussen", "70.744″", "−0.714″"),
            ("M'Sabiha · Tetica · Mulhacén", "43.498″", "+1.926″"), ("Filhaoussen · M'Sabiha · Tetica", "60.076″", "+0.952″")]
    xs = [120, 900, 1250]
    for j, h in enumerate(hdr):
        cv.text(xs[j], 230, h.upper(), 30, DIM, BEBAS, a=ramp(t, 0.5))
    for i, r in enumerate(data):
        a = ramp(t, 0.9 + i * 0.6)
        for j, v in enumerate(r):
            cv.text(xs[j], 300 + i * 62, v, 32, INK if j == 0 else CY, MONO if j else SANS, a=a)
    rows(cv, t, 120, 620, [(4.0, CY, "Quadrilateral corner angles before adjustment: 360° + 115.45″  (p. 88)"),
                           (5.5, AM, "Area of the figure: 22,479 km² (8,679 sq mi)"),
                           (7.0, AM, "R² = area ÷ excess = 22,479 km² ÷ 0.0005597 rad, so R = 6,337 km"),
                           (9.0, INK, "A plane predicts 0″ of excess for any triangle, any size."),
                           (10.5, YL, "Measured inside the surface: level circles at the stations, and a base measured on the ground.")], 32, 64)
    foot(cv, "Ibáñez & Perrier (1886), pp. 88, 274. Area computed with Legendre's theorem.", ramp(t, 1))

WK = "Gauss, C. F. (1903). Werke, Band IX: Geodäsie (L. Krüger, Ed.). Göttingen: Königliche Gesellschaft der Wissenschaften."

def s_plane(cv, t, T):
    cv.clear(); head(cv, t, "WHAT A FLAT SURFACE WOULD NEED", "the same measured angles, adjusted until all four triangles close as plane triangles")
    img(cv, "p088_excess", 330, 330, 560, 250, ramp(t, 0.4))
    cv.text(330, 480, "p. 88: excess and closure errors of the four triangles", 20, DIM, anchor="c", a=ramp(t, 0.6))
    a = ramp(t, 1.0)
    card(cv, 660, 175, 1200, 470, a, CY)
    cols = [(700, "TRIANGLE"), (1095, "MEASURED SUM"), (1330, "FLAT NEEDS"), (1610, "GLOBE NEEDS")]
    for x, h in cols: cv.text(x, 230, h, 26, DIM, BEBAS, a=a)
    R = [("Filhaoussen · Tetica · Mulhacén", "180° 0′ 54.4″", "−18.0  −3.9  −32.5", "−0.1  0.0  −0.2"),
         ("M'Sabiha · Mulhacén · Filhaoussen", "180° 1′ 10.0″", "−15.4  −31.0  −23.6", "+0.5  +0.4  −0.1"),
         ("M'Sabiha · Tetica · Mulhacén", "180° 0′ 45.4″", "−12.5  −31.4  −1.5", "−0.6  −0.7  −0.6"),
         ("Filhaoussen · M'Sabiha · Tetica", "180° 1′ 1.0″", "−5.6  −28.0  −27.5", "−0.1  −0.2  −0.7")]
    for i, (n, m, f, g) in enumerate(R):
        c = ramp(t, 1.6 + i * 0.6); y = 285 + i * 62
        cv.text(700, y, n, 22, INK, a=c); cv.text(1095, y, m, 22, INK, MONO, a=c)
        cv.text(1330, y, f, 22, AM, MONO, a=c * ramp(t, 4.0)); cv.text(1610, y, g, 22, CY, MONO, a=c * ramp(t, 5.0))
    rows(cv, t, 700, 560, [(6.0, INK, "Change to each angle, in seconds of arc.  RMS: flat 21.2″, globe 0.4″."),
                           (7.0, DIM, "The survey's own closure errors were 0.26″ to 1.93″ (p. 88).")], 24, 40)
    b = ramp(t, 8.5)
    card(cv, 60, 680, 1800, 330, b, YL)
    cv.text(100, 738, "THE CHECK ACROSS THE SEA  ·  p. 93", 36, YL, BEBAS, a=b)
    rows(cv, t, 100, 795, [(9.0, INK, "M'Sabiha–Filhaoussen, carried from the Spanish side through the quadrilateral:"),
                           (9.8, CY, "Globe 105,179.35 m       Flat 105,168.76 m"),
                           (10.8, INK, "The same side from the two Algerian bases, Alger and Oran: 105,178.56 m"),
                           (12.0, YL, "The globe misses by 0.79 m.  The flat plane misses by 9.8 m.")], 27, 52)
    img(cv, "jp93", 1600, 850, 400, 300, b)
    foot(cv, "Ibáñez & Perrier (1886), pp. 88, 93. Plane and sphere adjustments of the p. 88 directions computed here, side Mulhacén–Tetica 82,827.20 m (p. 92).", ramp(t, 1))

def s_meridians(cv, t, T):
    cv.clear(); head(cv, t, "THE SKY'S GRID: NORTH AT TWO STATIONS", "M'Sabiha and Tetica each found north from the stars; the transits gave the longitude between them")
    a = ramp(t, 0.4)
    # diagram: two stations, their north arrows, the line between them
    Sx, Sy, Tx, Ty = 540, 820, 280, 420
    cv.line([(Sx, Sy), (Tx, Ty)], INK, a, 3)
    k = ease(min(max((t - 2.0) / 1.5, 0), 1))
    import math as _m
    g = _m.radians(0.928 * 12 * k)   # convergence, exaggerated x12 for the drawing
    for (x, y, rot, lab) in ((Sx, Sy, -g / 2, "M'Sabiha"), (Tx, Ty, g / 2, "Tetica")):
        cv.line([(x, y), (x + 150 * _m.sin(rot), y - 150 * _m.cos(rot))], CY, a, 4)
        cv.text(x + 158 * _m.sin(rot), y - 162 * _m.cos(rot), "N", 28, CY, BEBAS, "c", a)
        cv.circle(x, y, 9, YL, a, True); cv.text(x + 20, y + 40, lab, 26, YL, a=a)
    cv.text(390, 960, "north directions drawn 12× steeper than real", 20, DIM, anchor="c", a=a)
    b = ramp(t, 1.5)
    card(cv, 760, 180, 1100, 440, b, CY)
    cv.text(800, 238, "MEASURED", 36, CY, BEBAS, a=b)
    rows(cv, t, 800, 295, [(1.8, INK, "At M'Sabiha, azimuth of Tetica: 157.8299,87 grades (p. 260)"),
                           (2.4, INK, "At Tetica, azimuth of M'Sabiha: 321° 07′ 08.58″ (p. 95)"),
                           (3.0, INK, "Longitude between them, by transits: 6m 14.979s = 1° 33′ 44.7″ (p. 241)"),
                           (4.2, CY, "The two north directions differ by 55′ 40.6″")], 26, 62)
    c = ramp(t, 5.5)
    card(cv, 760, 650, 1100, 330, c, YL)
    cv.text(800, 708, "WHAT EACH SHAPE PREDICTS", 36, YL, BEBAS, a=c)
    rows(cv, t, 800, 765, [(6.0, CY, "Globe (meridians meet at the poles):   55′ 42.7″, 2.2″ from the measurement"),
                           (7.0, AM, "Flat grid (parallel meridians):   0′"),
                           (7.8, AM, "Flat disc (meridians meet at one centre):   1° 33′ 44.7″")], 26, 58)
    foot(cv, "Ibáñez & Perrier (1886), pp. 95, 241, 260. Converted to degrees and compared here; globe value from the measured latitudes and longitude.", ramp(t, 1))

def s_mer_pages(cv, t, T):
    cv.clear(); head(cv, t, "WHERE THOSE NUMBERS ARE PRINTED", "the astronomical azimuths and the transit longitude, as the 1879 report gives them")
    for i, (n, cap) in enumerate((("jp260", "p. 260: azimuth of Tetica at M'Sabiha"), ("jp95", "p. 95: azimuth of M'Sabiha at Tetica, and the longitude check"), ("jp241", "p. 241: longitude difference from the light-signal transits"))):
        a = ramp(t, 0.5 + i * 0.8); cx = 330 + i * 630
        img(cv, n, cx, 560, 580, 700, a)
        cv.text(cx, 960, cap, 21, YL, anchor="c", a=a)
    foot(cv, "Ibáñez & Perrier (1886), pp. 95, 241, 260.", ramp(t, 1))

def s_latlong(cv, t, T):
    cv.clear(); head(cv, t, "DOES A LATITUDE AND LONGITUDE GRID FIT?", "one line, M'Sabiha to Tetica: its measured length against its measured place in the sky")
    a = ramp(t, 0.5)
    card(cv, 60, 175, 880, 500, a, CY)
    cv.text(100, 233, "MEASURED", 36, CY, BEBAS, a=a)
    rows(cv, t, 100, 290, [(0.9, INK, "Latitude M'Sabiha 35° 39′ 37.05″ (p. 258)"),
                           (1.4, INK, "Latitude Tetica 37° 15′ 11.9″ (p. 269)"),
                           (1.9, INK, "Longitude between them 1° 33′ 44.7″ (p. 241)"),
                           (2.4, INK, "Length by triangulation 225.712 km (p. 92)"),
                           (3.2, CY, "Along the line: 176.85 km north, 140.25 km west"),
                           (3.8, CY, "111.02 km per degree of latitude"),
                           (4.4, CY, "89.77 km per degree of longitude")], 26, 52)
    b = ramp(t, 5.4)
    card(cv, 980, 175, 880, 500, b, YL)
    cv.text(1020, 233, "EAST–WEST ÷ NORTH–SOUTH PER DEGREE", 34, YL, BEBAS, a=b)
    rows(cv, t, 1020, 290, [(5.8, YL, "Measured   0.809"),
                            (6.5, CY, "Globe: cos of the mean latitude   0.804"),
                            (7.1, AM, "Flat grid   1.000"),
                            (7.7, AM, "Flat disc   0.935")], 28, 60)
    c = ramp(t, 9.0)
    card(cv, 60, 705, 1800, 300, c, PK)
    cv.text(100, 763, "THE LENGTH FROM THE SKY ALONE  (111.02 km per degree)", 36, PK, BEBAS, a=c)
    rows(cv, t, 100, 820, [(9.5, CY, "Globe 225.24 km"), (10.2, AM, "Flat grid 247.71 km  (22.0 km too long)"),
                           (10.9, AM, "Flat disc 239.88 km  (14.2 km too long)"), (11.8, YL, "Measured on the ground 225.71 km")], 28, 46)
    foot(cv, "Ibáñez & Perrier (1886), pp. 92, 241, 258, 269. Components, degree lengths and distances computed here from the printed values.", ramp(t, 1))

def s_hanover(cv, t, T):
    cv.clear(); head(cv, t, "WHERE IT STARTED: GAUSS'S HANOVER SURVEY, 1821–1824", "before 1879 there was Gauss himself, measuring triangles across the Kingdom of Hanover")
    img(cv, "h_gauss_jensen", 250, 470, 330, 520, ramp(t, 0.4))
    cv.text(250, 760, "C. F. Gauss, 1840 (portrait by C. A. Jensen)", 18, DIM, anchor="c", a=ramp(t, 0.6))
    img(cv, "h_ix_299", 700, 470, 420, 560, ramp(t, 1.2))
    cv.text(700, 780, "The network as printed, Werke IX p. 299", 18, DIM, anchor="c", a=ramp(t, 1.4))
    img(cv, "h_map", 1130, 470, 380, 560, ramp(t, 2.0))
    cv.text(1130, 780, "Same network on the map; great triangle in blue", 18, DIM, anchor="c", a=ramp(t, 2.2))
    rows(cv, t, 1370, 230, [(2.8, INK, "A chain of triangles along"), (2.8, INK, "the meridian of Göttingen,"), (2.8, INK, "Inselsberg to Hamburg and Jever"),
                            (4.2, CY, "33 main points"), (4.6, CY, "51 observed triangles"),
                            (6.0, INK, "One base sets the scale:"), (6.0, INK, "Schumacher's, in Holstein,"), (6.0, INK, "joined at Hamburg–Hohenhorn,"), (6.0, AM, "26.98 km (p. 48)"),
                            (8.0, INK, "Every other side comes"), (8.0, INK, "from measured angles.")], 26, 46)
    a = ramp(t, 10.0); card(cv, 90, 830, 1740, 170, a, YL)
    para(cv, 130, 880, "Gauss, 1828: \"By the chain of triangles I carried through the Kingdom of Hanover along the meridian of Göttingen in the years 1821 to 1824, the observatories of Göttingen and Altona are joined trigonometrically with the greatest precision.\"", 26, INK, a, 120)
    foot(cv, "Gauss (1903), Werke IX, pp. 48, 299–301, 427–428. Portrait: Jensen (1840), public domain. Map drawn from the printed coordinates.", ramp(t, 1))

def s_helio(cv, t, T):
    cv.clear(); head(cv, t, "HIS TARGETS: SUNLIGHT FROM A MIRROR", "the heliotrope, invented by Gauss for this survey in 1821")
    img(cv, "h_ix_461c", 500, 520, 820, 640, ramp(t, 0.4))
    cv.text(500, 870, "Göttingische gelehrte Anzeigen, 9 August 1821 (Werke IX p. 461)", 18, DIM, anchor="c", a=ramp(t, 0.6))
    a = ramp(t, 1.4); card(cv, 980, 180, 880, 330, a, CY)
    cv.text(1020, 240, "THE HELIOTROPE", 40, CY, BEBAS, a=a)
    para(cv, 1020, 290, "A small plane mirror at the far station sends the Sun's reflection to the observer. The target becomes a point of light. \"Sunlight reflected by only a very small plane mirror must still have enough strength, even at the very greatest distances that can occur in triangulations, to give the finest target.\"", 24, INK, a, 66)
    b = ramp(t, 5.5); card(cv, 980, 540, 880, 220, b, YL)
    para(cv, 1020, 595, "On sunny mornings in flat country the light was a comet-like disc up to a minute across. Toward evening it shrank to a fine star-like point (p. 440). Gauss observed when it was a point.", 24, INK, b, 66)
    foot(cv, "Gauss (1903), Werke IX, pp. 440, 461–462. English translation made for this video.", ramp(t, 1))

def s_gauss28(cv, t, T):
    cv.clear(); head(cv, t, "GAUSS'S GREAT TRIANGLE: HIS MEASURED ANGLES", "Hohehagen · Brocken · Inselsberg, 1821–1823, printed in his Werke")
    sw = ease(min(max((t - 6.5) / 1.2, 0), 1))
    img(cv, "w300_orig", 520, 590, 860, 800, ramp(t, 0.4) * (1 - sw))
    img(cv, "w300_en", 520, 590, 860, 800, ramp(t, 0.4) * sw)
    cv.text(520, 1012, "Original German" if sw < 0.5 else "English remake (same page)", 22, DIM, anchor="c", a=ramp(t, 0.6))
    a = ramp(t, 1.5)
    card(cv, 1010, 180, 850, 470, a, CY)
    cv.text(1050, 240, "MEASURED  ·  p. 300, triangle 4", 40, CY, BEBAS, a=a)
    rows(cv, t, 1050, 305, [(2.0, INK, "Hohehagen    86° 13′ 58.366″"), (2.4, INK, "Brocken         53° 06′ 45.642″"),
                            (2.8, INK, "Inselsberg      40° 39′ 30.165″"), (3.6, CY, "Sum             180° 0′ 14.173″")], 32, 56)
    cv.text(1050, 560, "Excess from the instrument: 14.173″", 30, CY, a=ramp(t, 4.4))
    cv.text(1050, 610, "Each angle: the mean of repeated pointings, reduced to the centre", 22, DIM, a=ramp(t, 4.8))
    b = ramp(t, 8.0)
    card(cv, 1010, 680, 850, 300, b, PK)
    para(cv, 1050, 740, "Gauss, 16 November 1823: \"the angle at Inselsberg was measured by Gerling … combined with the 15 intersections of 1821, which differ from them by less than 1″, they nevertheless give an excellent closure of this great triangle.\"", 25, INK, b, 60)
    foot(cv, "Gauss (1903), Werke IX, pp. 297, 300, 367. English remake made for this video.", ramp(t, 1))

def s_gerling1(cv, t, T):
    cv.clear(); head(cv, t, "A SECOND PRINTED SOURCE: GERLING, 1839", "Gerling measured the Inselsberg corner of the great triangle himself")
    sw = ease(min(max((t - 6.0) / 1.2, 0), 1))
    img(cv, "g46c_orig", 455, 560, 820, 800, ramp(t, 0.4) * (1 - sw))
    img(cv, "g46c_en", 455, 560, 820, 800, ramp(t, 0.4) * sw)
    cv.text(455, 1000, "Original German" if sw < 0.5 else "English remake (same page)", 22, DIM, anchor="c", a=ramp(t, 0.6))
    a = ramp(t, 1.5)
    card(cv, 930, 190, 930, 400, a, CY)
    cv.text(970, 250, "INSELSBERG, MEASURED BY GERLING  ·  p. 46", 38, CY, BEBAS, a=a)
    rows(cv, t, 970, 315, [(2.0, INK, "Angle Hohenhagen to Brocken (directions 5.6)"),
                           (2.6, INK, "Reduced to the centre of the station"),
                           (3.2, CY, "8 repetitions:   40° 39′ 30.063″"),
                           (4.0, INK, "Station correction +0.0813″ gives 40° 39′ 30.144″")], 30, 60)
    b = ramp(t, 8.5); sw2 = ease(min(max((t - 11.0) / 1.2, 0), 1))
    img(cv, "gpvc_orig", 1395, 790, 900, 330, b * (1 - sw2))
    img(cv, "gpvc_en", 1395, 790, 900, 330, b * sw2)
    cv.text(1395, 990, "p. v: Gauss arranged his work so the two met in the great triangle, October 1823", 22, YL, anchor="c", a=b)
    foot(cv, "Gerling, C. L. (1839). Beiträge zur Geographie Kurhessens. Kassel, pp. v, 46. English remake made for this video.", ramp(t, 1))

def s_gerling2(cv, t, T):
    cv.clear(); head(cv, t, "ALL THREE CORNERS, FROM 1839", "the station directions Gauss sent Gerling, and Gerling's own")
    sw = ease(min(max((t - 6.0) / 1.2, 0), 1))
    img(cv, "g68c_orig", 380, 575, 660, 820, ramp(t, 0.4) * (1 - sw))
    img(cv, "g68c_en", 380, 575, 660, 820, ramp(t, 0.4) * sw)
    cv.text(380, 1010, "p. 68, original" if sw < 0.5 else "p. 68, English remake", 22, DIM, anchor="c", a=ramp(t, 0.6))
    a = ramp(t, 1.2)
    card(cv, 760, 180, 1100, 420, a, CY)
    cv.text(800, 238, "DIRECTIONS AS PRINTED  ·  pp. 68–69", 36, CY, BEBAS, a=a)
    rows(cv, t, 800, 295, [(1.6, INK, "Brocken (from Gauss):   Inselsberg 5° 10′ 37.742″   Hohenhagen 58° 17′ 23.373″"),
                           (2.4, INK, "Hohenhagen (from Gauss):   Brocken 238° 17′ 27.097″   Inselsberg 324° 31′ 25.530″"),
                           (3.2, INK, "Inselsberg (Gerling):   Hohenhagen 144° 31′ 29.830″   Brocken 185° 10′ 59.975″"),
                           (4.2, DIM, "Each angle = one direction minus the other, at the same station")], 25, 58)
    b = ramp(t, 5.0)
    card(cv, 760, 630, 1100, 360, b, YL)
    cv.text(800, 688, "CORNER", 26, DIM, BEBAS, a=b); cv.text(1080, 688, "GERLING (1839)", 26, DIM, BEBAS, a=b); cv.text(1420, 688, "WERKE IX p. 300", 26, DIM, BEBAS, a=b)
    R = [("Hohenhagen", "86° 13′ 58.433″", "86° 13′ 58.366″"), ("Brocken", "53° 06′ 45.631″", "53° 06′ 45.642″"), ("Inselsberg", "40° 39′ 30.144″", "40° 39′ 30.165″")]
    for i, (k, g, w) in enumerate(R):
        c = ramp(t, 5.6 + i * 0.5); y = 738 + i * 50
        cv.text(800, y, k, 27, INK, a=c); cv.text(1080, y, g, 27, CY, MONO, a=c); cv.text(1420, y, w, 27, INK, MONO, a=c)
    d = ramp(t, 7.6); cv.line([(800, 900), (1820, 900)], DIM, d * 0.6, 1.5)
    cv.text(800, 940, "Sum", 29, YL, a=d, bold=True); cv.text(1080, 940, "180° 0′ 14.208″", 29, YL, MONO, a=d); cv.text(1420, 940, "180° 0′ 14.173″", 29, YL, MONO, a=d)
    e = ramp(t, 9.5)
    cv.text(760, 1022, "Two printed sources, the same three measured angles within 0.07″: both 14.2″ over 180°.", 25, YL, a=e)
    foot(cv, "Gerling (1839), pp. 46, 68–69; Gauss (1903), Werke IX, p. 300. Angles from the printed directions computed here.", ramp(t, 1))

def s_gauss_cmp(cv, t, T):
    cv.clear(); head(cv, t, "MEASURED AGAINST COMPUTED, SAME TRIANGLE", "the angles give the excess; the ground lengths give the area; the model gives a prediction")
    items = [(0.6, INK, "1 · Sides, carried from the measured Braak base through the chain by the law of sines (p. 314):"),
             (1.4, AM, "      Brocken–Inselsberg 105,974 m   ·   Hohehagen–Inselsberg 84,942 m   ·   Hohehagen–Brocken 69,195 m"),
             (2.6, INK, "2 · Area from two sides and the angle between them:  ½ · b · c · sin A"),
             (3.4, AM, "      ½ × 84,942 m × 69,195 m × sin 86° 13′ 58.7″  =  2,932 km²"),
             (4.8, INK, "3 · Two values of the excess for that one triangle:"),
             (5.6, CY, "      measured (angle sum − 180°): 14.173″, so R² = area ÷ ε gives R = 6,533 km"),
             (6.6, AM, "      computed (area × Earth's curvature, Art. 28): 14.853″, which corresponds to R = 6,381 km"),
             (8.0, INK, "4 · Difference: −0.680″, the misclosure Gauss printed (p. 300), under 1″ on a triangle 106 km across."),
             (9.6, YL, "The measured angles and the model computed from ground lengths agree on the same triangle. A plane predicts 0″.")]
    for i, (ts, col, s) in enumerate(items):
        cv.text(90, 220 + i * 84, s, 30, col, a=ramp(t, ts))
    foot(cv, "Gauss (1903), Werke IX, pp. 300, 314; Gauss (1902), Art. 28, p. 43. Area and R computed here from the printed sides.", ramp(t, 1))

def s_lights(cv, t, T):
    cv.clear(); head(cv, t, "WHAT THEY POINTED AT: THE ELECTRIC LIGHTS", "Colonel Mangin's projector, one per sea line at every station")
    img(cv, "pl3_signals", 470, 430, 820, 520, ramp(t, 0.4))
    img(cv, "ip48", 470, 860, 820, 300, ramp(t, 1.0))
    a = ramp(t, 1.2)
    card(cv, 930, 180, 930, 440, a, YL)
    cv.text(970, 240, "THE PROJECTOR  ·  pp. 16–18, Plate III", 40, YL, BEBAS, a=a)
    rows(cv, t, 970, 300, [(1.6, INK, "Mirror: aplanatic, silvered, 50 cm across, focus 60 cm"),
                           (2.2, INK, "Source: Serrin arc lamp, bright core about 6 mm"),
                           (2.8, INK, "Intensity: 1,600 Carcel lamps; mirror area about 7,000 × the arc's"),
                           (3.4, INK, "Beam: tan = 6 mm ÷ 600 mm = 1/100, about 64 cs (0.58°)"),
                           (4.0, INK, "Lit strip at 300 km: 3 km wide (2,250 m of uniform white)"),
                           (4.6, INK, "Seen from afar, the whole mirror appears lit")], 27, 52)
    b = ramp(t, 6.0)
    card(cv, 930, 650, 930, 340, b, CY)
    cv.text(970, 708, "HOW BIG IT LOOKED FROM FILHAOUSSEN  (computed)", 36, CY, BEBAS, a=b)
    rows(cv, t, 970, 762, [(6.4, INK, "0.50 m mirror ÷ distance:   M'Sabiha (105.2 km) 0.98″"),
                           (7.0, CY, "Tetica (257.4 km) 0.40″   ·   Mulhacén (269.9 km) 0.38″"),
                           (8.0, INK, "53 mm telescope resolves about 1.22 λ ÷ D = 2.6″"),
                           (9.2, YL, "Every light was a point, smaller than the telescope can resolve,"),
                           (9.8, YL, "a sharp target for the wires. Angles printed in steps of 0.01 g = 32.4″.")], 27, 46)
    foot(cv, "Ibáñez & Perrier (1886), pp. 16–18, Plate III. Angular sizes and resolving limit computed here (λ = 550 nm).", ramp(t, 1))

def s_vert(cv, t, T):
    cv.clear(); head(cv, t, "THE VERTICAL ANGLES ARE EXTRINSIC", "Filhaoussen, 1,137 m: the other three summits, seen at night")
    hdr = ["Target", "Distance", "Height diff.", "Inscribed angle", "Plane", "Globe", "Measured"]
    data = [("M'Sabiha", "105.2 km", "−546 m", "28′ 22″", "−17′ 51″", "−46′ 13″", "−41′ 02″"),
            ("Tetica", "257.4 km", "+943 m", "1° 09′ 27″", "+12′ 36″", "−56′ 52″", "−46′ 26″"),
            ("Mulhacén", "269.9 km", "+2,344 m", "1° 12′ 50″", "+29′ 51″", "−42′ 59″", "−30′ 47″")]
    xs = [100, 360, 600, 820, 1110, 1370, 1630]
    for j, h in enumerate(hdr):
        cv.text(xs[j], 220, h.upper(), 28, DIM, BEBAS, a=ramp(t, 0.5))
    for i, r in enumerate(data):
        a = ramp(t, 0.9 + i * 0.6)
        for j, v in enumerate(r):
            cv.text(xs[j], 290 + i * 62, v, 30, (CY if j == 6 else AM if j in (3, 4, 5) else INK), MONO if j else SANS, a=a)
    rows(cv, t, 100, 520, [(3.5, INK, "Plane: atan(Δh ÷ d).  Globe: atan(Δh ÷ d) − γ, with γ = d ÷ 2R."),
                           (5.0, CY, "Measured 5′ to 12′ above the globe. Refraction that closes the gap: k = 0.15 to 0.18, all three lines."),
                           (6.5, CY, "Measured 23′ to 61′ below the plane. Refraction it would need: k = −0.82 to −0.85 (rays bent downward)."),
                           (8.0, AM, "These k values are computed here. The 1879 report measured no refraction on these sight lines."),
                           (9.2, AM, "For comparison, the coefficient Spain measured near Madridejos: 0.119 (Ibáñez 1865, p. 300)."),
                           (10.8, INK, "Sight lines through air compared with the surface: extrinsic, and refraction enters."),
                           (12.2, YL, "They agree with the globe. The intrinsic answer is the angle sums, where refraction drops out.")], 29, 58)
    img(cv, "p083_zenith", 1560, 985, 560, 115, ramp(t, 1.5))
    foot(cv, "Ibáñez & Perrier (1886), pp. iii–iv, 83, 92. Predictions and k computed here, R = 6,371 km.", ramp(t, 1))

def s_summary(cv, t, T):
    cv.clear(); head(cv, t, "SUMMARY")
    items = [(0.5, PK, "Each station levelled to its own plumb line; horizontal angles read in its own level plane."),
             (1.8, PK, "Micrometer wires and four microscopes read each direction to about a second; many rounds average below it."),
             (3.1, PK, "Three stations, three angles: every 1879 triangle sums to 180° + its excess, closing within 2″."),
             (4.4, AM, "Lengths from bars on the ground and the law of sines; excess ÷ area gives R = 6,337 km."),
             (5.7, INK, "Angles between chords always sum to 180°. A levelled instrument never measures them."),
             (7.0, CY, "Vertical drop is extrinsic and depends on refraction; it agrees with ordinary k = 0.15 to 0.18."),
             (8.6, YL, "Curvature measured from inside the surface: Gauss's intrinsic route.")]
    for i, (ts, col, s) in enumerate(items):
        para(cv, 100, 220 + i * 112, s, 34, col, ramp(t, ts), 90)

def s_sources(cv, t, T):
    cv.clear(); head(cv, t, "SOURCES AND DATA", "every page shown in this video, and the data and scripts behind each scene")
    a = ramp(t, 0.6)
    card(cv, 80, 180, 1760, 170, a, YL)
    cv.text(120, 250, "github.com/AlanSpaceAudits/theorema-egregium", 54, YL, MONO, a=a)
    cv.text(122, 305, "this video: angles_measured_1879 · also junction_1879 · hanover_1821 · gauss_great_triangle · refraction · project_sources", 26, DIM, a=a)
    refs = [BOOK, GAUSS, WK, "Gerling, C. L. (1839). Beiträge zur Geographie Kurhessens. Kassel.", IB65, FER,
            "Legendre, A.-M. (1787), Mémoires de l'Académie Royale de Paris, p. 358, as cited in Gauss (1902), notes, p. 77."]
    for i, r in enumerate(refs):
        para(cv, 100, 420 + i * 82, r, 24, INK, ramp(t, 1.4 + i * 0.25), 140)


SCENES = [("01_title", 35, s_title),
          ("02_recap", 15, s_recap),
          ("03_two", 16, s_two),
          ("03b_kgauss", 36, s_kgauss), ("03c_ksim", 36, s_ksim), ("04_terms", 18, s_terms),
          ("05_gauss", 16, s_gauss),
          ("06_gauss13", 15, s_gauss13),
          ("18a_hanover", 18, s_hanover),
          ("18a2_helio", 16, s_helio),
          ("18_gauss28", 16, s_gauss28),
          ("18_gerling1", 16, s_gerling1),
          ("18_gerling2", 18, s_gerling2),
          ("18b_gauss_cmp", 18, s_gauss_cmp),
          ("18c_lights", 16, s_lights),
          ("18d_projector", None, "ptour"),
          ("07_plate", 7, s_plate),
          ("08_tour", None, "btour"),
          ("09_panels", None, "panels"),
          ("10_steps", 19, s_steps),
          ("10b_sum", 16, s_sum),
          ("10c_measure", None, "bmeasure"),
          ("11_plumb", 16, s_plumb),
          ("13b_tplanes", 15, s_tplanes),
          ("12_concept", None, "seconcept"),
          ("13_chords", 18, s_chords),
          ("14_his", None, "sehis"),
          ("15_se1879", None, "se1879"),
          ("16_scale", 18, s_scale),
          ("16b_leg_intro", 16, s_leg_intro),
          ("16c_leg_how", 18, s_leg_how),
          ("16d_leg_long", 18, s_leg_long),
          ("16e_leg_notflat", 16, s_leg_notflat),
          ("17_area", 16, s_area),
          ("17b_plane", 20, s_plane),
          ("17c_meridians", 16, s_meridians),
          ("17c1_theta", 18, s_theta),
          ("17c2_merpages", 10, s_mer_pages),
          ("17d_latlong", 18, s_latlong),
          ("19_vert", 18, s_vert),
          ("19b_refraction", 28, s_refr),
          ("20_summary", 14, s_summary),
          ("98_sources", 12, s_sources)]

ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", "60", "-an"]

def render(entry):
    name, T, fn = entry
    out = D / "parts" / f"{name}.mp4"
    if isinstance(fn, str):
        src = D / "cap" / fn
        n = len(list(src.glob("f*.png"))); T = n / FPS
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", str(src / "f%05d.png"),
                        "-vf", f"fade=t=in:d=0.5,fade=t=out:st={T - 0.6}:d=0.6"] + ENC + [str(out)], check=True)
        return out
    cv = Canvas()
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-vf", f"fade=t=in:d=0.5,fade=t=out:st={T - 0.6}:d=0.6"] + ENC + [str(out)], stdin=subprocess.PIPE)
    for i in range(int(T * FPS)):
        fn(cv, i / FPS, T)
        ff.stdin.write(cv.bytes())
    ff.stdin.close(); ff.wait()
    return out

if __name__ == "__main__":
    (D / "parts").mkdir(exist_ok=True); (D / "stills").mkdir(exist_ok=True)
    if sys.argv[1:] == ["--list"]:
        print(" ".join(n for n, _, _ in SCENES)); sys.exit()
    if len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
        for name, ts in zip(sys.argv[1::2], sys.argv[2::2]):
            e = next(s for s in SCENES if s[0].endswith(name))
            cv = Canvas(); e[2](cv, float(ts), e[1])
            cv.s.write_to_png(str(D / "stills" / f"{name}_{ts}.png"))
    else:
        todo = [e for e in SCENES if e[0] in sys.argv[2:]] if sys.argv[1:2] == ["--only"] else [e for e in SCENES if not isinstance(e[2], str)] if "--cairo" in sys.argv else [e for e in SCENES if isinstance(e[2], str)] if "--cap" in sys.argv else SCENES
        with Pool(6) as p:
            for o in p.imap_unordered(render, todo):
                print(o)
