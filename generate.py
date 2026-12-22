#!/usr/bin/env python3
"""Generate an animated contribution-squares GitHub profile banner.

Edit config.json, then run:  python3 generate.py
Outputs assets/profile-dark.svg and assets/profile-light.svg.
Pure standard library; the SVGs use SMIL animation, which GitHub renders.
"""
import json, random
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
CFG = json.loads((ROOT / "config.json").read_text())

# 5x7 pixel font (only the glyphs a name is likely to need, plus digits)
FONT = {
"A":["01110","10001","10001","11111","10001","10001","10001"],
"B":["11110","10001","10001","11110","10001","10001","11110"],
"C":["01110","10001","10000","10000","10000","10001","01110"],
"D":["11100","10010","10001","10001","10001","10010","11100"],
"E":["11111","10000","10000","11110","10000","10000","11111"],
"F":["11111","10000","10000","11110","10000","10000","10000"],
"G":["01110","10001","10000","10111","10001","10001","01111"],
"H":["10001","10001","10001","11111","10001","10001","10001"],
"I":["01110","00100","00100","00100","00100","00100","01110"],
"J":["00111","00010","00010","00010","00010","10010","01100"],
"K":["10001","10010","10100","11000","10100","10010","10001"],
"L":["10000","10000","10000","10000","10000","10000","11111"],
"M":["10001","11011","10101","10101","10001","10001","10001"],
"N":["10001","11001","10101","10011","10001","10001","10001"],
"O":["01110","10001","10001","10001","10001","10001","01110"],
"P":["11110","10001","10001","11110","10000","10000","10000"],
"Q":["01110","10001","10001","10001","10101","10010","01101"],
"R":["11110","10001","10001","11110","10100","10010","10001"],
"S":["01111","10000","10000","01110","00001","00001","11110"],
"T":["11111","00100","00100","00100","00100","00100","00100"],
"U":["10001","10001","10001","10001","10001","10001","01110"],
"V":["10001","10001","10001","10001","10001","01010","00100"],
"W":["10001","10001","10001","10101","10101","10101","01010"],
"X":["10001","01010","00100","00100","00100","01010","10001"],
"Y":["10001","01010","00100","00100","00100","00100","00100"],
"Z":["11111","00001","00010","00100","01000","10000","11111"],
"0":["01110","10001","10011","10101","11001","10001","01110"],
"1":["00100","01100","00100","00100","00100","00100","01110"],
"2":["01110","10001","00001","00110","01000","10000","11111"],
"3":["11111","00010","00100","00010","00001","10001","01110"],
"4":["00010","00110","01010","10010","11111","00010","00010"],
"5":["11111","10000","11110","00001","00001","10001","01110"],
"6":["00110","01000","10000","11110","10001","10001","01110"],
"7":["11111","00001","00010","00100","01000","01000","01000"],
"8":["01110","10001","10001","01110","10001","10001","01110"],
"9":["01110","10001","10001","01111","00001","00010","01100"],
" ":["00000"]*7,
".":["00000","00000","00000","00000","00000","01100","01100"],
"-":["00000","00000","00000","01110","00000","00000","00000"],
"_":["00000","00000","00000","00000","00000","00000","11111"],
}

THEMES = {
 "dark":  dict(bg="#0d1117", panel="#161b22", border="#30363d", text="#e6edf3",
               muted="#8b949e", faint="#21262d",
               squares=["#450a0a", "#991b1b", "#dc2626", "#ef4444", "#fca5a5"]),
 "light": dict(bg="#ffffff", panel="#f6f8fa", border="#d0d7de", text="#1f2328",
               muted="#59636e", faint="#eaeef2",
               squares=["#fee2e2", "#fecaca", "#f87171", "#ef4444", "#b91c1c"]),
}

def rect(x, y, s, fill, delay=None, opacity=1):
    anim = ""
    if delay is not None:
        anim = (f'<animate attributeName="opacity" values="0;{opacity}" '
                f'begin="{delay:.2f}s" dur="0.35s" fill="freeze"/>')
        opacity = 0
    return (f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="2" '
            f'fill="{fill}" opacity="{opacity}">{anim}</rect>')

