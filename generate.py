#!/usr/bin/env python3
"""Generate Albi's GitHub profile banners (dark + light SVG).

Green / emerald / dark-green dashboard on a grid-shaded background:
GitHub avatar in a segmented ring, code intro, focus-area graph,
always-active at-a-glance / what-I-work-on cards, contribution squares
and project cards. Edit config.json, then run: python3 generate.py
"""
import base64, json, math, random
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
CFG = json.loads((ROOT / "config.json").read_text())
PORTRAIT = json.loads((ROOT / "portrait_pixels.json").read_text())

THEMES = {
 "dark": dict(bg="#030303", panel="#0a0a0a", panel2="#141414", border="#2a2a2a",
              text="#fafafa", muted="#d4d4d4", grid="#1c1c1c",
              green="#22c55e", emerald="#10b981", bright="#fb923c", deep="#1a0a02",
              code="#050505", bubble="#0a0a0a"),
 "light": dict(bg="#fafafa", panel="#ffffff", panel2="#f5f5f5", border="#d4d4d4",
               text="#0a0a0a", muted="#404040", grid="#e5e5e5",
               green="#16a34a", emerald="#059669", bright="#ea580c", deep="#fff7ed",
               code="#0a0a0a", bubble="#0a0a0a"),
}
GREEN_GRADIENT = [(0, "#052e16"), (0.3, "#166534"), (0.55, "#16a34a"),
                  (0.8, "#22c55e"), (1, "#fdba74")]
FONT = "font-family='Inter Tight, Helvetica, Arial, sans-serif'"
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
            f'fill="{fill or t["panel"]}" stroke="{t["border"]}" stroke-width="2" '
            f'class="fade" style="animation-delay:{delay}s"/>')

def text(x, y, s, size, fill, weight="400", anchor="start", delay=0, mono=False, spacing=None, cls="fade"):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{ls} {MONO if mono else FONT} '
            f'class="{cls}" style="animation-delay:{delay}s">{escape(s)}</text>')

def pill(x, y, label, t, delay=0, color=None):
    w = 30 + len(label) * 8.4
    return (f'<g class="fade" style="animation-delay:{delay}s">'
            f'<rect x="{x}" y="{y}" width="{w:.0f}" height="36" rx="18" '
            f'fill="{t["deep"]}" stroke="{color or t["bright"]}" stroke-width="2"/>'
            f'<text x="{x + w/2:.0f}" y="{y + 24}" font-size="15.5" font-weight="700" '
            f'fill="{color or t["bright"]}" text-anchor="middle" {FONT}>{escape(label)}</text></g>')

