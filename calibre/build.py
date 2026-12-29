#!/usr/bin/env python3
"""Builds the Calibre profile: a chronograph with no dial face, whose hour markers are the projects.

Edit profile.json, then:   pip install uharfbuzz   &&   python calibre/build.py
Writes calibre/assets/*.svg and README.md. Up to six projects; each takes two hours on the dial.
"""
import json, math
from html import escape
from pathlib import Path
import uharfbuzz as hb

HERE = Path(__file__).resolve().parent
ME = json.loads((HERE / "profile.json").read_text(encoding="utf-8"))
EASES = json.loads((HERE / "eases.json").read_text())      # GSAP expo.out and elastic.out, sampled
FACE = hb.Face(hb.Blob.from_file_path(str(HERE / "Jost.ttf")))

# There is no background: every colour has to read on GitHub's own white, dark and dimmed pages.
THEMES = {
    "light": dict(ink="#1f2328", soft="#59636e", a="#e3a88c", b="#9a5a40", core="#fff3ea", hand=("#4a545c", "#12171b"), sec="#d9431e", glow=None, shade=.13),
    "dark": dict(ink="#e9f3f0", soft="#9aa8ad", a="#a9b9bd", b="#5d6b70", core="#b8ffe1", hand=("#dcfff2", "#8fe3c2"), sec="#ff7a45", glow="#7dffce", shade=0),
}

def n(v, p=1):
    s = f"{v:.{p}f}".rstrip("0").rstrip(".") if p else f"{v:.0f}"
    return "0" if s in ("-0", "") else s

class Pen:
    def __init__(self, x, y, k): self.o, self.a = [], (x, y, k)
    def pt(self, *ps):
        x, y, k = self.a
        return " ".join(f"{n(x + u * k, 2)} {n(y - v * k, 2)}" for u, v in ps)
    def moveTo(self, a): self.o.append("M" + self.pt(a))
    def lineTo(self, a): self.o.append("L" + self.pt(a))
    def qCurveTo(self, a, b): self.o.append("Q" + self.pt(a, b))
    def curveTo(self, a, b, c): self.o.append("C" + self.pt(a, b, c))
    def closePath(self): self.o.append("Z")
    def endPath(self): pass

class Type:
    """Text set as outlines, so it looks the same everywhere and needs no font on the reader's side."""
    def __init__(self, weight):
        self.f = hb.Font(FACE); self.f.set_variations({"wght": weight})
    def shape(self, s, size, track=0):
        b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(self.f, b, {"kern": True, "liga": False})
        k, x, out = size / FACE.upem, 0, []
        for i, p in zip(b.glyph_infos, b.glyph_positions):
            out.append((i.codepoint, x + p.x_offset * k, p.x_advance * k)); x += p.x_advance * k + track
        return out, x - track
    def width(self, s, size, track=0): return self.shape(s, size, track)[1]
    def glyph(self, g, x, y, size):
        pen = Pen(x, y, size / FACE.upem); self.f.draw_glyph_with_pen(g, pen); return "".join(pen.o)
    def set(self, s, x, y, size, fill, track=0, anchor="start"):
        g, w = self.shape(s, size, track); x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        return f'<path fill="{fill}" d="{"".join(self.glyph(i, x + u, y, size) for i, u, _ in g)}"/>'
    def lines(self, s, size, width):
        def fill(w):
            out, cur = [], ""
            for word in s.split():
                t = f"{cur} {word}".strip()
                if cur and self.width(t, size) > w: out.append(cur); cur = word
                else: cur = t
            return out + [cur]
        k = len(fill(width))
        while k > 1 and len(fill(width - 6)) == k: width -= 6      # even line lengths, no orphans
        return fill(width)
    def para(self, s, x, y, size, lead, width, fill):
        ls = self.lines(s, size, width)
        return "".join(self.set(l, x, y + i * lead, size, fill) for i, l in enumerate(ls)), y + (len(ls) - 1) * lead
    def arc(self, s, r, deg, size, fill, track=0, inward=False):
        g, w = self.shape(s, size, track); o = ""
        for i, u, adv in g:
            a = deg + math.degrees((u + adv / 2 - w / 2) / r) * (-1 if inward else 1); t = math.radians(a)
            o += f'<path transform="translate({n(r*math.sin(t),2)} {n(-r*math.cos(t),2)}) rotate({n(a + 180*inward,2)})" d="{self.glyph(i, -adv/2, 0, size)}"/>'
        return f'<g fill="{fill}">{o}</g>'

THIN, TEXT, BOLD = Type(320), Type(430), Type(550)