def text(x, y, s, size, fill, anchor="start", weight="normal", delay=None):
    anim = ""
    opacity = 1
    if delay is not None:
        anim = (f'<animate attributeName="opacity" values="0;1" '
                f'begin="{delay:.2f}s" dur="0.5s" fill="freeze"/>')
        opacity = 0
    return (f'<text x="{x}" y="{y}" font-family="ui-monospace,Menlo,Consolas,monospace" '
            f'font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" opacity="{opacity}">{escape(s)}{anim}</text>')

def gradient(stops, v):
    """Interpolate a hex colour through [(pos, '#rrggbb'), ...] at v in 0..1."""
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if v <= p1:
            f = 0 if p1 == p0 else (v - p0) / (p1 - p0)
            rgb = [round(int(c0[i:i+2], 16) + f * (int(c1[i:i+2], 16) - int(c0[i:i+2], 16)))
                   for i in (1, 3, 5)]
            return "#%02x%02x%02x" % tuple(rgb)
    return stops[-1][1]

RED_GRADIENT = {
 "dark":  [(0, "#120202"), (0.25, "#450a0a"), (0.45, "#7f1d1d"),
           (0.65, "#dc2626"), (0.82, "#f87171"), (1, "#fecaca")],
 "light": [(0, "#450a0a"), (0.3, "#991b1b"), (0.55, "#dc2626"),
           (0.8, "#f87171"), (1, "#fee2e2")],
}

