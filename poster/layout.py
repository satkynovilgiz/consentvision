"""Minimal layout engine: one element list, written as editable SVG and editable PowerPoint.

Coordinates and font sizes are in canvas units (mm for print posters, px for social formats).
"""
import base64, io, re, subprocess
from functools import lru_cache
from pathlib import Path
from xml.sax.saxutils import escape
from PIL import Image, ImageFont

NAVY, BLUE, TEAL, BG, INK, GREY = "#10243E", "#2563EB", "#0D9488", "#F8FAFC", "#172033", "#475569"
LINE, PALE, WHITE = "#D5DEE9", "#EAF1FB", "#FFFFFF"


@lru_cache(None)
def _fontfile(bold):
    return subprocess.run(["fc-match", "-f", "%{file}", "Inter:bold" if bold else "Inter:regular"], capture_output=True, text=True).stdout


@lru_cache(None)
def _font(bold):
    f = ImageFont.truetype(_fontfile(bold), 200)
    try: f.set_variation_by_axes([14, 700 if bold else 400])
    except Exception: pass
    return f


def width(s, size, bold=False):
    return _font(bold).getlength(s) * size / 200


def wrap(s, w, size, bold=False):
    out = []
    for para in s.split("\n"):
        cur = ""
        for word in para.split(" "):
            t = f"{cur} {word}".strip()
            if width(t, size, bold) <= w or not cur: cur = t
            else: out.append(cur); cur = word
        out.append(cur)
    return out


class Canvas:
    def __init__(self, W, H, unit, bg=BG):
        self.W, self.H, self.unit, self.el = W, H, unit, []
        self.rect(0, 0, W, H, bg)

    def rect(self, x, y, w, h, fill, r=0, stroke=None, sw=0):
        self.el.append(("rect", x, y, w, h, fill, r, stroke, sw))

    def text(self, s, x, y, w, size, color=INK, bold=False, align="left", lead=1.32):
        """Place text with its top at y; returns the y below the last line."""
        L = wrap(s, w, size, bold)
        self.el.append(("text", L, x, y, w, size, color, bold, align, lead, s))
        return y + len(L) * size * lead

    def image(self, path, x, y, w=None, h=None, alt=""):
        iw, ih = Image.open(path).size
        if h is None: h = w * ih / iw
        if w is None: w = h * iw / ih
        s = min(w / iw, h / ih); ww, hh = iw * s, ih * s
        self.el.append(("image", str(path), x + (w - ww) / 2, y + (h - hh) / 2, ww, hh, alt))
        return y + h

    # ------------------------------------------------------------------ writers
    def svg(self, path):
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{self.W}{self.unit}" height="{self.H}{self.unit}" viewBox="0 0 {self.W} {self.H}" font-family="Inter, Arial, Helvetica, sans-serif">']
        for e in self.el:
            if e[0] == "rect":
                _, x, y, w, h, f, r, s, sw = e
                o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{f}"' + (f' stroke="{s}" stroke-width="{sw}"' if s else "") + "/>")
            elif e[0] == "text":
                _, L, x, y, w, size, c, b, al, lead, _s = e
                ax, an = {"left": (x, "start"), "center": (x + w / 2, "middle"), "right": (x + w, "end")}[al]
                sp = "".join(f'<tspan x="{ax:.2f}" y="{y + size * (0.96 + i * lead):.2f}">{escape(t) or " "}</tspan>' for i, t in enumerate(L))
                o.append(f'<text font-size="{size}" fill="{c}" font-weight="{700 if b else 400}" text-anchor="{an}">{sp}</text>')
            else:
                _, p, x, y, w, h, alt = e
                mime = "png" if p.endswith("png") else "jpeg"
                o.append(f'<image x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" xlink:href="data:image/{mime};base64,{base64.b64encode(Path(p).read_bytes()).decode()}"><title>{escape(alt)}</title></image>')
        Path(path).write_text("\n".join(o) + "\n</svg>\n")

    def pptx(self, path):
        from pptx import Presentation
        from pptx.dml.color import RGBColor
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
        from pptx.util import Emu, Pt
        k = 36000 if self.unit == "mm" else 9525
        k = min(k, 51206400 / max(self.W, self.H))          # PowerPoint's 56-inch page limit
        E = lambda v: Emu(int(round(v * k)))
        rgb = lambda c: RGBColor.from_string(c[1:])
        P = Presentation(); P.slide_width, P.slide_height = E(self.W), E(self.H)
        s = P.slides.add_slide(P.slide_layouts[6])
        for e in self.el:
            if e[0] == "rect":
                _, x, y, w, h, f, r, st, sw = e
                sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if r else MSO_SHAPE.RECTANGLE, E(x), E(y), E(w), E(h))
                if r: sh.adjustments[0] = min(.5, r / min(w, h))
                sh.fill.solid(); sh.fill.fore_color.rgb = rgb(f); sh.shadow.inherit = False
                if st: sh.line.color.rgb = rgb(st); sh.line.width = E(sw)
                else: sh.line.fill.background()
            elif e[0] == "text":
                _, L, x, y, w, size, c, b, al, lead, src = e
                tb = s.shapes.add_textbox(E(x), E(y - size * .1), E(w * 1.01), E(len(L) * size * lead)); tf = tb.text_frame
                tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.TOP
                tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
                for i, para in enumerate(src.split("\n")):
                    q = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                    q.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[al]
                    q.line_spacing = Pt(size * lead * k / 12700)
                    u = q.add_run(); u.text = para; u.font.size = Pt(round(size * k / 12700 * .985, 1)); u.font.bold = b
                    u.font.name = "Inter"; u.font.color.rgb = rgb(c)
            else:
                _, p, x, y, w, h, alt = e
                pic = s.shapes.add_picture(p, E(x), E(y), E(w), E(h)); pic._element.nvPicPr.cNvPr.set("descr", alt)
        P.save(path)


def render(svg, pdf=None, png=None, px_width=None):
    """SVG -> PDF / PNG with headless Chromium."""
    from playwright.sync_api import sync_playwright
    svg = Path(svg).resolve(); head = svg.read_text()[:600]
    w, u, h = re.search(r'width="([\d.]+)(\w+)" height="([\d.]+)', head).groups()
    k = 96 / 25.4 if u == "mm" else 1
    vw, vh = float(w) * k, float(h) * k
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        sc = (px_width or vw) / vw
        pg = b.new_page(viewport=dict(width=round(vw), height=round(vh)), device_scale_factor=sc)
        pg.set_content(f'<style>@page{{size:{w}{u} {h}{u};margin:0}}body{{margin:0}}img,svg{{display:block}}</style>' + svg.read_text())
        pg.wait_for_timeout(500)
        if png: pg.screenshot(path=str(png), clip=dict(x=0, y=0, width=round(vw), height=round(vh)))
        if pdf: pg.pdf(path=str(pdf), width=f"{w}{u}", height=f"{h}{u}", print_background=True, page_ranges="1")
        b.close()