def frames(name, prop, a, b, ease, until=100):
    f = "".join(f"{n(until * i / 20, 2)}%{{{prop % n(a + (b - a) * v, 3)}}}" for i, v in enumerate(EASES[ease]))
    return f"@keyframes {name}{{{f}{'' if until == 100 else '100%{' + prop % n(b, 3) + '}'}}}"

# One tick is two animations on the same clock: the outer group jumps 6 degrees each second,
# and the inner group starts 6 degrees behind and snaps forward with a small recoil.
CSS = ("@keyframes turn{to{transform:rotate(360deg)}}"
       + frames("snap", "transform:rotate(%sdeg)", -6, 0, "elastic", 42)
       + frames("find", "transform:rotate(%sdeg)", -150, 0, "elastic")
       + frames("rise", "opacity:%s", 0, 1, "expo")
       + ".sec{animation:turn 60s steps(60) infinite}.tick{animation:snap 1s linear infinite}"
         ".min{animation:turn 1800s steps(30) infinite}.find{animation:find 2.2s linear both}.rise{animation:rise 1.4s linear both}"
         "@media(prefers-reduced-motion:reduce){*{animation:none!important}}")

def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(w)}" height="{n(h)}" viewBox="0 0 {n(w)} {n(h)}" role="img">'
            f'<title>{escape(title)}</title><style>{CSS}</style>{body}</svg>\n')

def ticks(r0, r1, count, col, w, skip=0):
    d = ""
    for i in range(count):
        if skip and i % skip == 0: continue
        s, c = math.sin(2 * math.pi * i / count), math.cos(2 * math.pi * i / count)
        d += f"M{n(r0*s,2)} {n(-r0*c,2)}L{n(r1*s,2)} {n(-r1*c,2)}"
    return f'<path stroke="{col}" stroke-width="{w}" d="{d}"/>'

def hand(length, w, tail, cols, core=None):
    tip = length * .09
    o = f'<path fill="{cols[0]}" d="M0 {-length}L{w} {n(-tip)}L{n(w*.5)} {tail}H0Z"/><path fill="{cols[1]}" d="M0 {-length}L{-w} {n(-tip)}L{n(-w*.5)} {tail}H0Z"/>'
    return o + (f'<path fill="{core}" d="M0 {n(-length*.88)}L{n(w*.42)} {n(-length*.2)}L0 {n(-length*.14)}L{n(-w*.42)} {n(-length*.2)}Z"/>' if core else "")

def at(deg, body, x=0, y=0): return f'<g transform="translate({n(x)} {n(y)}) rotate({n(deg)})">{body}</g>'

def dial(t, label):
    """The whole movement, centred on 0,0, reaching 258 units out. Nothing is drawn behind it."""
    r, o = 262, ""
    o += ticks(r - 4, r - 10, 300, t["soft"], .8, skip=5) + ticks(r - 4, r - 15, 60, t["ink"], 1.7)
    slots = {(i + 1) % 6 * 60: p.get("dial", p["name"]) for i, p in enumerate(ME["projects"][:6])}
    for a, name in slots.items():
        low = 90 < a < 270
        o += BOLD.arc(name, r - 23 - (0 if low else label * .82), a, label, t["ink"], .4, inward=low)
    marks = ""
    for h in range(12):
        outer, inner, w = (r - 50, r - 88, 6.5) if h % 2 == 0 else (r - 24, r - 72, 4.5)
        L = outer - inner; g = ""
        if t["glow"]: g = "".join(f'<rect x="{-w-q}" y="{-outer-q}" width="{2*w+2*q}" height="{L+2*q}" rx="{q+1}" fill="{t["glow"]}" opacity=".021"/>' for q in range(1, 15))
        g += f'<rect x="{-w}" y="{-outer}" width="{w}" height="{L}" fill="{t["a"]}"/><rect y="{-outer}" width="{w}" height="{L}" fill="{t["b"]}"/><rect x="{n(-w*.48,2)}" y="{-outer+4}" width="{n(w*.96,2)}" height="{L-8}" fill="{t["core"]}"/>'
        marks += f'<g transform="rotate({h*30})">{g}</g>'
    if t["shade"]:
        sh = "".join(f'<rect transform="rotate({h*30})" x="{-w}" y="{-a}" width="{2*w}" height="{a-b}"/>' for h in range(12) for a, b, w in [(r-50, r-88, 6.5) if h % 2 == 0 else (r-24, r-72, 4.5)])
        o += f'<g transform="translate(3 5)" opacity="{t["shade"]}">{sh}</g>'
    o += marks
    o += BOLD.set(ME["name"].upper(), 0, -108, 17, t["ink"], 3, "middle") + TEXT.set(ME["title"], 0, -86, 16.5, t["soft"], .4, "middle")
    for x, y, major in ((-86, 8, 12), (86, 8, 6), (0, 94, 4)):
        o += at(0, ticks(49, 44, 60, t["soft"], 1.1) + ticks(49, 38, major, t["ink"], 2), x, y)
    hc = t["hand"]; pin = f'<circle r="4" fill="{hc[0]}"/>'
    o += at(0, f'<g class="sec"><g class="tick">{hand(38, 2.8, 10, hc)}</g></g>{pin}', -86, 8)
    o += at(60, hand(36, 2.8, 10, hc) + pin, 86, 8) + at(215, f'<g class="min">{hand(36, 2.8, 10, hc)}</g>{pin}', 0, 94)
    hour, minute = hand(138, 9, 26, hc, t["core"]), hand(206, 8, 30, hc, t["core"])
    second = f'<path stroke="{t["sec"]}" stroke-width="2.6" d="M0 58V-232"/><circle cy="44" r="8" fill="none" stroke="{t["sec"]}" stroke-width="3.6"/>'
    run = lambda body: f'<g transform="rotate(144)"><g class="sec"><g class="tick">{body}</g></g></g>'
    if t["shade"]:
        k = ("#000", "#000")
        o += f'<g opacity="{t["shade"]}"><g transform="translate(4 7)">{at(304.5, hand(138, 9, 26, k))}{at(54, hand(206, 8, 30, k))}</g><g transform="translate(6 10)">{run(second.replace(t["sec"], "#000"))}</g></g>'
    if t["glow"]:
        o += "".join(at(a, f'<path d="M0 {-L}L{w} {n(-L*.09)}L0 {tl}L{-w} {n(-L*.09)}Z" fill="{t["glow"]}" stroke="{t["glow"]}" stroke-width="{q}" stroke-linejoin="round" opacity=".02"/>') for a, L, w, tl in ((304.5, 138, 9, 26), (54, 206, 8, 30)) for q in range(3, 30, 3))
    return o + at(304.5, hour) + at(54, minute) + run(second) + f'<circle r="9" fill="{t["sec"]}"/><circle r="3.4" fill="{t["core"]}"/>'

