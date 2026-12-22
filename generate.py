#!/usr/bin/env python3
"""Generate Albi's GitHub profile banners (dark + light SVG).

Dashboard-style layout: hero with circular pixel portrait and orbiting
badges, chat + code intro, focus bubbles, at-a-glance / focus cards,
contribution-squares heat map, project cards and a footer.
Red gradient theme throughout. Edit config.json, then run: python3 generate.py
"""
import json, math, random
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
CFG = json.loads((ROOT / "config.json").read_text())
PORTRAIT = json.loads((ROOT / "portrait_pixels.json").read_text())

THEMES = {
 "dark": dict(bg="#0d1117", panel="#161b22", panel2="#1c2129", border="#30363d",
              text="#f0f6fc", muted="#9da7b3", faint="#21262d",
              red="#ef4444", deep="#991b1b", soft="#fca5a5", pale="#fee2e2",
              bubble="#0b0e13", chat1="#2a1215", chat2="#3d0c0c", code="#0b0e13"),
 "light": dict(bg="#ffffff", panel="#f6f8fa", panel2="#fff1f2", border="#d0d7de",
               text="#1f2328", muted="#59636e", faint="#eaeef2",
               red="#dc2626", deep="#991b1b", soft="#f87171", pale="#fee2e2",
               bubble="#1f2328", chat1="#fff1f2", chat2="#fee2e2", code="#161b22"),
}
RED_GRADIENT = {
 "dark":  [(0, "#120202"), (0.25, "#450a0a"), (0.45, "#7f1d1d"),
           (0.65, "#dc2626"), (0.82, "#f87171"), (1, "#fecaca")],
 "light": [(0, "#450a0a"), (0.3, "#991b1b"), (0.55, "#dc2626"),
           (0.8, "#f87171"), (1, "#fee2e2")],
}
FONT = "font-family='Segoe UI, Helvetica, Arial, sans-serif'"
MONO = "font-family='ui-monospace, SFMono-Regular, Menlo, Consolas, monospace'"

def gradient(stops, v):
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if v <= p1:
            f = 0 if p1 == p0 else (v - p0) / (p1 - p0)
            rgb = [round(int(c0[i:i+2], 16) + f * (int(c1[i:i+2], 16) - int(c0[i:i+2], 16)))
                   for i in (1, 3, 5)]
            return "#%02x%02x%02x" % tuple(rgb)
    return stops[-1][1]

def panel(x, y, w, h, t, fill=None, delay=0):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" '
            f'fill="{fill or t["panel"]}" stroke="{t["border"]}" class="fade" '
            f'style="animation-delay:{delay}s"/>')

def text(x, y, s, size, fill, weight="400", anchor="start", delay=0, mono=False, spacing=None):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{ls} {MONO if mono else FONT} '
            f'class="fade" style="animation-delay:{delay}s">{escape(s)}</text>')

def pill(x, y, label, t, delay=0, fill=None, colour=None):
    w = 28 + len(label) * 8.2
    return (f'<g class="fade" style="animation-delay:{delay}s">'
            f'<rect x="{x}" y="{y}" width="{w:.0f}" height="34" rx="17" '
            f'fill="{fill or t["chat2"]}" stroke="{t["red"]}"/>'
            f'<text x="{x + w/2:.0f}" y="{y + 22}" font-size="15" font-weight="600" '
            f'fill="{colour or t["soft"]}" text-anchor="middle" {FONT}>{escape(label)}</text></g>'), w

