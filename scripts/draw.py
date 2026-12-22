"""Draws the profile hero in assets/readme/.

Run: pip install fonttools && python scripts/draw.py
Text is converted to outlines, so it looks the same on every machine.
"""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = {k: TTFont(ROOT / f"scripts/fonts/Barlow-{v}.ttf") for k, v in {"b": "Bold", "s": "SemiBold", "m": "Medium"}.items()}

THEMES = {
    "light": dict(bg="#F1F4F8", ink="#10151D", mute="#4C5868", stop="#FFFFFF", train="#FFFFFF",
                  R="#DC2F26", A="#1463D8", M="#0B8A55", P="#F0A400", on="#FFFFFF", onP="#10151D"),
    "dark": dict(bg="#151B24", ink="#F2F5F9", mute="#A9B5C4", stop="#151B24", train="#FFFFFF",
                 R="#F4574D", A="#4C93FF", M="#2DBE80", P="#FFC02E", on="#10151D", onP="#10151D"),
}


class Board:
    def __init__(self, theme, w, h, title, desc):
        self.t, self.w, self.h, self.title, self.desc = THEMES[theme], w, h, title, desc
        self.glyphs, self.out, self.css = {}, [], ""

    def add(self, s):
        self.out.append(s)

    def width(self, s, size, font="m"):
        f = FONTS[font]
        return sum(f["hmtx"][f.getBestCmap()[ord(c)]][0] for c in s) * size / f["head"].unitsPerEm

    def text(self, x, y, s, size, font="m", fill="ink", anchor="start", track=0):
        f = FONTS[font]
        cmap, hmtx, gs = f.getBestCmap(), f["hmtx"], f.getGlyphSet()
        k, pos, uses = size / f["head"].unitsPerEm, 0, []
        x -= (self.width(s, size, font) + track * k * (len(s) - 1)) * {"start": 0, "middle": 0.5, "end": 1}[anchor]
        for c in s:
            if c != " ":
                gid = f"{font}{ord(c):x}"
                if gid not in self.glyphs:
                    pen = SVGPathPen(gs, ntos=lambda v: str(round(v)))
                    gs[cmap[ord(c)]].draw(pen)
                    self.glyphs[gid] = pen.getCommands()
                uses.append(f'<use href="#{gid}" x="{round(pos)}"/>')
            pos += hmtx[cmap[ord(c)]][0] + track
        self.add(f'<g fill="{self.t.get(fill, fill)}" transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})">{"".join(uses)}</g>')

    def render(self):
        t = self.t
        glyphs = "".join(f'<path id="{k}" d="{v}"/>' for k, v in self.glyphs.items())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img" aria-labelledby="title desc">\n'
                f'<title id="title">{self.title}</title>\n<desc id="desc">{self.desc}</desc>\n<style>{self.css}</style>\n<defs>{glyphs}</defs>\n'
                f'<rect width="{self.w}" height="{self.h}" rx="20" fill="{t["bg"]}"/>\n' + "\n".join(self.out) + "\n</svg>\n")


C, S = 0.866, 0.5
SCENES = {
    "dark": dict(floor="#2A3645", track="#1A222D", lane="#53657A", paper="#F2F5F9", metal="#46566A", glass="#0E131A", led="#2DD88C", plate="#A9B5C4"),
    "light": dict(floor="#E9EFF6", track="#DCE4EE", lane="#9FB0C4", paper="#FFFFFF", metal="#B4C1D1", glass="#1B2430", led="#2DD88C", plate="#10151D"),
}


def shade(color, k):
    """k < 0 darkens, k > 0 lightens."""
    v = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(c + (255 - c) * k if k > 0 else c * (1 + k)):02X}" for c in v)