def hero(t, phone):
    title, first, last = f'{ME["name"]}, {ME["title"]}', *ME["name"].split(" ", 1)
    if phone:
        size = 354 / THIN.width(ME["name"], 1); o = THIN.set(ME["name"], 1, 52, size, t["ink"])
        o += TEXT.set(ME["title"], 3, 86, 23, t["soft"])
        o += f'<g transform="translate(180 290) scale(.69)">{dial(t, 21)}</g>'
        a, y = TEXT.para(ME["tagline"], 3, 512, 20.5, 27, 350, t["ink"]); b, y = BOLD.para(ME["status"], 3, y + 38, 17, 23, 350, t["ink"])
        return svg(360, y + 26, o + a + b, title)
    size = 272 / THIN.width(last, 1)
    o = THIN.set(first, -2, 104, size * 1.28, t["ink"]) + THIN.set(last, 0, 104 + size * 1.02, size, t["ink"])
    o += TEXT.set(ME["title"], 3, 104 + size * 1.02 + 46, 27, t["soft"])
    a, y = TEXT.para(ME["tagline"], 3, 352, 22.5, 30, 270, t["ink"]); b, _ = BOLD.para(ME["status"], 3, y + 44, 18.5, 25, 270, t["ink"])
    return svg(840, 540, o + a + b + f'<g transform="translate(574 270)">{dial(t, 17.5)}</g>', title)

def focus(t, phone):
    """The five focus areas engraved along a slice of a much larger bezel."""
    W = 360 if phone else 840; R = 900 if phone else 1800; size = 16.5 if phone else 19.5; H = 118 if phone else 104
    rows = [[0, 1, 3], [2, 4]] if phone else [range(len(ME["focus"]))]; o = ""
    half = math.degrees(math.asin(W / 2 / R)); step = .4 if phone else .2; k = int(half / step)
    for i in range(-k, k + 1):
        s, c = math.sin(math.radians(i * step)), math.cos(math.radians(i * step)); d = 13 if i % 5 == 0 else 7
        o += f'<path stroke="{t["ink"] if i % 5 == 0 else t["soft"]}" stroke-width="{1.7 if i % 5 == 0 else .9}" d="M{n(R*s,2)} {n(-R*c,2)}L{n((R-d)*s,2)} {n(-(R-d)*c,2)}"/>'
    for j, row in enumerate(rows):
        words = [ME["focus"][i] for i in row]; r = R - 42 - j * 29; w = [BOLD.width(x, size, .3) for x in words]
        gap = (W - 16 - sum(w)) / max(1, len(w) - 1) if len(w) > 2 else 34; x = -(sum(w) + gap * (len(w) - 1)) / 2
        for word, ww in zip(words, w):
            o += BOLD.arc(word, r, math.degrees((x + ww / 2) / r), size, t["ink"], .3); x += ww + gap
    return svg(W, H, f'<g class="rise" transform="translate({W/2} {R+6})">{o}</g>', "Focus areas: " + ", ".join(ME["focus"]))

