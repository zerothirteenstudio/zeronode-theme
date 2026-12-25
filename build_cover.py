"""Draws the theme's cover from tokens.json, and its directory thumbnail from the window pictures.

Usage, from this folder: python3 build_cover.py [name] [tagline]
Writes images/cover-dark.png and images/cover-light.png (960 by 300, drawn at
twice the size) and screenshot.png (512 by 288, the size Obsidian's directory
recommends): images/window-dark.png and images/window-light.png, split across the
note so both modes show. The name may hold a "|" where it breaks onto a second line.
Needs Google Chrome (set CHROME to its path) to turn the pages into PNG files.
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOKENS = os.path.join(HERE, 'tokens.json')
OUT = os.path.join(HERE, 'images')
NAME = sys.argv[1] if len(sys.argv) > 1 else 'Zeronode'
TAG = sys.argv[2] if len(sys.argv) > 2 else 'A theme for Obsidian, built for working in. Dark and light.'
CHROME = os.environ.get('CHROME', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')

T = json.load(open(TOKENS))
COL = {c['name']: c['value'] for c in T['color']['tokens']}
FAM = T['type']['families']
def val(name, mode):
    v = COL[name]
    return v[mode] if isinstance(v, dict) else v

# A task board, as on the design system's cover: four columns 104 wide with 8px
# gutters, cards of unequal height, the lead slab and the last card bled off the
# edges. Twelve marks are cut out of the lead slab; the wide card carries the
# five status colours, because in this theme colour means status.
BLOCKS = [('violet-strong', 16, -8, 104, 216), ('status-done', 16, 216, 104, 40),
          ('lavender', 128, 40, 104, 96), ('violet-soft', 128, 144, 104, 112),
          ('violet-soft', 240, 16, 104, 56), ('lavender', 240, 192, 104, 64),
          ('violet-strong', 352, 192, 136, 64)]
WIDE = (240, 80, 248, 104)
STATUS = ['status-open', 'status-progress', 'status-waiting', 'status-done', 'status-high']

def art(mode):
    s = []
    for name, x, y, w, h in BLOCKS:
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{val(name, mode)}"/>')
    x, y, w, h = WIDE
    s.append(f'<rect x="{x + .5}" y="{y + .5}" width="{w}" height="{h - 1}" rx="6" fill="{val("card", mode)}" stroke="{val("line-strong", mode)}"/>')
    for row in range(4):
        for col in range(3):
            s.append(f'<circle cx="{36 + 16 * col}" cy="{28 + 16 * row}" r="4" fill="{val("page", mode)}"/>')
    for i, name in enumerate(STATUS):
        s.append(f'<circle cx="{260 + 16 * i}" cy="104" r="4" fill="{val(name, mode)}"/>')
    return '\n'.join(s)

def page(mode, w, h, art_box, name_px, tag_px, pad):
    ax, ay, scale = art_box
    lines = '<br>'.join(NAME.split('|'))
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><style>
html, body {{ margin: 0; }}
body {{ width: {w}px; height: {h}px; overflow: hidden; position: relative; background: {val('page', mode)}; font-family: {FAM['sans']}; -webkit-font-smoothing: antialiased; }}
svg {{ position: absolute; left: {ax}px; top: {ay}px; width: {480 * scale}px; height: {300 * scale}px; overflow: visible; }}
.words {{ position: absolute; left: {pad}px; bottom: {pad}px; }}
.name {{ margin: 0; font-family: {FAM['display']}; font-size: {name_px}px; line-height: .95; font-weight: 500; letter-spacing: -.01em; color: {val('ink-bright', mode)}; white-space: nowrap; }}
.tag {{ margin: {round(name_px * .15)}px 0 0 {round(name_px * .04)}px; font-size: {tag_px}px; line-height: 1.4; color: {val('ink-2', mode)}; white-space: nowrap; }}
</style></head><body>
<svg viewBox="0 0 480 300" aria-hidden="true">
{art(mode)}
</svg>
<div class="words"><h1 class="name">{lines}</h1><p class="tag">{TAG}</p></div>
</body></html>'''

def split():
    """The same window in dark and in light, cut on a slant that crosses the note."""
    img = lambda mode, cls='': f'<img class="{cls}" alt="" src="file://{OUT}/window-{mode}.png">'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><style>
body {{ margin: 0; width: 512px; height: 288px; overflow: hidden; position: relative; }}
img {{ position: absolute; left: -4px; top: 0; width: 640px; }}
.light {{ clip-path: polygon(352px 0, 640px 0, 640px 400px, 232px 400px); }}
</style></head><body>{img('dark')}{img('light', 'light')}</body></html>'''

def shoot(html, w, h, scale, out):
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False) as f:
        f.write(html); src = f.name
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', f'--force-device-scale-factor={scale}',
                    f'--window-size={w},{h}', f'--screenshot={out}', 'file://' + src], capture_output=True, timeout=120)
    os.unlink(src)

os.makedirs(OUT, exist_ok=True)
for mode in ('dark', 'light'):
    # The cover, 960 by 300 drawn at twice the size.
    shoot(page(mode, 960, 300, (480, 0, 1), 80, 14, 32), 960, 300, 2, os.path.join(OUT, f'cover-{mode}.png'))
# The directory thumbnail, at the size the directory recommends.
shoot(split(), 512, 288, 1, os.path.join(HERE, 'screenshot.png'))
print('wrote screenshot.png, images/cover-dark.png, images/cover-light.png')
