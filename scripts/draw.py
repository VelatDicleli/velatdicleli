"""Draws the network map and line strips in assets/readme/.

Run: pip install fonttools && python scripts/draw.py
Text is converted to outlines, so the maps look the same on every machine.
"""
from math import hypot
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
LINES = {"R": "Retrieval", "A": "Agents", "M": "Models", "P": "Platform"}


class Board:
    def __init__(self, theme, w, h, title, desc):
        self.t, self.w, self.h, self.title, self.desc = THEMES[theme], w, h, title, desc
        self.glyphs, self.out = {}, []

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

    @staticmethod
    def track(points, r=26):
        """Polyline with rounded corners, the way transit maps turn."""
        d = f"M{points[0][0]} {points[0][1]}"
        for a, b, c in zip(points, points[1:], points[2:]):
            la, lc = hypot(a[0] - b[0], a[1] - b[1]), hypot(c[0] - b[0], c[1] - b[1])
            q = min(r, la / 2, lc / 2)
            p1 = [b[i] + (a[i] - b[i]) * q / la for i in (0, 1)]
            p2 = [b[i] + (c[i] - b[i]) * q / lc for i in (0, 1)]
            d += f"L{p1[0]:.1f} {p1[1]:.1f}Q{b[0]} {b[1]} {p2[0]:.1f} {p2[1]:.1f}"
        return d + f"L{points[-1][0]} {points[-1][1]}"

    def line(self, key, points, w=15):
        self.add(f'<path d="{self.track(points)}" fill="none" stroke="{self.t[key]}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')

    def train(self, points, dur, delay=0, size=26):
        """A decorative train. The map is complete without it."""
        length = sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:]))
        n = 100 * size / length
        self.add(f'<path class="t" d="{self.track(points)}" pathLength="100" stroke="{self.t["train"]}" stroke-dasharray="{n:.2f} 200" style="animation-duration:{dur}s;animation-delay:{-delay}s"/>')

    def stop(self, x, y, key=None):
        """Plain stop when a line key is given, interchange otherwise."""
        t = self.t
        r, w, c = (11, 5, t[key]) if key else (18, 6, t["ink"])
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{t["stop"]}" stroke="{c}" stroke-width="{w}"/>')

    def label(self, x, y, name, sub, anchor="middle", size=23):
        self.text(x, y, name, size, "s", "ink", anchor)
        self.text(x, y + 23, sub, 19, "m", "mute", anchor)

    def bullet(self, x, y, key, r=19):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{self.t[key]}"/>')
        self.text(x, y + r * 0.47, key, r * 1.32, "b", "onP" if key == "P" else "on", "middle")

    def render(self):
        t = self.t
        css = (".t{fill:none;stroke-width:5;stroke-linecap:round;animation:go linear infinite}"
               "@keyframes go{from{stroke-dashoffset:0}to{stroke-dashoffset:-100}}"
               "@media (prefers-reduced-motion:reduce){.t{animation:none;display:none}}")
        glyphs = "".join(f'<path id="{k}" d="{v}"/>' for k, v in self.glyphs.items())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img" aria-labelledby="title desc">\n'
                f'<title id="title">{self.title}</title>\n<desc id="desc">{self.desc}</desc>\n<style>{css}</style>\n<defs>{glyphs}</defs>\n'
                f'<rect width="{self.w}" height="{self.h}" rx="20" fill="{t["bg"]}"/>\n' + "\n".join(self.out) + "\n</svg>\n")


def network(theme):
    b = Board(theme, 1200, 850, "Velat Dicleli, Applied AI Engineer",
              "A transit map of an AI system. Four lines, retrieval, agents, models and platform, meet at shared stations.")
    hub, index, reader, vllm, k8s = (820, 460), (640, 370), (270, 370), (640, 570), (820, 750)
    red = [(90, 370), (730, 370), (900, 540), (1110, 540)]
    blue = [(1110, 120), (640, 120), (640, 410), (690, 460), (1110, 460)]
    green = [(90, 650), (480, 650), (560, 570), (710, 570), (940, 340), (1110, 340)]
    branch = [(270, 650), (270, 370)]
    gold = [(90, 750), (1110, 750)]

    b.add(f'<path d="M{vllm[0]} {vllm[1]}L{k8s[0]} {k8s[1]}" stroke="{b.t["ink"]}" stroke-width="6" stroke-dasharray="1 13" stroke-linecap="round"/>')
    b.line("M", branch)
    for key, pts in (("P", gold), ("M", green), ("A", blue), ("R", red)):
        b.line(key, pts)
    for pts, dur, delay in ((gold, 15, 4), (green, 16, 9), (blue, 18, 2), (red, 15, 7)):
        b.train(pts, dur, delay)

    b.text(52, 142, "Velat Dicleli", 98, "b", track=-14)
    b.text(56, 192, "Applied AI Engineer", 36, "s")
    x = 75
    for key, name in LINES.items():
        b.bullet(x, 246, key, 17)
        b.text(x + 26, 254, name, 21, "s")
        x += b.width(name, 21, "s") + 63

    for x, y, key, *lab in (
        (90, 370, "R", 78, 322, "Documents", "scans, PDFs", "start"),
        (450, 370, "R", 450, 322, "Embeddings", "text to vectors"),
        (1110, 540, "R", 1128, 586, "Answers", "from sources", "end"),
        (1110, 120, "A", 1128, 166, "Requests", "from users", "end"),
        (945, 120, "A", 945, 166, "LangGraph", "routing, state"),
        (780, 120, "A", 780, 166, "CrewAI", "specialists"),
        (640, 240, "A", 668, 238, "MCP", "tools for agents", "start"),
        (965, 460, "A", 965, 412, "n8n", "workflows"),
        (1110, 460, "A", 1128, 412, "FastAPI", "the product", "end"),
        (90, 650, "M", 78, 696, "Dataset", "DVC", "start"),
        (270, 650, "M", 270, 696, "Fine-tuning", "QLoRA, PEFT"),
        (450, 650, "M", 450, 696, "Evaluation", "W&B, MLflow"),
        (1110, 340, "M", 1128, 292, "Providers", "behind one API", "end"),
        (90, 750, "P", 78, 796, "Git push", "starts it all", "start"),
        (270, 750, "P", 270, 796, "GitHub Actions", "builds"),
        (450, 750, "P", 450, 796, "Helm", "releases"),
        (635, 750, "P", 635, 796, "Argo CD", "syncs"),
        (965, 750, "P", 965, 796, "Terraform", "cluster as code"),
        (1110, 750, "P", 1128, 796, "Azure", "cloud", "end"),
    ):
        b.stop(x, y, key)
        b.label(*lab)
    for p in (hub, index, reader, vllm, k8s):
        b.stop(*p)
    b.label(270, 322, "OCR + VLMs", "fine-tuned")
    b.label(614, 412, "Vector index", "Qdrant, Pinecone", "end")
    b.label(820, 536, "LiteLLM", "gateway")
    b.label(640, 516, "vLLM", "fast inference")
    b.label(820, 796, "Kubernetes", "runs the stack")
    return b