def build(theme):
    t = THEMES[theme]
    W, H = 1200, 2180
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">',
         f'<title>{escape(CFG["name"].title())} — {escape(CFG["title"])}</title>',
         """<style>
.fade{opacity:0;animation:fade .7s ease forwards}
@keyframes fade{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.pop{opacity:0;transform-origin:center;transform-box:fill-box;animation:pop .55s ease forwards}
@keyframes pop{from{opacity:0;transform:scale(.4)}to{opacity:1;transform:scale(1)}}
.spin{transform-origin:center;transform-box:fill-box;animation:spin 26s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.float{animation:float 5s ease-in-out infinite alternate}
@keyframes float{from{transform:translateY(-5px)}to{transform:translateY(6px)}}
</style>""",
         f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>']

    # ---------- hero ----------
    o.append(panel(48, 48, 1104, 372, t, delay=0))
    cx, cy, r = 238, 234, 116
    o.append(f'<defs><clipPath id="face"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath></defs>')
    grid = PORTRAIT["grid"]; step = (2 * r) / grid
    for ri, row in enumerate(PORTRAIT["luminance"]):
        for ci, lum in enumerate(row):
            shade = gradient(RED_GRADIENT[theme], (lum / 255) ** 1.08)
            o.append(f'<rect x="{cx - r + ci*step:.1f}" y="{cy - r + ri*step:.1f}" '
                     f'width="{step - 0.6:.1f}" height="{step - 0.6:.1f}" fill="{shade}" clip-path="url(#face)"/>')
    o.append(f'<g class="spin"><circle cx="{cx}" cy="{cy}" r="{r + 16}" fill="none" '
             f'stroke="{t["red"]}" stroke-width="7" stroke-dasharray="26 14" stroke-linecap="round"/></g>')
    for i, label in enumerate(["AI", "ML", "GenAI", "RAG"]):
        ang = math.radians(45 + i * 90)
        bx, by = cx + (r + 34) * math.cos(ang), cy + (r + 34) * math.sin(ang)
        o.append(f'<g class="pop" style="animation-delay:{0.5 + i*0.15}s">'
                 f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="27" fill="{t["bubble"]}" stroke="{t["red"]}" stroke-width="2"/>'
                 f'<text x="{bx:.0f}" y="{by + 5:.0f}" font-size="14" font-weight="700" fill="{t["soft"]}" '
                 f'text-anchor="middle" {FONT}>{label}</text></g>')
    o.append(text(430, 140, CFG["name"].title(), 56, t["text"], "800", delay=0.2))
    o.append(text(432, 180, f'@{CFG["username"]}', 21, t["red"], "700", delay=0.35, mono=True))
    o.append(text(432, 222, CFG["title"], 25, t["text"], "600", delay=0.5))
    o.append(text(432, 262, "Building AI products that turn messy data", 21, t["muted"], delay=0.65))
    o.append(text(432, 292, "into useful decisions.", 21, t["muted"], delay=0.75))
    p, _ = pill(432, 322, "● " + CFG["status"], t, delay=0.9)
    o.append(p)

    # ---------- chat + code intro ----------
    y = 452
    o.append(panel(48, y, 540, 372, t, delay=0.2))
    o.append(text(84, y + 48, "QUICK INTRO", 15, t["red"], "700", delay=0.3, mono=True, spacing=3))
    chats = [("Hey! Quick intro — what do you build?", False),
             ("AI platforms: recruiter tools, document", True),
             ("intelligence and training-data pipelines.", True),
             ("And right now?", False),
             ("Open to AI/ML and entry-level SWE roles.", True)]
    cy2 = y + 78
    for i, (msg, mine) in enumerate(chats):
        w = 34 + len(msg) * 8.6
        x = 552 - w if mine else 84
        fill = t["red"] if mine else t["chat1"]
        colour = "#ffffff" if mine else t["text"]
        o.append(f'<g class="fade" style="animation-delay:{0.45 + i*0.28}s">'
                 f'<rect x="{x:.0f}" y="{cy2}" width="{w:.0f}" height="42" rx="16" fill="{fill}"/>'
                 f'<text x="{x + 17:.0f}" y="{cy2 + 27}" font-size="16.5" fill="{colour}" {FONT}>{escape(msg)}</text></g>')
        cy2 += 56
    o.append(panel(612, y, 540, 372, t, fill=t["code"], delay=0.3))
    for i, c in enumerate(["#ef4444", "#f59e0b", "#22c55e"]):
        o.append(f'<circle cx="{648 + i*26}" cy="{y + 36}" r="7" fill="{c}"/>')
    o.append(text(648, y + 82, "about_me.py", 15, "#9da7b3", delay=0.4, mono=True))
    code = [("class ", "#f87171", "AlbiSebastian", "#f0f6fc", ":"),
            ("    role = ", "#9da7b3", '"AI Engineer"', "#fca5a5", ""),
            ("    degree = ", "#9da7b3", '"CSE Graduate"', "#fca5a5", ""),
            ("    experience = ", "#9da7b3", '"AI Intern / Trainee"', "#fca5a5", ""),
            ("    focus = [", "#9da7b3", '"AI/ML", "GenAI",', "#fca5a5", ""),
            ("             ", "#9da7b3", '"Doc Intelligence"]', "#fca5a5", ""),
            ("    building = [", "#9da7b3", '"Recruiter Platform",', "#fca5a5", ""),
            ("                ", "#9da7b3", '"Training Data"]', "#fca5a5", ""),
            ("    open_to_work = ", "#9da7b3", "True", "#f87171", "")]
    for i, (a, ca, b, cb, tail) in enumerate(code):
        o.append(f'<text x="648" y="{y + 128 + i*30}" font-size="18.5" {MONO} class="fade" '
                 f'style="animation-delay:{0.55 + i*0.16}s">'
                 f'<tspan fill="{ca}">{escape(a)}</tspan><tspan fill="{cb}">{escape(b)}</tspan>'
                 f'<tspan fill="#9da7b3">{escape(tail)}</tspan></text>')

    # ---------- focus bubbles ----------
    y = 856
    o.append(panel(48, y, 1104, 308, t, delay=0.3))
    o.append(text(84, y + 52, "FOCUS AREAS", 15, t["red"], "700", delay=0.4, mono=True, spacing=3))
    bubbles = [("AI / ML", 250, 185, 74), ("Generative AI", 450, 150, 88),
               ("Document\nIntelligence", 665, 195, 82), ("Full-stack AI", 865, 148, 76),
               ("Training Data", 1030, 200, 68), ("RAG", 355, 262, 44),
               ("CSE", 765, 262, 44), ("APIs", 960, 262, 44)]
    for i, (label, bx, by, br) in enumerate(bubbles):
        lines = label.split("\n")
        o.append(f'<g class="float" style="animation-delay:{i*0.45}s">'
                 f'<circle cx="{bx}" cy="{y + by}" r="{br}" fill="{t["bubble"]}" '
                 f'stroke="{t["red"]}" stroke-width="2.5" class="pop" style="animation-delay:{0.5 + i*0.14}s"/>')
        for j, line in enumerate(lines):
            o.append(f'<text x="{bx}" y="{y + by + 6 + (j - (len(lines)-1)/2)*24:.0f}" '
                     f'font-size="{19 if br > 60 else 16}" font-weight="700" fill="{t["soft"]}" '
                     f'text-anchor="middle" {FONT}>{escape(line)}</text>')
        o.append("</g>")

    # ---------- at a glance + focus donut ----------
    y = 1196
    o.append(panel(48, y, 540, 330, t, delay=0.35))
    o.append(text(84, y + 52, "AT A GLANCE", 15, t["red"], "700", delay=0.45, mono=True, spacing=3))
    rows = [("AI platforms built", "3"), ("Focus areas", "5"),
            ("Background", "CSE"), ("Experience", "AI Intern / Trainee"),
            ("Status", "Open to roles")]
    for i, (k, v) in enumerate(rows):
        ry = y + 104 + i * 46
        o.append(text(84, ry, k, 19, t["muted"], delay=0.55 + i*0.12))
        o.append(text(552, ry, v, 19, t["text"], "700", anchor="end", delay=0.55 + i*0.12))
        o.append(f'<rect x="84" y="{ry + 12}" width="{468 * (0.92 - i*0.13):.0f}" height="5" rx="2.5" '
                 f'fill="{t["red"]}" opacity="{0.95 - i*0.15:.2f}" class="fade" '
                 f'style="animation-delay:{0.6 + i*0.12}s"/>')
    o.append(panel(612, y, 540, 330, t, delay=0.45))
    o.append(text(648, y + 52, "WHAT I WORK ON", 15, t["red"], "700", delay=0.55, mono=True, spacing=3))
    dcx, dcy, dr = 762, y + 196, 92
    shades = ["#7f1d1d", "#991b1b", "#dc2626", "#ef4444", "#f87171"]
    for i, shade in enumerate(shades):
        a0 = math.radians(-90 + i * 72 + 2); a1 = math.radians(-90 + (i + 1) * 72 - 2)
        x0, y0 = dcx + dr * math.cos(a0), dcy + dr * math.sin(a0)
        x1, y1 = dcx + dr * math.cos(a1), dcy + dr * math.sin(a1)
        o.append(f'<path d="M {x0:.1f} {y0:.1f} A {dr} {dr} 0 0 1 {x1:.1f} {y1:.1f}" fill="none" '
                 f'stroke="{shade}" stroke-width="34" class="fade" style="animation-delay:{0.65 + i*0.15}s"/>')
    o.append(text(dcx, dcy + 8, "AI", 34, t["text"], "800", anchor="middle", delay=0.9))
    for i, (label, shade) in enumerate(zip(CFG["focus"], shades)):
        ly = y + 116 + i * 42
        o.append(f'<rect x="902" y="{ly - 15}" width="18" height="18" rx="5" fill="{shade}"/>')
        o.append(text(932, ly, label, 18, t["text"], delay=0.7 + i*0.12))

    # ---------- contribution squares ----------
    y = 1558
    o.append(panel(48, y, 1104, 292, t, delay=0.4))
    o.append(text(84, y + 52, "CONTRIBUTION SQUARES", 15, t["red"], "700", delay=0.5, mono=True, spacing=3))
    o.append(text(1116, y + 52, "building in public", 16, t["muted"], anchor="end", delay=0.55, mono=True))
    rng = random.Random(23)
    cols, rows_n, cell, gap = 52, 7, 16, 4.4
    gx, gy = 84, y + 82
    for c in range(cols):
        for r in range(rows_n):
            v = rng.random() ** 1.6
            shade = gradient(RED_GRADIENT[theme], 0.08 + v * 0.92)
            o.append(f'<rect x="{gx + c*(cell+gap):.1f}" y="{gy + r*(cell+gap):.1f}" width="{cell}" '
                     f'height="{cell}" rx="4" fill="{shade}" class="pop" '
                     f'style="animation-delay:{0.55 + c*0.022 + r*0.03:.2f}s"/>')
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    for i, m in enumerate(months):
        o.append(text(gx + i * 88, gy + rows_n * (cell + gap) + 30, m, 14, t["muted"], delay=0.8, mono=True))
    o.append(text(1116, gy + rows_n * (cell + gap) + 30, "Less → More", 14, t["muted"],
                  anchor="end", delay=0.85, mono=True))

    # ---------- projects ----------
    y = 1882
    o.append(text(48, y, "FEATURED PROJECTS", 15, t["red"], "700", delay=0.5, mono=True, spacing=3))
    card_fills = ["#450a0a", "#7f1d1d", "#991b1b"] if theme == "dark" else ["#fee2e2", "#fecaca", "#fca5a5"]
    for i, proj in enumerate(CFG["projects"]):
        x = 48 + i * 376
        o.append(panel(x, y + 24, 352, 188, t, fill=card_fills[i], delay=0.55 + i*0.15))
        o.append(text(x + 28, y + 82, proj["name"], 23, "#ffffff" if theme == "dark" else "#450a0a",
                      "800", delay=0.65 + i*0.15))
        words, lines, cur = proj["desc"].split(), [], ""
        for wd in words:
            if len(cur) + len(wd) > 30:
                lines.append(cur); cur = wd
            else:
                cur = f"{cur} {wd}".strip()
        lines.append(cur)
        for j, line in enumerate(lines):
            o.append(text(x + 28, y + 122 + j * 28, line, 18,
                          "#fecaca" if theme == "dark" else "#7f1d1d", delay=0.75 + i*0.15))
        p, _ = pill(x + 28, y + 24 + 188 - 52, "AI Platform", t, delay=0.85 + i*0.15,
                    fill="rgba(0,0,0,0.25)", colour="#fecaca" if theme == "dark" else "#7f1d1d")
        o.append(p)

    o.append(text(W // 2, 2148, "Thanks for stopping by — let's build something useful.",
                  19, t["muted"], anchor="middle", delay=1.0, mono=True))
    o.append("</svg>")
    return "\n".join(o)

if __name__ == "__main__":
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    for theme in ("dark", "light"):
        out = assets / f"profile-{theme}.svg"
        out.write_text(build(theme))
        print("wrote", out)