def project(t, phone, i):
    p = ME["projects"][i]; angle = (i + 1) % 6 * 60
    r = 27 if phone else 44; x = 72 if phone else 118; W = 360 if phone else 840
    size, lead, wide = (16.5, 22, W - x - 6) if phone else (20, 26, 560)
    ls = TEXT.lines(p["does"], size, wide)
    if phone:
        y0 = 33; H = y0 + 27 + (len(ls) - 1) * lead + 27 + 19; cy = 34
        stack = TEXT.set(p["stack"], x, H - 19, 15, t["soft"])
    else:
        H = 122; y0 = H / 2 - (4 if len(ls) > 1 else -8) - 14; cy = H / 2
        stack = TEXT.set(p["stack"], W - 2, y0, 17.5, t["soft"], anchor="end")
    o = ticks(r, r - r * .13, 60, t["soft"], .9) + "".join(at(h * 60, f'<path stroke="{t["sec"] if h * 60 == angle else t["ink"]}" stroke-width="{3 if h * 60 == angle else 2}" d="M0 {-r}V{n(-r*.76)}"/>') for h in range(6))
    o += at(angle, f'<g class="find" style="animation-delay:{n(.15 * i, 2)}s">{hand(n_(r * .72), r * .075, n_(r * .24), t["hand"])}</g>') + f'<circle r="{n(r*.1)}" fill="{t["sec"]}"/>'
    body = f'<g transform="translate({r+3} {n(cy)})">{o}</g>' + TEXT.set(p["name"], x, y0, 24 if phone else 32, t["ink"]) + stack
    body += "".join(TEXT.set(l, x, y0 + (27 if phone else 32) + j * lead, size, t["soft"]) for j, l in enumerate(ls))
    return svg(W, H, body, p["name"])
def n_(v): return round(v, 1)

# README column: about 310px on phones, 380 to 515px on small tablets, 575 to 846px on computers.
# Order matters. If a visitor sets GitHub to dark by hand, GitHub makes every dark source match at
# any width, so the wide dark one has to come first.
DARK = "(prefers-color-scheme: dark)"
WIDE_DARK = f"(min-width: 900px) and {DARK}, (min-width: 544px) and (max-width: 767px) and {DARK}"
NARROW = "(max-width: 543px), (min-width: 768px) and (max-width: 899px)"
def picture(name, alt, href):
    src = lambda layout, theme: f"calibre/assets/{name}-{layout}-{theme}.svg"
    order = ((WIDE_DARK, src("wide", "dark")), (DARK, src("phone", "dark")), (NARROW, src("phone", "light")))
    srcs = "".join(f'<source media="{m}" srcset="{f}">' for m, f in order)
    return f'<a href="{href}"><picture>{srcs}<img align="top" width="100%" alt="{escape(alt, quote=True)}" src="{src("wide", "light")}"></picture></a>'

def main():
    out = HERE / "assets"; out.mkdir(exist_ok=True); P = ME["projects"][:6]; gh = ME["github"].rstrip("/")
    for theme, t in THEMES.items():
        for layout, phone in (("wide", False), ("phone", True)):
            put = lambda name, s: (out / f"{name}-{layout}-{theme}.svg").write_text(s, encoding="utf-8", newline="\n")
            put("hero", hero(t, phone)); put("focus", focus(t, phone))
            for i, p in enumerate(P): put(f"project-{i+1}", project(t, phone, i))
    md = ["<!-- Generated by calibre/build.py from calibre/profile.json. Edit those, not this file. -->"]
    md.append(picture("hero", f'{ME["name"]}, {ME["title"]}. {ME["tagline"]} {ME["status"]}.', gh))
    md.append(picture("focus", "Focus areas: " + ", ".join(ME["focus"]), gh + "?tab=repositories"))
    md += [picture(f"project-{i+1}", f'{p["name"]}: {p["does"]} Built with {p["stack"]}.', f'{gh}/{p["repo"]}') for i, p in enumerate(P)]
    text = "\n".join(md) + f'\n\n{ME["about"]}\n'
    if ME.get("live"): text += "\nTry it live: " + ", ".join(f'[{l["name"]}]({l["url"]})' for l in ME["live"]) + "\n"
    (HERE.parent / "README.md").write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(list(out.glob('*.svg')))} images, {sum(f.stat().st_size for f in out.glob('*.svg')) // 1024} KB in total")

if __name__ == "__main__":
    main()