def strip(key, title, stops, loop=None):
    """One line as a strip map. stops: (name, sub, transfers). loop: (from, to, text), indexes into stops."""
    def draw(theme):
        b = Board(theme, 1200, 252, f"{LINES[key]} line", title)
        y, x0, x1 = 112, 150, 1090
        xs = [round(x0 + i * (x1 - x0) / (len(stops) - 1)) for i in range(len(stops))]
        if loop:
            i, j, note = loop
            a, c, up = xs[i], xs[j], y - 58
            s = 1 if c > a else -1
            end = y - 30
            b.add(f'<path d="{b.track([(a, y), (a, up), (c, up), (c, end)], 18)}" fill="none" stroke="{b.t["ink"]}" stroke-width="4" stroke-dasharray="1 10" stroke-linecap="round"/>')
            b.add(f'<path d="M{c - 9} {end - 5}L{c} {end + 7}L{c + 9} {end - 5}z" fill="{b.t["ink"]}"/>')
            b.text((a + c) / 2, up - 13, note, 20, "s", "ink", "middle")
        pts = [(xs[0], y), (xs[-1], y)]
        b.line(key, pts)
        b.train(pts, 9, 3)
        b.bullet(66, y, key, 31)
        for x, (name, sub, via) in zip(xs, stops):
            b.stop(x, y, None if via else key)
            b.label(x, y + 54, name, sub)
            for n, v in enumerate(via):
                b.bullet(x + (n - (len(via) - 1) / 2) * 32, y + 104, v, 13)
        return b
    return draw


BOARDS = {
    "network": network,
    "retrieval": strip("R", "Documents are read with OCR and VLMs, embedded, indexed and retrieved; weak matches go to web search before the answer is generated.", [
        ("Documents", "scans, PDFs", ""), ("Read", "OCR + VLMs", "M"), ("Embed", "text to vectors", ""), ("Index", "Qdrant", "A"),
        ("Retrieve", "nearest chunks", ""), ("Generate", "LiteLLM", "AM"), ("Answer", "from sources", "")], (4, 5, "weak match? web search")),
    "agents": strip("A", "A router sends each request to specialist agents that use tools; output is checked before it is returned.", [
        ("Request", "users, systems", ""), ("Route", "LangGraph", ""), ("Specialists", "CrewAI", ""), ("Tools", "MCP, n8n", "R"),
        ("Check", "typed output", ""), ("Respond", "FastAPI", "")], (4, 2, "check failed? back to the specialist")),
    "models": strip("M", "A versioned dataset feeds fine-tuning, evaluation, registry, serving and a gateway; weak runs are trained again.", [
        ("Dataset", "DVC", ""), ("Fine-tune", "QLoRA, PEFT", ""), ("Evaluate", "W&B, MLflow", ""), ("Register", "MLflow", ""),
        ("Serve", "vLLM", "P"), ("Gateway", "LiteLLM", "RA")], (2, 1, "not better? train again")),
    "platform": strip("P", "A git push is built, released with Helm, synced by Argo CD and run on Kubernetes in Azure; a rollback is a git revert.", [
        ("Push", "git", ""), ("Build", "GitHub Actions", ""), ("Release", "Helm", ""), ("Sync", "Argo CD", ""),
        ("Run", "Kubernetes", "M"), ("Host", "Azure, Terraform", "")], (3, 0, "bad release? git revert")),
}

if __name__ == "__main__":
    out = ROOT / "assets/readme"
    out.mkdir(parents=True, exist_ok=True)
    for name, draw in BOARDS.items():
        for theme in THEMES:
            f = out / f"{name}-{theme}.svg"
            f.write_text(draw(theme).render(), encoding="utf-8", newline="\n")
            print(f.name, f"{f.stat().st_size / 1024:.0f} KB")
