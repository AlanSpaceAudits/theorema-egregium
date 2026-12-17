"""Drawing helpers shared by the scene scripts: canvas, colours, fonts and easing."""
import math
import cairo

W, H, FPS = 1920, 1080, 30
BG, INK, DIM, CY, BL = (10, 12, 16), (238, 241, 245), (151, 160, 173), (110, 210, 230), (56, 189, 240)
YL, GR, RD, PAN, EDGE = (255, 230, 90), (120, 220, 140), (240, 95, 90), (19, 25, 35), (80, 92, 108)
BEBAS, SANS, MONO = "Bebas Neue", "Noto Sans", "JetBrains Mono"
SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")

def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def ramp(t, t0, t1=None, d=0.5):
    a = min(max((t - t0) / d, 0.0), 1.0)
    return a if t1 is None else a * min(max((t1 - t) / d, 0.0), 1.0)


def rgb(c, a=1.0):
    return (c[0] / 255, c[1] / 255, c[2] / 255, a)

class Canvas:
    def __init__(self):
        self.s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        self.c = cairo.Context(self.s)

    def clear(self):
        self.c.set_source_rgb(*[v / 255 for v in BG]); self.c.paint()

    def text(self, x, y, s, size, col=INK, font=SANS, anchor="l", a=1.0, bold=False):
        if a <= 0 or not s:
            return 0
        c = self.c
        c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(size)
        w = c.text_extents(s).x_advance
        x0 = x - (w / 2 if anchor == "c" else w if anchor == "r" else 0)
        c.move_to(x0, y); c.set_source_rgba(*rgb(col, a)); c.show_text(s)
        return w

    def line(self, pts, col, a=1.0, w=2.0, dash=None):
        if a <= 0 or len(pts) < 2:
            return
        c = self.c
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.set_source_rgba(*rgb(col, a)); c.set_line_width(w)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_dash(dash or [])
        c.stroke(); c.set_dash([])

    def circle(self, x, y, r, col, a=1.0, fill=False, w=2.0, dash=None):
        c = self.c
        c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi)
        c.set_source_rgba(*rgb(col, a))
        if fill:
            c.fill()
        else:
            c.set_line_width(w); c.set_dash(dash or []); c.stroke(); c.set_dash([])

    def poly(self, pts, col, a):
        c = self.c
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path(); c.set_source_rgba(*rgb(col, a)); c.fill()

    def rrect(self, x, y, w, h, r, col, a=1.0):
        c = self.c
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
        c.close_path(); c.set_source_rgba(*rgb(col, a)); c.fill()

    def image(self, path, cx, cy, a=1.0):
        im = cairo.ImageSurface.create_from_png(str(path))
        self.c.set_source_surface(im, cx - im.get_width() / 2, cy - im.get_height() / 2)
        self.c.paint_with_alpha(a)

    def caption(self, s, a):
        for i, ln in enumerate(s.split("\n")):
            self.text(W / 2, 958 + i * 40, ln, 30, CY, anchor="c", a=a)

    def bytes(self):
        self.s.flush()
        return bytes(self.s.get_data())


# ---------- sphere and disc geometry ----------