def build(theme_name):
    t = THEMES[theme_name]
    W, H = 1200, 880
    portrait_file = ROOT / "portrait_pixels.json"
    portrait = json.loads(portrait_file.read_text()) if portrait_file.exists() else None
    rng = random.Random(42)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>']

    # faint contribution-grid backdrop, a few squares lit
    for gx in range(28, W - 20, 26):
        for gy in range(24, H - 20, 26):
            r = rng.random()
            if r > 0.965:
                out.append(rect(gx, gy, 17, rng.choice(t["squares"][1:]),
                                delay=rng.uniform(0, 2.5), opacity=0.55))
            elif r > 0.75:
                out.append(rect(gx, gy, 17, t["faint"], opacity=0.7))

    who = "$ whoami" + (f"  ·  @{CFG['username']}" if CFG.get("username") else "")
    out.append(text(64, 74, who, 19, t["muted"], delay=0.1))

    # name in lit squares, lighting up left to right
    name = CFG["name"].upper()
    cell, gap = 17, 6
    letter_w = 5 * (cell + gap)
    total = len(name) * letter_w + max(0, len(name) - 1) * 16 - gap
    scale = min(1.0, (740 if portrait else 1050) / total) if total else 1
    cell, gap = cell * scale, gap * scale
    letter_w = 5 * (cell + gap)
    x0, y0, idx = 64, 104, 0
    for li, ch in enumerate(name):
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            for col in range(5):
                x = x0 + li * (letter_w + 16 * scale) + col * (cell + gap)
                y = y0 + row * (cell + gap)
                if glyph[row][col] == "1":
                    shade = t["squares"][2 + (idx % 3)]
                    out.append(rect(round(x,1), round(y,1), round(cell,1), shade,
                                    delay=0.25 + idx * 0.035))
                    idx += 1
                else:
                    out.append(rect(round(x,1), round(y,1), round(cell,1),
                                    t["faint"], opacity=0.65))

    name_bottom = y0 + 7 * (cell + gap)
    out.append(text(64, name_bottom + 46, CFG["title"], 27, t["text"], weight="bold", delay=1.5))
    out.append(text(64, name_bottom + 82, CFG["tagline"], 19, t["muted"], delay=1.7))
    out.append(text(64, name_bottom + 112, "● " + CFG["status"], 17,
                    t["squares"][3], delay=1.9))

    # pixel-replica portrait beside the name, built from portrait_pixels.json
    if portrait:
        grid = portrait["grid"]
        px, py0, size = 872, 64, 264
        out.append(f'<rect x="{px-10}" y="{py0-10}" width="{size+20}" height="{size+44}" rx="12" '
                   f'fill="{t["panel"]}" stroke="{t["border"]}"/>')
        step = size / grid
        for r, row in enumerate(portrait["luminance"]):
            for c, lum in enumerate(row):
                shade = gradient(RED_GRADIENT[theme_name], (lum / 255) ** 1.08)
                out.append(rect(round(px + c * step, 1), round(py0 + r * step, 1),
                                round(step - 0.7, 1), shade,
                                delay=0.3 + (r + c) * 0.018))
        out.append(text(px + size / 2, py0 + size + 26, "pixel replica · squares only",
                        13, t["muted"], anchor="middle", delay=2.2))

    # about panel, git-log style
    py = name_bottom + 140
    if portrait:
        py = max(py, 384)
    out.append(f'<rect x="64" y="{py}" width="1072" height="118" rx="10" '
               f'fill="{t["panel"]}" stroke="{t["border"]}"/>')
    out.append(text(88, py + 34, "about  ·  git log --oneline", 16, t["muted"], delay=2.0))
    for i, line in enumerate(CFG["about"][:3]):
        out.append(rect(88, py + 52 + i * 24, 11, t["squares"][2 + i % 3], delay=2.1 + i * 0.15))
        out.append(text(112, py + 63 + i * 24, line, 17, t["text"], delay=2.1 + i * 0.15))

    # focus chips
    fy = py + 152
    out.append(text(64, fy, "focus", 16, t["muted"], delay=2.5))
    cx = 64
    for i, item in enumerate(CFG["focus"]):
        w = 34 + len(item) * 10.5
        if cx + w > W - 64:
            cx, fy = 64, fy + 48
        out.append(f'<rect x="{cx}" y="{fy + 12}" width="{w:.0f}" height="36" rx="8" '
                   f'fill="{t["panel"]}" stroke="{t["border"]}"/>')
        out.append(rect(cx + 12, fy + 24, 12, t["squares"][1 + i % 4], delay=2.6 + i * 0.12))
        out.append(text(cx + 34, fy + 36, item, 16, t["text"], delay=2.6 + i * 0.12))
        cx += w + 14

    # project cards
    cy = fy + 84
    out.append(text(64, cy, "projects  ·  gh repo list --limit 3", 16, t["muted"], delay=3.1))
    card_w = (1072 - 28) / 3
    for i, p in enumerate(CFG["projects"][:3]):
        x = 64 + i * (card_w + 14)
        out.append(f'<rect x="{x:.0f}" y="{cy + 16}" width="{card_w:.0f}" height="104" rx="10" '
                   f'fill="{t["panel"]}" stroke="{t["border"]}"/>')
        # little 4x4 pixel motif per card
        motif = random.Random(100 + i)
        for r in range(4):
            for c in range(4):
                if motif.random() > 0.45:
                    out.append(rect(round(x + 18 + c * 15), cy + 34 + r * 15, 11,
                                    t["squares"][1 + (r + c) % 4],
                                    delay=3.2 + i * 0.2 + (r * 4 + c) * 0.03))
        out.append(text(x + 92, cy + 56, p["name"], 17, t["text"], weight="bold", delay=3.3 + i * 0.2))
        words, lines, cur = p["desc"].split(), [], ""
        for wd in words:
            if len(cur) + len(wd) > 26:
                lines.append(cur); cur = wd
            else:
                cur = (cur + " " + wd).strip()
        lines.append(cur)
        for j, ln in enumerate(lines[:3]):
            out.append(text(x + 92, cy + 80 + j * 20, ln, 14, t["muted"], delay=3.4 + i * 0.2))

    # contribution strip along the bottom
    sy = H - 52
    rng2 = random.Random(7)
    for i, gx in enumerate(range(64, W - 70, 24)):
        shade = t["squares"][rng2.randrange(len(t["squares"]))]
        out.append(rect(gx, sy, 16, shade, delay=3.6 + i * 0.03, opacity=0.9))

    out.append("</svg>")
    return "\n".join(out)

if __name__ == "__main__":
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    for theme in THEMES:
        path = assets / f"profile-{theme}.svg"
        path.write_text(build(theme))
        print("wrote", path)