def build(theme):
    t = THEMES[theme]
    W, H = 1200, 2020
    avatar = ROOT / "assets" / "avatar.jpg"
    avatar_uri = ("data:image/jpeg;base64," +
                  base64.b64encode(avatar.read_bytes()).decode()) if avatar.exists() else ""
    font_file = ROOT / "assets" / "fonts" / "InterTight-400.woff2"
    font_face = ("@font-face{font-family:'Inter Tight';font-weight:400 800;"
                 "src:url(data:font/woff2;base64," +
                 base64.b64encode(font_file.read_bytes()).decode() +
                 ") format('woff2')}") if font_file.exists() else ""
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">',
         f'<title>{escape(CFG["name"].title())} — {escape(CFG["title"])}</title>',
         "<style>" + font_face + """
.fade{opacity:0;animation:fade .7s ease forwards}
@keyframes fade{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.pop{opacity:0;transform-origin:center;transform-box:fill-box;animation:pop .55s ease forwards}
@keyframes pop{from{opacity:0;transform:scale(.4)}to{opacity:1;transform:scale(1)}}
.spin{transform-origin:center;transform-box:fill-box;animation:spin 24s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.spinrev{transform-origin:center;transform-box:fill-box;animation:spinrev 36s linear infinite}
@keyframes spinrev{to{transform:rotate(-360deg)}}
.drop{opacity:0;animation:drop 3.6s ease-in-out infinite}
@keyframes drop{0%{opacity:0;transform:translateY(-26px)}18%{opacity:1;transform:none}82%{opacity:1}100%{opacity:.25}}
.pulse{stroke-dasharray:1400;stroke-dashoffset:1400;animation:pulse 4.5s ease-in-out infinite}
@keyframes pulse{0%{stroke-dashoffset:1400}55%{stroke-dashoffset:0}100%{stroke-dashoffset:-1400}}
.bar{transform-origin:left center;transform-box:fill-box;animation:bar 3.2s ease-in-out infinite alternate}
@keyframes bar{from{transform:scaleX(.55)}to{transform:scaleX(1)}}
.grow{transform-origin:bottom center;transform-box:fill-box;animation:grow 2.8s ease-in-out infinite alternate}
@keyframes grow{from{transform:scaleY(.72)}to{transform:scaleY(1)}}
.blink{animation:blink 1.1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
.glow{animation:glow 2.4s ease-in-out infinite alternate}
@keyframes glow{from{opacity:.45}to{opacity:1}}
</style>""",
         f'<defs><pattern id="gridbg" width="36" height="36" patternUnits="userSpaceOnUse">'
         f'<path d="M36 0H0V36" fill="none" stroke="{t["grid"]}" stroke-width="1" opacity="0.55"/></pattern></defs>',
         f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
         f'<rect width="{W}" height="{H}" fill="url(#gridbg)"/>']

    # ---------- hero: animated contribution grid at the top ----------
    o.append(panel(48, 48, 1104, 430, t, delay=0))
    cx, cy, r = 232, 252, 112
    o.append(f'<defs><clipPath id="face"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath></defs>')
    # pixelated portrait, background removed, green squares only
    grid = PORTRAIT["grid"]; step = (2 * r) / grid
    for ri, row in enumerate(PORTRAIT["pixels"]):
        for ci, (lum, alpha) in enumerate(row):
            if not alpha:
                continue
            shade = gradient(GREEN_GRADIENT, 0.30 + (lum / 255) ** 1.05 * 0.70)
            o.append(f'<rect x="{cx - r + ci*step:.1f}" y="{cy - r + ri*step:.1f}" '
                     f'width="{step - 0.7:.1f}" height="{step - 0.7:.1f}" rx="1" fill="{shade}" '
                     f'clip-path="url(#face)" class="pop" style="animation-delay:{0.2 + (ri + ci) * 0.012:.2f}s"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["emerald"]}" stroke-width="3"/>')
    o.append(f'<g class="spin"><circle cx="{cx}" cy="{cy}" r="{r+17}" fill="none" stroke="{"#ef4444"}" '
             f'stroke-width="7" stroke-dasharray="28 15" stroke-linecap="round"/></g>')
    for i, label in enumerate(["AI", "ML", "GenAI", "RAG"]):
        ang = math.radians(45 + i * 90)
        bx, by = cx + (r + 36) * math.cos(ang), cy + (r + 36) * math.sin(ang)
        o.append(f'<g class="pop" style="animation-delay:{0.5 + i*0.15}s">'
                 f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="27" fill="{t["bubble"]}" stroke="{"#ef4444"}" stroke-width="2"/>'
                 f'<text x="{bx:.0f}" y="{by + 5:.0f}" font-size="14" font-weight="800" fill="{"#ef4444"}" '
                 f'text-anchor="middle" {FONT}>{label}</text></g>')
    o.append(text(430, 168, CFG["name"].title(), 62, t["text"], "800", delay=0.25, spacing=-2.5))
    o.append(text(432, 206, f'@{CFG["username"]}', 21, "#ef4444", "700", delay=0.4, mono=True))
    o.append(text(432, 238, CFG["title"], 22, t["green"], "700", delay=0.48))
    o.append(text(432, 278, "Building AI products that turn messy data into useful decisions.",
                  20, t["muted"], delay=0.55))
    o.append(pill(432, 304, "● " + CFG["status"], t, delay=0.7, color="#ef4444"))
    o.append(text(432, 372, "$ whoami → Albi Sebastian, AI Engineer", 18, "#ef4444",
                  delay=0.85, mono=True))
    o.append(f'<rect x="880" y="356" width="11" height="20" fill="{"#ef4444"}" class="blink"/>')

    # ---------- code intro (quick-intro chat removed) ----------
    y = 510
    o.append(panel(48, y, 1104, 300, t, fill=t["code"], delay=0.2))
    for i, c in enumerate(["#22c55e", "#10b981", "#fb923c"]):
        o.append(f'<circle cx="{88 + i*26}" cy="{y + 38}" r="7" fill="{c}"/>')
    o.append(text(88, y + 82, "about_me.py", 15, "#d4d4d4", delay=0.3, mono=True))
    left = [("class ", "#fb923c", "AlbiSebastian", "#ecfdf5", ":"),
            ("    role = ", "#d4d4d4", '"AI Engineer"', "#fdba74", ""),
            ("    degree = ", "#d4d4d4", '"CSE Graduate"', "#fdba74", ""),
            ("    experience = ", "#d4d4d4", '"AI Intern / Trainee"', "#fdba74", ""),
            ("    open_to_work = ", "#d4d4d4", "True", "#fb923c", "")]
    right = [("    focus = [", "#d4d4d4", '"AI/ML", "GenAI",', "#fdba74", ""),
             ("             ", "#d4d4d4", '"Doc Intelligence",', "#fdba74", ""),
             ("             ", "#d4d4d4", '"Full-stack AI", "Training Data"]', "#fdba74", ""),
             ("    building = [", "#d4d4d4", '"Recruiter Platform",', "#fdba74", ""),
             ("                ", "#d4d4d4", '"Document Intelligence", "Training Data"]', "#fdba74", "")]
    for col, lines in enumerate([left, right]):
        x = 88 if col == 0 else 620
        for i, (a, ca, b, cb, tail) in enumerate(lines):
            o.append(f'<text x="{x}" y="{y + 132 + i*34}" font-size="18.5" {MONO} class="fade" '
                     f'style="animation-delay:{0.45 + i*0.15 + col*0.2}s">'
                     f'<tspan fill="{ca}">{escape(a)}</tspan><tspan fill="{cb}">{escape(b)}</tspan>'
                     f'<tspan fill="#d4d4d4">{escape(tail)}</tspan></text>')

    # ---------- focus-area graph (instead of bubbles) ----------
    y = 842
    o.append(panel(48, y, 1104, 360, t, delay=0.25))
    o.append(text(84, y + 52, "FOCUS AREAS · GRAPH", 15, t["bright"], "700", delay=0.35, mono=True, spacing=3))
    base = y + 292
    for i in range(5):
        gy2 = base - i * 52
        o.append(f'<line x1="110" y1="{gy2}" x2="1110" y2="{gy2}" stroke="{t["grid"]}" stroke-width="1.5"/>')
    heights = [196, 224, 178, 150, 166]
    shades = ["#22c55e", "#10b981", "#f97316", "#ef4444", "#f59e0b"]
    pts = []
    for i, (label, hgt, shade) in enumerate(zip(CFG["focus"], heights, shades)):
        bx = 160 + i * 196
        o.append(f'<rect x="{bx}" y="{base - hgt}" width="104" height="{hgt}" rx="10" fill="{shade}" '
                 f'class="grow" style="animation-delay:{i*0.35}s"/>')
        pts.append(f"{bx + 52},{base - hgt - 14}")
        words = label.split()
        mid = (len(words) + 1) // 2
        for j, line in enumerate([" ".join(words[:mid]), " ".join(words[mid:])]):
            if line:
                o.append(text(bx + 52, base + 30 + j * 22, line, 16.5, t["text"], "700",
                              anchor="middle", delay=0.5 + i*0.12))
    o.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{t["bright"]}" stroke-width="4" '
             f'stroke-linejoin="round" stroke-linecap="round" class="pulse"/>')
    for i, p in enumerate(pts):
        px, py = p.split(",")
        o.append(f'<circle cx="{px}" cy="{py}" r="8" fill="{t["bg"]}" stroke="{t["bright"]}" '
                 f'stroke-width="4" class="glow" style="animation-delay:{i*0.4}s"/>')

    # ---------- at a glance + what I work on (always active) ----------
    y = 1234
    o.append(panel(48, y, 540, 330, t, delay=0.3))
    o.append(text(84, y + 52, "AT A GLANCE", 15, t["bright"], "700", delay=0.4, mono=True, spacing=3))
    rows = [("AI platforms built", "3"), ("Focus areas", "5"),
            ("Background", "CSE"), ("Experience", "AI Intern / Trainee"),
            ("Status", "Open to roles")]
    for i, (k, v) in enumerate(rows):
        ry = y + 104 + i * 46
        o.append(text(84, ry, k, 19, t["muted"], delay=0.5 + i*0.1))
        o.append(text(552, ry, v, 19, t["text"], "800", anchor="end", delay=0.5 + i*0.1))
        o.append(f'<rect x="84" y="{ry + 12}" width="{468 * (0.95 - i*0.12):.0f}" height="6" rx="3" '
                 f'fill="{shades[i]}" class="bar" style="animation-delay:{i*0.4}s"/>')
    o.append(panel(612, y, 540, 330, t, delay=0.4))
    o.append(text(648, y + 52, "WHAT I WORK ON", 15, t["bright"], "700", delay=0.5, mono=True, spacing=3))
    dcx, dcy, dr = 762, y + 196, 92
    o.append('<g class="spinrev">')
    for i, shade in enumerate(shades):
        a0 = math.radians(-90 + i * 72 + 2); a1 = math.radians(-90 + (i + 1) * 72 - 2)
        x0, y0 = dcx + dr * math.cos(a0), dcy + dr * math.sin(a0)
        x1, y1 = dcx + dr * math.cos(a1), dcy + dr * math.sin(a1)
        o.append(f'<path d="M {x0:.1f} {y0:.1f} A {dr} {dr} 0 0 1 {x1:.1f} {y1:.1f}" fill="none" '
                 f'stroke="{shade}" stroke-width="36"/>')
    o.append("</g>")
    o.append(text(dcx, dcy + 10, "AI", 36, t["text"], "800", anchor="middle", delay=0.7, cls="glow"))
    for i, (label, shade) in enumerate(zip(CFG["focus"], shades)):
        ly = y + 116 + i * 42
        o.append(f'<rect x="902" y="{ly - 15}" width="18" height="18" rx="5" fill="{shade}" '
                 f'class="glow" style="animation-delay:{i*0.45}s"/>')
        o.append(text(932, ly, label, 18, t["text"], "600", delay=0.6 + i*0.1))

    # ---------- contribution squares ----------
    y = 1596
    o.append(panel(48, y, 1104, 240, t, delay=0.35))
    o.append(text(84, y + 50, "CONTRIBUTION SQUARES", 15, t["bright"], "700", delay=0.45, mono=True, spacing=3))
    o.append(text(1116, y + 50, "building in public", 16, t["muted"], anchor="end", delay=0.5, mono=True))
    rng = random.Random(23)
    cols, rows_n, cell, gap = 52, 5, 16, 4.4
    gx, gy = 84, y + 76
    for c in range(cols):
        for r in range(rows_n):
            v = rng.random() ** 1.6
            shade = gradient(GREEN_GRADIENT, 0.08 + v * 0.92)
            o.append(f'<rect x="{gx + c*(cell+gap):.1f}" y="{gy + r*(cell+gap):.1f}" width="{cell}" '
                     f'height="{cell}" rx="4" fill="{shade}" class="drop" '
                     f'style="animation-delay:{c*0.045 + r*0.08:.2f}s"/>')
    o.append(text(84, y + 214, "Less → More", 14, t["muted"], delay=0.7, mono=True))

    # ---------- projects ----------
    y = 1868
    o.append(text(48, y, "FEATURED PROJECTS", 15, t["bright"], "700", delay=0.45, mono=True, spacing=3))
    card_fills = ["#0a0a0a", "#0a0a0a", "#0a0a0a"]
    for i, proj in enumerate(CFG["projects"]):
        x = 48 + i * 376
        o.append(panel(x, y + 22, 352, 104, t, fill=card_fills[i], delay=0.5 + i*0.14))
        o.append(text(x + 26, y + 66, proj["name"], 21, ["#fb923c", "#fb923c", "#f87171"][i], "800", delay=0.6 + i*0.14))
        o.append(text(x + 26, y + 98, proj["desc"], 16.5, "#d4d4d4", delay=0.7 + i*0.14))
    o.append("</svg>")
    return "\n".join(o)

if __name__ == "__main__":
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    for theme in ("dark", "light"):
        out = assets / f"profile-{theme}.svg"
        out.write_text(build(theme))
        print("wrote", out)
