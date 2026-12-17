"""YouTube thumbnail, built at 1920x1080 then saved at 1280x720."""
import math
import cairo
from PIL import Image, ImageFilter, ImageChops

W, H = 1920, 1080
BEBAS, SANS = "Bebas Neue", "Noto Sans"
PK, GOLD, INK, CY = (1.0, 0.16, 0.6), (0.96, 0.72, 0.18), (0.95, 0.95, 0.93), (0.43, 0.82, 0.9)

def layer():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)

def txt(c, x, y, s, size, col, font=BEBAS, anchor="l", bold=False, a=1.0):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); w = c.text_extents(s).x_advance
    x0 = x - (w / 2 if anchor == "c" else w if anchor == "r" else 0)
    c.move_to(x0, y); c.set_source_rgba(*col, a); c.show_text(s); return x0, w

def to_pil(s):
    return Image.frombuffer("RGBA", (W, H), bytes(s.get_data()), "raw", "BGRA", 0, 1)

# background
bg = Image.new("RGB", (W, H), (8, 10, 16))
g = Image.radial_gradient("L").resize((W * 2, H * 2)).crop((W // 2 - 300, H // 2, W // 2 - 300 + W, H // 2 + H))
glow = Image.merge("RGB", [g.point(lambda v: int((255 - v) * 0.10)), g.point(lambda v: int((255 - v) * 0.12)), g.point(lambda v: int((255 - v) * 0.20))])
bg = ImageChops.add(bg, glow)

# instrument hero, left
hero = Image.open("assets/hero_blender.png").convert("RGB")
hw, hh = hero.size
hero = hero.crop((int(hw * 0.22), 0, int(hw * 0.78), hh)).resize((int(1080 * (0.56 * hw) / hh), 1080), Image.LANCZOS)
mask = Image.new("L", hero.size, 0)
m = Image.linear_gradient("L").rotate(90, expand=True).resize(hero.size)
mask = ImageChops.lighter(mask, Image.eval(m, lambda v: min(255, int((255 - v) * 2.2))))
bg.paste(hero, (-60, 0), mask)

# plumb line and levelled plane glow on the instrument
s, c = layer()
cx, cy = 478, 822
c.set_line_width(5); c.set_source_rgba(0.55, 0.72, 1.0, 0.95); c.move_to(cx, 60); c.line_to(cx, 1060); c.stroke()
c.save(); c.translate(cx, cy); c.scale(1, 0.34); c.arc(0, 0, 365, 0, 2 * math.pi); c.restore()
c.set_source_rgba(*PK, 0.18); c.fill_preserve(); c.set_source_rgba(*PK, 1); c.set_line_width(7); c.stroke()
txt(c, cx + 18, 98, "PLUMB LINE", 46, (0.55, 0.72, 1.0))
txt(c, cx + 150, cy + 175, "ITS OWN LEVEL", 46, PK)
lay = to_pil(s)
bg.paste(lay.filter(ImageFilter.GaussianBlur(14)), (0, 0), lay.filter(ImageFilter.GaussianBlur(14)))
bg.paste(lay, (0, 0), lay)

# right-hand text
s, c = layer()
X = 1890
txt(c, X, 175, "THEY DIDN'T MEASURE", 104, INK, anchor="r")
x0, w = txt(c, X, 300, "CHORDS: 180°", 130, GOLD, anchor="r")
c.set_source_rgba(0.94, 0.25, 0.25, 0.95); c.set_line_width(16); c.move_to(x0 - 10, 260); c.line_to(x0 + w + 10, 236); c.stroke()
def bigtxt(c):
    ex = txt(c, X, 640, "ε", 300, PK, SANS, "r", bold=True)[0]
    txt(c, ex - 24, 640, "180° +", 330, PK, anchor="r")
bigtxt(c)
txt(c, X, 760, "MEASURED FROM INSIDE THE SURFACE", 70, INK, anchor="r")
txt(c, X, 852, "1879 · FOUR SUMMITS · ARCSECOND INSTRUMENTS", 54, CY, anchor="r")
lay = to_pil(s)
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 255), (8, 10), lay)
bg.paste(sh.filter(ImageFilter.GaussianBlur(10)), (0, 0), sh.filter(ImageFilter.GaussianBlur(10)))
pk = Image.new("RGBA", (W, H), (0, 0, 0, 0))
s2, c2 = layer(); bigtxt(c2); pkl = to_pil(s2)
bg.paste(pkl.filter(ImageFilter.GaussianBlur(28)), (0, 0), pkl.filter(ImageFilter.GaussianBlur(28)))
bg.paste(lay, (0, 0), lay)

# badge
s, c = layer()
c.rectangle(1110, 920, 780, 110); c.set_source_rgba(0.06, 0.07, 0.1, 0.92); c.fill()
c.rectangle(1110, 920, 10, 110); c.set_source_rgba(*PK, 1); c.fill()
txt(c, 1145, 995, "INTRINSIC  VS  EXTRINSIC", 62, INK)
lay = to_pil(s); bg.paste(lay, (0, 0), lay)

bg.save("thumb_full.png")
bg.resize((1280, 720), Image.LANCZOS).save("thumb_yt.png")
print("thumb_yt.png")