def machine(theme):
    b = Board(theme, 1200, 740, "Velat Dicleli, Applied AI Engineer",
              "An isometric machine. A document is scanned, stored in a vector index, handled by agents, run on GPU racks and comes out as an answer. Everything stands on one platform.")
    t, q = b.t, SCENES[theme]
    OX, OY, LX, LY = 880, 152, 300, 720

    def P(x, y, z=0):
        return OX + (x - y) * C, OY + (x + y) * S - z

    def poly(pts, fill, extra=""):
        b.add(f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}z" fill="{fill}"{extra}/>')

    def prism(x, y, z, dx, dy, dz, color, extra=""):
        X, Y, Z = x + dx, y + dy, z + dz
        edge = f' stroke="{shade(color, -.5)}" stroke-width=".8" stroke-linejoin="round"'
        b.add(f"<g{extra}>")
        poly([P(x, Y, z), P(X, Y, z), P(X, Y, Z), P(x, Y, Z)], shade(color, -.2), edge)
        poly([P(X, y, z), P(X, Y, z), P(X, Y, Z), P(X, y, Z)], shade(color, -.38), edge)
        poly([P(x, y, Z), P(X, y, Z), P(X, Y, Z), P(x, Y, Z)], shade(color, .1), edge)
        b.add("</g>")

    def front(x, y, z, dx, dz, fill, extra=""):
        """Rectangle on a face that looks down-left, towards the incoming documents."""
        poly([P(x, y, z), P(x + dx, y, z), P(x + dx, y, z + dz), P(x, y, z + dz)], fill, extra)

    def side(x, y, z, dy, dz, fill, extra=""):
        """Rectangle on a face that looks down-right."""
        poly([P(x, y, z), P(x, y + dy, z), P(x, y + dy, z + dz), P(x, y, z + dz)], fill, extra)

    def seg(p1, p2, color, w, extra=""):
        b.add(f'<path d="M{p1[0]:.1f} {p1[1]:.1f}L{p2[0]:.1f} {p2[1]:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{extra}/>')

    def blink(k, dur=2.4):
        return f' class="k" style="animation-duration:{dur}s;animation-delay:{-(k * .73 % dur):.2f}s"'

    def callout(x, y, name, sub, tip):
        b.text(x, y, name, 25, "s", "ink", "end")
        b.text(x, y + 24, sub, 20, "m", "mute", "end")
        seg((x + 11, y - 8), tip, t["mute"], 2)

    # platform
    prism(0, 0, -46, LX, LY, 46, q["floor"])
    start = P(LX, LY - 26, -31)
    b.out.append(f'<g transform="matrix({C} {-S} 0 1 {start[0]:.1f} {start[1]:.1f})">')
    b.text(0, 0, "Platform", 24, "s", "ink")
    b.text(122, 0, "Docker, Kubernetes, Helm, Argo CD, Terraform", 20, "m", q["plate"])
    b.add("</g>")
    poly([P(128, 0), P(172, 0), P(172, LY), P(128, LY)], q["track"])
    seg(P(150, LY - 8), P(150, 34), q["lane"], 3, ' stroke-dasharray="2 14" class="f"')

    # one request, visible between the modules
    for k in range(3):
        a, z = P(150, LY - 20, 8), P(150, 40, 8)
        seg(a, z, t["P"], 11, f' pathLength="100" stroke-dasharray=".01 200" class="p" style="animation-delay:{-k * 4}s"')

    # answer screen
    prism(66, 14, 0, 168, 12, 10, q["metal"])
    prism(60, 14, 10, 180, 12, 112, q["metal"])
    front(68, 26, 18, 164, 96, q["glass"])
    for k, (x, ln, col) in enumerate(((126, 96, t["A"]), (78, 118, q["paper"]), (78, 134, q["paper"]), (78, 82, q["paper"]))):
        z = 96 - k * 20
        seg(P(x, 26, z), P(x + ln, 26, z), col, 8, f' class="w w{k}"')
    callout(886, 84, "Answer", "in the product", (912, 76))

    # GPU racks
    for x in (34, 188):
        prism(x, 120, 0, 78, 84, 118, q["metal"])
        for r in range(6):
            z = 12 + r * 17
            front(x + 7, 204, z, 64, 11, q["glass"])
            side(x + 78, 127, z, 70, 11, q["glass"])
            for n in range(4):
                front(x + 12 + n * 9, 204, z + 3.5, 5, 4, q["led"], blink(r * 5 + n * 3 + x))
            front(x + 52, 204, z + 3.5, 14, 4, shade(q["led"], -.35))
            for n in range(5):
                side(x + 78, 134 + n * 12, z + 3.5, 6, 4, q["led"], blink(r * 7 + n * 5 + x + 2))
    callout(704, 162, "Inference", "vLLM, LiteLLM", (732, 154))

    # agents around a router
    ax = 296
    for x, y in ((38, ax - 34), (252, ax - 34), (38, ax + 40), (252, ax + 40)):
        seg(P(150, ax), P(x, y), t["A"], 4, ' stroke-dasharray="1 9"')

    def robot(x, y, k):
        prism(x - 17, y - 14, 0, 34, 28, 30, shade(t["A"], -.12))
        front(x - 9, y + 14, 10, 18, 10, shade(t["A"], .55))
        prism(x - 14, y - 12, 33, 28, 24, 24, shade(t["A"], .18))
        front(x - 10, y + 12, 39, 20, 12, q["glass"])
        for e in (-6, 2):
            front(x + e, y + 12, 42, 4.5, 6, "#FFFFFF", blink(k * 2 + 1, 4.6))
        top = P(x, y, 57)
        seg(top, (top[0], top[1] - 10), t["A"], 2.5)
        b.add(f'<circle cx="{top[0]:.1f}" cy="{top[1] - 12:.1f}" r="4" fill="{t["P"]}"{blink(k)}/>')

    robot(38, ax - 34, 0)
    robot(252, ax - 34, 1)
    prism(128, ax - 22, 0, 44, 44, 40, t["A"])
    prism(136, ax - 14, 40, 28, 28, 12, shade(t["A"], .45), blink(3, 3))
    robot(38, ax + 40, 2)
    robot(252, ax + 40, 3)
    callout(582, 262, "Agents", "LangGraph, MCP", (604, 278))

    # vector index: a block of memory with the matches lit
    hits = {(1, 3, 3), (2, 3, 3), (3, 3, 2), (3, 1, 3), (0, 3, 1), (3, 2, 1)}
    for y in range(4):
        for x in range(4):
            for z in range(4):
                if x == 3 or y == 3 or z == 3:
                    cube = (92 + x * 30, 428 + y * 30, z * 25, 25, 25, 21)
                    prism(*cube, "#19A7A0")
                    if (x, y, z) in hits:
                        prism(*cube, t["P"], blink(x + y * 2 + z, 3.2))
    callout(446, 352, "RAG", "vector search", (494, 372))

    # scanner
    for x in (62, 214):
        prism(x, 618, 0, 24, 28, 84, t["R"])
    a, c = P(86, 632, 4), P(214, 632, 4)
    b.add(f'<path d="M{a[0]:.1f} {a[1]:.1f}L{c[0]:.1f} {c[1]:.1f}l0 -78L{a[0]:.1f} {a[1] - 78:.1f}z" fill="{t["R"]}" opacity=".28"/>')
    seg(a, c, shade(t["R"], .45), 4, ' class="s"')

    def paper(extra):
        b.add(f"<g{extra}>")
        prism(116, 658, 3, 68, 50, 3, q["paper"])
        for n, ln in enumerate((48, 38, 50, 30)):
            seg(P(126, 668 + n * 10, 6), P(126 + ln, 668 + n * 10, 6), t["R"] if n == 0 else "#7C8A9C", 3)
        b.add("</g>")

    paper(' class="d"')
    prism(56, 612, 84, 188, 40, 24, t["R"])
    front(70, 652, 91, 60, 9, q["glass"])
    front(74, 652, 93.5, 26, 4, "#FFFFFF", blink(2, 1.8))
    callout(322, 420, "Document AI", "OCR + VLMs", (358, 412))

    b.text(52, 142, "Velat Dicleli", 98, "b", track=-14)
    b.text(56, 194, "Applied AI Engineer", 36, "s")
    b.text(56, 250, "I build the whole machine,", 25, "m", "mute")
    b.text(56, 283, "not just the model.", 25, "m", "mute")

    dx, dy = 46 * C, -46 * S
    b.css = (
        ".k{animation:k 2.4s ease-in-out infinite}@keyframes k{0%,55%,100%{opacity:1}75%{opacity:.25}}"
        ".f{animation:f 1.4s linear infinite}@keyframes f{to{stroke-dashoffset:-16}}"
        ".p{animation:p 12s linear infinite}@keyframes p{from{stroke-dashoffset:0}to{stroke-dashoffset:-100}}"
        ".s{animation:s 2.2s ease-in-out infinite alternate}@keyframes s{to{transform:translateY(-74px)}}"
        f".d{{animation:d 5s ease-in-out infinite}}@keyframes d{{0%{{transform:none;opacity:0}}12%,45%{{transform:none;opacity:1}}80%{{transform:translate({dx:.1f}px,{dy:.1f}px);opacity:1}}92%,100%{{transform:translate({dx:.1f}px,{dy:.1f}px);opacity:0}}}}"
        ".w{animation:w 8s linear infinite}@keyframes w{0%{opacity:0}4%,92%{opacity:1}100%{opacity:0}}"
        ".w1{animation-delay:.7s}.w2{animation-delay:1.3s}.w3{animation-delay:1.9s}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.p{display:none}}")
    return b


BOARDS = {"hero": machine}

if __name__ == "__main__":
    out = ROOT / "assets/readme"
    out.mkdir(parents=True, exist_ok=True)
    for name, draw in BOARDS.items():
        for theme in THEMES:
            f = out / f"{name}-{theme}.svg"
            f.write_text(draw(theme).render(), encoding="utf-8", newline="\n")
            print(f.name, f"{f.stat().st_size / 1024:.0f} KB")
