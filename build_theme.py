"""Builds the Obsidian theme from the design system's tokens.json.

usage: build_theme.py <tokens.json> <out dir> <theme name> [edition.json]

Without an edition file it builds the public edition: no mark beside the vault's
name, a graph legend that stays off until its owner names it, and Inter packed in.
An edition file fits the theme to one vault. Every key is optional:
  "mark"    an SVG drawn beside the vault's name, with "{ink}" where it takes the text colour
  "legend"  up to seven names for the graph's colour groups, always shown
  "fonts"   false leaves Inter out, for a vault whose devices all have Helvetica Neue
"""
import base64, json, sys, os

VERSION = '0.3.0'
HERE = os.path.dirname(os.path.abspath(__file__))
TOK = json.load(open(sys.argv[1])); OUT = sys.argv[2]; NAME = sys.argv[3]
EDITION = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
C = {c['name']: c['value'] for c in TOK['color']['tokens']}
def val(n, theme): return C[n][theme] if isinstance(C[n], dict) else C[n]
def rgb(h):
    h = h.lstrip('#'); return ', '.join(str(int(h[i:i+2], 16)) for i in (0, 2, 4))
STY = {s['name']: dict(s, group=g['family']) for g in TOK['type']['groups'] for s in g['styles']}
def fam(n): return STY[n].get('family') or STY[n]['group']
FAM = TOK['type']['families']
SIZE = {t['name']: t['value'] for fam in ('spacing', 'radius', 'size') for t in TOK[fam]['tokens']}
SHADOW = TOK['shadow']['tokens'][0]['value']
def css_len(v):
    """A length in em means "times the note text size": an em would change with each heading's own size."""
    return f"calc(var(--font-text-size) * {v[:-2]})" if v.endswith('em') and not v.endswith('rem') else v
body_px = float(STY['body']['fontSize'].replace('px', ''))
def em(name): return f"{float(STY[name]['fontSize'].replace('px', '')) / body_px:.4f}em"

def chrome(theme): return ''.join(f'\t--wb-{n}: {val(n, theme)};\n' for n in C if n.startswith('chrome-') and val(n, theme) != val(n, 'dark'))
THEMED = [n for n in C if not n.startswith(('chrome-', 'graph-')) and n not in ('violet-strong', 'violet', 'violet-soft', 'lavender', 'on-primary')]
def themed(theme): return ''.join(f'\t--wb-{n}: {val(n, theme)};\n' for n in THEMED)
def palette(theme):
    m = {'red': 'status-high', 'orange': 'status-waiting', 'yellow': 'status-waiting', 'green': 'status-done', 'cyan': 'status-done', 'blue': 'accent-mark', 'purple': 'accent-text', 'pink': 'status-progress'}
    return ''.join(f'\t--color-{k}: {val(v, theme)};\n\t--color-{k}-rgb: {rgb(val(v, theme))};\n' for k, v in m.items())

FRAME = ':is(.workspace-ribbon, .workspace-split.mod-left-split, .workspace-split.mod-right-split, .workspace-drawer, .mobile-navbar, .status-bar)'
GRAPH = '.workspace-leaf-content:is([data-type="graph"], [data-type="localgraph"])'

def svg(body): return "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.75' stroke-linecap='round' stroke-linejoin='round'>" + body + "</svg>\")"
ICON_FOLDER = svg("<path d='M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z'/>")
ICON_OPEN = svg("<path d='m6 14 1.5-2.9A2 2 0 0 1 9.24 10H20a2 2 0 0 1 1.94 2.5l-1.54 6a2 2 0 0 1-1.95 1.5H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H18a2 2 0 0 1 2 2v2'/>")
ICON_FILE = svg("<path d='M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z'/><path d='M14 2v4a2 2 0 0 0 2 2h4'/>")
def glyph(body): return "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'>" + body + "</svg>\")"
G_CHECK = glyph("<path d='m3.5 8.5 3 3 6-7' fill='none' stroke='black' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'/>")
G_DASH = glyph("<path d='M4.5 8h7' fill='none' stroke='black' stroke-width='2.2' stroke-linecap='round'/>")
G_DOTS = glyph("<circle cx='5' cy='8' r='1.3'/><circle cx='8' cy='8' r='1.3'/><circle cx='11' cy='8' r='1.3'/>")
G_NEXT = glyph("<path d='M6.5 4.5 10 8l-3.5 3.5' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/>")
G_PREV = glyph("<path d='M9.5 4.5 6 8l3.5 3.5' fill='none' stroke='black' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/>")
G_BANG = glyph("<path d='M8 3.6v5.2' fill='none' stroke='black' stroke-width='2.2' stroke-linecap='round'/><circle cx='8' cy='12' r='1.3'/>")
def mark(theme):
    ink = '#f4f4f4' if theme == 'dark' else val('ink-bright', 'light')
    return 'url("data:image/svg+xml;utf8,' + EDITION['mark'].replace('{ink}', ink).replace('#', '%23') + '")'
MARK_CSS = '' if 'mark' not in EDITION else f'''/* the mark, once, beside the vault name */
.workspace-sidedock-vault-profile .workspace-drawer-vault-name::before {{
	content: "";
	display: inline-block;
	width: 23px;
	height: 16px;
	margin-inline-end: var(--wb-space-2);
	vertical-align: -3px;
	background: {mark('dark')} center / contain no-repeat;
}}

.theme-light .workspace-sidedock-vault-profile .workspace-drawer-vault-name::before {{
	background-image: {mark('light')};
}}

'''

# The graph legend: one row for each colour group that has a name. A row is built from
# its name, and a custom property built from a missing one is void, so a group nobody
# has named leaves neither a dot nor a gap.
GROUPS = [('rules', 'Rose'), ('decisions', 'Lavender'), ('knowledge', 'Turquoise'), ('projects', 'Violet'), ('offerings', 'Amber'), ('stack', 'White'), ('working', 'Grey')]
def dot(n): return "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='16' height='9'><circle cx='4' cy='4.5' r='3.75' fill='%23" + val('graph-' + n, 'dark').lstrip('#') + "'/></svg>\")"
def css_str(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'
ROWS = ''.join(f'\t--wb-legend-row-{i}: {dot(n)} var(--zeronode-legend-{i}) "\\A";\n' for i, (n, _) in enumerate(GROUPS, 1))
LEGEND = EDITION.get('legend')
LEGEND_SCOPE = '' if LEGEND else 'body.zeronode-legend '
LEGEND_NAMES = 'body {\n' + ''.join(f'\t--zeronode-legend-{i}: {css_str(s)};\n' for i, s in enumerate(LEGEND, 1)) + '}\n\n' if LEGEND else ''
# a name that was typed and then deleted is empty, not missing; this voids its row too
LEGEND_EMPTY = '' if LEGEND else ''.join(f'@container style(--zeronode-legend-{i}:) {{\n\t{LEGEND_SCOPE}.workspace-leaf-content[data-type="graph"] .view-content::after {{\n\t\t--wb-legend-row-{i}: ;\n\t}}\n}}\n\n' for i in range(1, 8))
SETTINGS = '' if LEGEND else f'''/* @settings

name: {NAME}
id: zeronode
settings:
    -
        id: zeronode-legend
        title: Graph legend
        description: Name the colour groups in a corner of the graph
        type: class-toggle
        default: false
''' + ''.join(f'''    -
        id: zeronode-legend-{i}
        title: "{label} group"
        description: "The name beside {val('graph-' + n, 'dark')}. Leave it empty to leave the row out."
        type: variable-text
        default: ''
        quotes: true
''' for i, (n, label) in enumerate(GROUPS, 1)) + '\n*/\n\n'

# Inter, trimmed (fonts/build_font.py), for devices without Helvetica Neue
PACKED = EDITION.get('fonts', True)
FONT_FACE = '' if not PACKED else '''@font-face {
	font-family: "Zeronode Inter";
	font-style: normal;
	font-weight: 400 700;
	src: url("data:font/woff2;base64,''' + base64.b64encode(open(os.path.join(HERE, 'fonts', 'inter-trimmed.woff2'), 'rb').read()).decode() + '''") format("woff2");
}

'''
FONT_NOTE = '''Neue Haas Grotesk and Fira Code are used when they are installed on the device,
   and Helvetica Neue on Apple devices. Everywhere else the text is set in Inter, which
   is packed at the end of this file: Copyright 2016 The Inter Project Authors
   (https://github.com/rsms/inter), SIL Open Font License 1.1, https://openfontlicense.org''' if PACKED else '''Fonts are not packed in this edition: Neue Haas Grotesk and Fira Code are used when
   they are installed on the device; otherwise Helvetica Neue and the system mono.'''

SHORT = ['type', 'domain', 'status', 'last_reviewed', 'layer', 'applies_to', 'kind', 'visibility', 'category', 'effort', 'phase', 'version', 'license', 'role', 'date', 'priority', 'due', 'scheduled', 'sourcing']
SHORT_SEL = ', '.join(f'[data-property-key="{k}"]' for k in SHORT)
WARN = ', '.join(f'[data-callout="{k}"]' for k in ['warning', 'caution', 'attention', 'question', 'help', 'faq'])
ALERT = ', '.join(f'[data-callout="{k}"]' for k in ['important', 'danger', 'error', 'bug', 'failure', 'fail', 'missing'])

# TaskNotes' stage marks, the places that show one, and what each stage is coloured
WAITING = ['waiting', 'blocked', 'review']
def named(attr): return ':is(' + ', '.join(f'[{attr}="{w}" i]' for w in WAITING) + ')'
STAGES = [('unset', 'open'), ('open', 'open'), ('skipped', 'open'), ('progress', 'progress'), ('complete', 'done')]
def stage_rule(glyph, colour, card='', group='', column='', row='', item=''):
    g = glyph if glyph.startswith(':') else f'[data-tn-glyph="{glyph}"]'; v = f'var(--wb-status-{colour})'
    menu = '' if glyph == 'unset' else f',\n.tn-picker__row{row} > .tn-picker__leading{g}'
    mark = f'.tasknotes-plugin .task-card{card} > .task-card__main-row .task-card__status-dot{g}'
    return (f'{mark},\n{mark} * {{\n\t--current-status-color: {v} !important;\n}}\n\n'
            f'.tasknotes-plugin .task-group{group} > .task-group-header > .task-group-glyph{g},\n'
            f'.tasknotes-plugin {column or ":is(.kanban-view__column-header, .kanban-view__column-header-cell)"} .kanban-view__column-icon{g},\n'
            f'.tnc-item{item} .tn-task-glyphs__status{g}{menu} {{\n\tcolor: {v} !important;\n}}\n\n')
STAGE_CSS = ''.join(stage_rule(*s) for s in STAGES) + stage_rule(':is([data-tn-glyph="open"], [data-tn-glyph="progress"])', 'waiting', named('data-status'), named('data-group-key'), named('data-column-key'), named('data-picker-id'), named('data-status')).rstrip('\n') + '\n'

css = SETTINGS + f'''/* {NAME} {VERSION}, a theme for Obsidian by Zerothirteen Studio. MIT License.

   Built from the "Zeronode Workbench" design system. Every colour, size and
   type setting below comes from its tokens; change them there, then rebuild.

   A frame (ribbon, sidebars, tab strip) and a page in front of it. In dark the
   page is the darkest surface and the frame sits a step lighter around it; in
   light the page is white and the frame sits a step darker around it. The graph
   keeps the dark page in both. Colour means status. One typeface; the mono face
   is for code only. Type and spacing follow the platform conventions: a 13px
   interface and a 4px grid on a desktop, 17px and 44px targets on touch.
   Controls are toolbar items, not web buttons.

   {FONT_NOTE}

   The folder and file icons are from Lucide (https://lucide.dev), ISC License,
   Copyright (c) 2026 Lucide Icons and Contributors.

   Contents
     1  Tokens              7  Properties       13  Controls
     2  Obsidian's names    8  Tables           14  Pop-ups
     3  Type                9  Callouts, code   15  Search and side panels
     4  Reading column     10  Tasks in notes   16  Graph, canvas, Bases
     5  Frame: tabs, bars  11  Links, tags      17  Git and task plugins
     6  File list          12  Quotes, embeds   18  Touch
*/

/* ==========================================================================
   1  Tokens
   ========================================================================== */

body {{
	/* the frame as it is in dark; the light theme sets its own ground below */
{''.join(f"	--wb-{n}: {val(n, 'dark')};{chr(10)}" for n in C if n.startswith('chrome-'))}
	/* brand */
	--wb-violet-strong: {val('violet-strong', 'dark')};
	--wb-violet: {val('violet', 'dark')};
	--wb-violet-soft: {val('violet-soft', 'dark')};
	--wb-lavender: {val('lavender', 'dark')};
	--wb-on-primary: {val('on-primary', 'dark')};

	/* the graph is always drawn on the dark ground */
{''.join(f"	--wb-{n}: {val(n, 'dark')};{chr(10)}" for n in C if n.startswith('graph-'))}
	/* sizes */
{''.join(f"	--wb-{n}: {css_len(v)};{chr(10)}" for n, v in SIZE.items())}
	--wb-font-sans: {FAM['sans']};
	--wb-font-display: {FAM['display']};
	--wb-font-mono: {FAM['mono']};
}}

.theme-light {{
	color-scheme: light;
	/* in light the frame is light too, one step darker than the white page */
{chrome('light')}{themed('light')}	--wb-side: var(--wb-card);
	--wb-selection: rgba(109, 53, 186, 0.26);
	--wb-active-line: rgba(20, 22, 45, 0.045);
	--wb-code-tint: rgba({rgb(val('ink-bright', 'light'))}, 0.06);
	--wb-cover: rgba({rgb(val('chrome-ribbon', 'dark'))}, 0.55);
	--wb-accent-hover: var(--wb-violet-strong);
	--wb-shadow-pop: {SHADOW['light']};
{palette('light')}}}

/* The dark values serve the dark theme and, in both themes, the graph. */
.theme-dark,
{GRAPH} {{
	color-scheme: dark;
{themed('dark')}	--wb-side: var(--wb-card);
	--wb-selection: rgba(109, 53, 186, 0.45);
	--wb-active-line: rgba(186, 173, 223, 0.05);
	--wb-code-tint: rgba({rgb(val('ink-bright', 'dark'))}, 0.08);
	--wb-cover: rgba({rgb(val('chrome-ribbon', 'dark'))}, 0.7);
	--wb-accent-hover: #d7c7ef;
	--wb-shadow-pop: {SHADOW['dark']};
{palette('dark')}}}

/* The frame draws its surfaces and its text from the frame colours of the theme. */
{FRAME} {{
	--wb-page: var(--wb-chrome-sidebar);
	--wb-side: var(--wb-chrome-sidebar);
	--wb-card: var(--wb-chrome-hover);
	--wb-card-2: var(--wb-chrome-active);
	--wb-state-hover: var(--wb-chrome-hover);
	--wb-state-selected: var(--wb-chrome-active);
	--wb-tabs: var(--wb-chrome-sidebar);
	--wb-line: var(--wb-chrome-line);
	--wb-ink-bright: var(--wb-chrome-ink-bright);
	--wb-ink: var(--wb-chrome-ink);
	--wb-ink-2: var(--wb-chrome-ink-2);
	--wb-ink-3: var(--wb-chrome-ink-3);
	color: var(--wb-chrome-ink);
}}

/* The graph is the dark page in both themes: its colours were picked against it.
   Obsidian works the names below out once, on the body; they are set again here
   so its settings panel resolves them against the graph's own ground. */
{GRAPH} {{
	color: var(--wb-ink);
	--setting-items-background: var(--background-primary-alt);
	--setting-items-border-color: var(--background-modifier-border);
	--setting-item-name-color: var(--text-normal);
	--background-modifier-form-field-hover: var(--background-modifier-form-field);
	--slider-track-background: var(--background-modifier-border-hover);
	--search-clear-button-color: var(--text-muted);
}}

.workspace-ribbon.workspace-ribbon.workspace-ribbon {{
	--wb-page: var(--wb-chrome-ribbon);
	--wb-side: var(--wb-chrome-ribbon);
}}

/* ==========================================================================
   2  Obsidian's names
   Declared on the page and again on the frame and the graph, so each resolves
   its own tokens.
   ========================================================================== */

.theme-dark,
.theme-light,
{FRAME},
{GRAPH} {{
	--accent-h: 265;
	--accent-s: 56%;
	--accent-l: 47%;

	--background-primary: var(--wb-page);
	--background-primary-alt: var(--wb-card);
	--background-secondary: var(--wb-side);
	--background-secondary-alt: var(--wb-card-2);
	--background-modifier-border: var(--wb-line);
	--background-modifier-border-hover: var(--wb-line-strong);
	--background-modifier-border-focus: var(--wb-focus);
	--background-modifier-hover: var(--wb-state-hover);
	--background-modifier-active-hover: var(--wb-state-selected);
	--background-modifier-form-field: var(--wb-card);
	--background-modifier-message: var(--wb-card-2);
	--background-modifier-error: var(--wb-status-high);
	--background-modifier-success: var(--wb-status-done);

	--text-normal: var(--wb-ink);
	--text-muted: var(--wb-ink-2);
	--text-faint: var(--wb-ink-3);
	--text-accent: var(--wb-accent-text);
	--text-accent-hover: var(--wb-accent-hover);
	--text-on-accent: var(--wb-on-primary);
	--text-selection: var(--wb-selection);
	--text-highlight-bg: var(--wb-callout-info-line);
	--text-error: var(--wb-status-high-text);
	--text-warning: var(--wb-status-waiting-text);
	--text-success: var(--wb-status-done-text);

	--interactive-normal: var(--wb-card-2);
	--interactive-hover: var(--wb-line-strong);
	--interactive-accent: var(--wb-violet);
	--interactive-accent-hover: var(--wb-violet-strong);

	--divider-color: var(--wb-line);
	--titlebar-background: var(--wb-tabs);
	--titlebar-background-focused: var(--wb-tabs);
	--titlebar-text-color: var(--wb-ink-2);
	--titlebar-text-color-focused: var(--wb-ink);
	--ribbon-background: var(--wb-chrome-ribbon);
	--ribbon-background-collapsed: var(--wb-chrome-ribbon);
	--tab-container-background: var(--wb-tabs);
	--tab-background-active: var(--wb-page);
	--tab-outline-color: var(--wb-line);
	--tab-divider-color: transparent;
	--tab-text-color: var(--wb-ink-3);
	--tab-text-color-active: var(--wb-ink-2);
	--tab-text-color-focused: var(--wb-ink-3);
	--tab-text-color-focused-active: var(--wb-ink-2);
	--tab-text-color-focused-active-current: var(--wb-ink-bright);
	--status-bar-background: var(--wb-tabs);
	--status-bar-border-color: var(--wb-line);
	--status-bar-text-color: var(--wb-ink-3);
	--mobile-sidebar-background: var(--wb-chrome-sidebar);

	--modal-background: var(--wb-card);
	--modal-border-color: var(--wb-line-strong);
	--prompt-background: var(--wb-card);
	--prompt-border-color: var(--wb-line-strong);
	--menu-background: var(--wb-card);
	--menu-border-color: var(--wb-line-strong);
	--menu-shadow: var(--wb-shadow-pop);
	--background-modifier-cover: var(--wb-cover);
	--shadow-s: none;
	--shadow-l: var(--wb-shadow-pop);
	--input-shadow: none;
	--input-shadow-hover: none;
	--background-modifier-box-shadow: rgba(0, 0, 0, 0.3);

	--nav-item-color: var(--wb-ink-2);
	--nav-item-color-hover: var(--wb-ink-bright);
	--nav-item-color-active: var(--wb-ink-bright);
	--nav-item-color-selected: var(--wb-ink-bright);
	--nav-item-color-highlighted: var(--wb-ink-bright);
	--nav-item-background-hover: var(--wb-state-hover);
	--nav-item-background-active: var(--wb-state-selected);
	--nav-item-background-selected: var(--wb-state-selected);
	--nav-indentation-guide-color: var(--wb-line);
	--nav-collapse-icon-color: var(--wb-ink-3);
	--nav-collapse-icon-color-collapsed: var(--wb-ink-3);
	--nav-heading-color: var(--wb-ink-2);
	--nav-tag-background: var(--wb-card-2);
	--nav-tag-color: var(--wb-ink-2);
	--nav-tag-color-hover: var(--wb-ink-bright);
	--nav-tag-color-active: var(--wb-ink-bright);
	--icon-color: var(--wb-ink-3);
	--icon-color-hover: var(--wb-ink-bright);
	--icon-color-active: var(--wb-ink-bright);
	--icon-color-focused: var(--wb-ink-bright);

	--inline-title-color: var(--wb-ink-bright);
	--h1-color: var(--wb-ink-bright);
	--h2-color: var(--wb-ink-bright);
	--h3-color: var(--wb-ink-bright);
	--h4-color: var(--wb-ink-bright);
	--h5-color: var(--wb-ink-bright);
	--h6-color: var(--wb-ink-2);
	--bold-color: var(--wb-ink-bright);

	--link-color: var(--wb-accent-text);
	--link-color-hover: var(--wb-accent-hover);
	--link-external-color: var(--wb-accent-text);
	--link-external-color-hover: var(--wb-accent-hover);
	--link-unresolved-color: var(--wb-ink-2);
	--link-unresolved-decoration-color: var(--wb-control-line);

	--list-marker-color: var(--wb-ink-3);
	--list-marker-color-hover: var(--wb-ink-2);
	--list-marker-color-collapsed: var(--wb-accent-text);
	--indentation-guide-color: var(--wb-line);
	--indentation-guide-color-active: var(--wb-line-strong);
	--blockquote-border-color: var(--wb-line-strong);
	--blockquote-color: var(--wb-ink-2);
	--hr-color: var(--wb-line-strong);

	--tag-color: var(--wb-ink-2);
	--tag-color-hover: var(--wb-ink-bright);
	--tag-background: var(--wb-state-selected);
	--tag-background-hover: var(--wb-line-strong);
	--tag-border-color: var(--wb-line-strong);
	--tag-border-color-hover: var(--wb-control-line);
	--pill-background: var(--wb-state-selected);
	--pill-background-hover: var(--wb-line-strong);
	--pill-border-color: var(--wb-line-strong);
	--pill-border-color-hover: var(--wb-control-line);
	--pill-color: var(--wb-ink);
	--pill-color-hover: var(--wb-ink-bright);
	--pill-color-remove: var(--wb-ink-3);
	--pill-color-remove-hover: var(--wb-status-high-text);

	--metadata-label-text-color: var(--wb-ink-3);
	--metadata-label-text-color-hover: var(--wb-ink-2);
	--metadata-input-text-color: var(--wb-ink);
	--metadata-divider-color: var(--wb-line);
	--metadata-property-background-hover: var(--wb-state-hover);

	--table-background: var(--wb-card);
	--table-border-color: var(--wb-line);
	--table-header-border-color: var(--wb-line);
	--table-header-color: var(--wb-ink-3);
	--table-header-background: var(--wb-card-2);
	--table-header-background-hover: var(--wb-card-2);
	--table-row-background-hover: var(--wb-state-hover);
	--table-column-alt-background: transparent;
	--table-row-alt-background: transparent;
	--table-selection: var(--wb-state-selected);
	--table-selection-border-color: var(--wb-focus);

	--code-background: var(--wb-card);
	--code-border-color: var(--wb-line);
	--code-normal: var(--wb-ink);
	--code-comment: var(--wb-ink-3);
	--code-punctuation: var(--wb-ink-2);
	--code-operator: var(--wb-ink-2);
	--code-keyword: var(--wb-accent-text);
	--code-tag: var(--wb-accent-text);
	--code-function: var(--wb-ink-bright);
	--code-property: var(--wb-ink-bright);
	--code-important: var(--wb-ink-bright);
	--code-string: var(--wb-ink-2);
	--code-value: var(--wb-ink-2);

	--checkbox-color: var(--wb-violet);
	--checkbox-color-hover: var(--wb-violet-strong);
	--checkbox-border-color: var(--wb-control-line);
	--checkbox-border-color-hover: var(--wb-ink-2);
	--checkbox-marker-color: var(--wb-on-primary);
	--checklist-done-color: var(--wb-ink-2);

	--scrollbar-bg: transparent;
	--scrollbar-thumb-bg: var(--wb-line-strong);
	--scrollbar-active-thumb-bg: var(--wb-control-line);
	--search-result-background: var(--wb-card);
	--embed-border-start: 2px solid var(--wb-line-strong);
	--canvas-background: var(--wb-page);
	--canvas-dot-pattern: var(--wb-line-strong);

	--graph-line: var(--wb-graph-line);
	--graph-node: var(--wb-graph-other);
	--graph-node-unresolved: var(--wb-graph-other);
	--graph-node-tag: var(--wb-graph-other);
	--graph-node-attachment: var(--wb-graph-other);
	--graph-node-focused: var(--wb-ink-bright);
	--graph-text: var(--wb-ink);

	--bases-table-border-color: var(--wb-line);
	--bases-table-header-background: var(--wb-card-2);
	--bases-table-header-background-hover: var(--wb-card-2);
	--bases-table-header-color: var(--wb-ink-3);
	--bases-table-row-background-hover: var(--wb-state-hover);
	--bases-table-group-background: transparent;
	--bases-table-cell-background-active: var(--wb-state-selected);

	/* the task plugin writes these from its own settings; they are re-stated
	   here so every view reads the palette */
	--status-open-color: var(--wb-status-open);
	--status-in-progress-color: var(--wb-status-progress);
	--status-review-color: var(--wb-status-waiting);
	--status-done-color: var(--wb-status-done);
	--priority-none-color: var(--wb-line-strong);
	--priority-low-color: var(--wb-control-line);
	--priority-normal-color: var(--wb-ink-3);
	--priority-medium-color: var(--wb-ink-3);
	--priority-high-color: var(--wb-status-high);
}}

body {{
	--font-interface-theme: var(--wb-font-sans);
	--font-text-theme: var(--wb-font-sans);
	--font-monospace-theme: var(--wb-font-mono);

	/* one scale for every size: 16px times or divided by 1.25. Small text is one step down, never two. */
	--font-ui-smaller: {STY['secondary']['fontSize']};
	--font-ui-small: {STY['ui']['fontSize']};
	--font-ui-medium: {STY['body']['fontSize']};
	--font-ui-large: {STY['heading-3']['fontSize']};
	--font-smallest: 0.8em;
	--font-smaller: 0.8em;
	--font-small: 1em;

	--radius-s: var(--wb-radius-chip);
	--radius-m: var(--wb-radius-card);
	--radius-l: var(--wb-radius-panel);
	--radius-xl: var(--wb-radius-panel);
	--input-radius: var(--wb-radius-card);
	--clickable-icon-radius: var(--wb-radius-card);
	--nav-item-radius: var(--wb-radius-card);
	--nav-tag-radius: var(--wb-radius-chip);
	--tab-radius: var(--wb-radius-card);
	--tab-radius-active: var(--wb-radius-card) var(--wb-radius-card) 0 0;
	--tab-curve: 0px;
	--tab-outline-width: 1px;
	--callout-radius: var(--wb-radius-card);
	--code-radius: var(--wb-radius-card);
	--modal-radius: var(--wb-radius-panel);
	--menu-radius: var(--wb-radius-panel);
	--checkbox-radius: 50%;
	--tag-radius: var(--wb-radius-pill);
	--pill-radius: var(--wb-radius-chip);
	--image-radius: var(--wb-radius-card);
	--scrollbar-radius: var(--wb-radius-chip);

	--nav-item-size: {STY['ui']['fontSize']};
	--nav-item-padding: 6px var(--wb-space-2);
	--nav-item-weight: 400;
	--nav-item-weight-active: 500;
	--nav-item-weight-hover: 400;
	--nav-indentation-guide-width: 1px;
	--nav-tag-weight: 400;
	--tab-font-size: {STY['ui']['fontSize']};
	--icon-stroke: 1.75px;
	--icon-opacity: 1;

	--metadata-label-font: var(--wb-font-sans);
	--metadata-label-font-size: {STY['ui']['fontSize']};
	--metadata-input-font-size: {STY['ui']['fontSize']};
	--metadata-label-width: 136px;
	--metadata-divider-width: 0px;
	--metadata-gap: 0px;
	--metadata-padding: 0;
	--metadata-border-width: 0px;
	--metadata-property-padding: 0 var(--wb-space-2);
	--metadata-property-radius: var(--wb-radius-card);
	--metadata-input-padding: var(--wb-space-1) var(--wb-space-1);
	--pill-border-width: 0px;
	--pill-padding-x: 8px;
	--pill-padding-y: 1px;
	--pill-weight: 400;
	--tag-size: 0.8em;
	--tag-padding-x: 0.6em;
	--tag-padding-y: 0.1em;
	--tag-border-width: 0px;
	--tag-weight: 400;

	--table-border-width: 1px;
	--table-header-weight: 500;
	--table-header-size: 0.8em;
	--table-text-size: {em('table')};
	--table-header-font: var(--wb-font-sans);
	--table-column-first-border-width: 0px;
	--table-column-last-border-width: 0px;
	--table-row-last-border-width: 0px;
	--table-add-button-border-width: 0px;
	--code-size: {em('code')};
	--code-border-width: 1px;
	--callout-border-width: 1px;
	--callout-border-opacity: 1;
	--callout-blend-mode: normal;
	--callout-padding: var(--wb-space-3) var(--wb-space-4);
	--callout-title-weight: 500;
	--callout-title-size: 1em;
	--blockquote-border-thickness: 2px;
	--hr-thickness: 1px;
	--checkbox-size: 16px;
	--checklist-done-decoration: none;
	--link-decoration: underline;
	--link-decoration-hover: underline;
	--link-decoration-thickness: 1px;
	--link-external-decoration: underline;
	--link-external-decoration-hover: underline;
	--link-unresolved-decoration-style: dashed;
	--link-unresolved-opacity: 1;

	--scrollbar-width: 8px;
	--scrollbar-height: 8px;
	--status-bar-font-size: {STY['caption']['fontSize']};
	--status-bar-border-width: 1px 0 0 0;
	--status-bar-radius: 0px;
	--status-bar-position: static;
	--embed-block-shadow-hover: none;
	--modal-border-width: 1px;
	--prompt-border-width: 1px;
	--menu-border-width: 1px;
	--bases-table-column-border-width: 0px;
	--bases-table-header-weight: 400;
	--bases-table-container-border-radius: var(--wb-radius-card);
	--bases-embed-border-radius: var(--wb-radius-card);
}}

/* ==========================================================================
   3  Type
   Sizes are relative to the note text size set in Obsidian's own settings
   ({STY['body']['fontSize']} on a desktop, {STY['touch-body']['fontSize']} on the iPad and a phone).
   ========================================================================== */

body {{
	--line-height-normal: {STY['body']['lineHeight']};
	--line-height-tight: 1.25;
	--p-spacing: 1rem;
	--heading-spacing: 2rem;
	--list-spacing: 0.25em;
	--list-indent: 2em;
	--bold-modifier: 100;

	--inline-title-font: var(--wb-font-{fam('note-title')});
	--inline-title-size: {em('note-title')};
	--inline-title-weight: {STY['note-title']['fontWeight']};
	--inline-title-line-height: {STY['note-title']['lineHeight']};
	--inline-title-margin-bottom: 0.5em;
	--h1-font: var(--wb-font-{fam('heading-1')});
	--h2-font: var(--wb-font-{fam('heading-2')});
	--h3-font: var(--wb-font-{fam('heading-3')});
	--h1-size: {em('heading-1')};
	--h2-size: {em('heading-2')};
	--h3-size: {em('heading-3')};
	--h4-size: 1em;
	--h5-size: 0.8em;
	--h6-size: 0.8em;
	--h1-weight: {STY['heading-1']['fontWeight']};
	--h2-weight: {STY['heading-2']['fontWeight']};
	--h3-weight: {STY['heading-3']['fontWeight']};
	--h4-weight: 500;
	--h5-weight: 500;
	--h6-weight: 500;
	--h1-line-height: {STY['heading-1']['lineHeight']};
	--h2-line-height: {STY['heading-2']['lineHeight']};
	--h3-line-height: {STY['heading-3']['lineHeight']};
}}

.markdown-rendered,
.markdown-source-view.mod-cm6 .cm-content {{
	font-weight: {STY['body']['fontWeight']};
	letter-spacing: {STY['body'].get('letterSpacing') or '0'};
}}

.inline-title {{
	letter-spacing: {STY['note-title'].get('letterSpacing') or '0'};
}}

.markdown-rendered h1,
.cm-s-obsidian .HyperMD-header-1 {{
	letter-spacing: {STY['heading-1'].get('letterSpacing') or '0'};
}}

.markdown-rendered h2,
.cm-s-obsidian .HyperMD-header-2 {{
	letter-spacing: {STY['heading-2'].get('letterSpacing') or '0'};
}}

.markdown-rendered h3,
.cm-s-obsidian .HyperMD-header-3 {{
	letter-spacing: {STY['heading-3'].get('letterSpacing') or '0'};
}}

/* Reading. Three rules, used everywhere:
   - Size says the level. Each heading is 1.25 times the one below it.
   - Weight says the role. Regular to read; Medium for what structures or
     stresses the text (headings, bold); Bold once, for the note's title.
   - Brightness says the voice. Bright for structure and stress; the body tone
     to read; a step down for quoted text; faint for what only holds the page
     together (bullets, rules, struck text). */

/* the space above a heading follows its level, and a heading sits close to
   the text it heads */
.markdown-rendered div:is(.el-blockquote, .el-p, .el-pre, .el-table, .el-ul, .el-ol, .el-hr) + div > :is(h3, h4, h5, h6) {{
	margin-top: 1.5rem;
}}

.markdown-rendered :is(h1, h2, h3, h4, h5, h6) {{
	margin-bottom: 0.5rem;
	text-wrap: pretty;
}}

.markdown-rendered div:is(.el-h1, .el-h2, .el-h3, .el-h4, .el-h5, .el-h6) + div > :is(p, ul, ol, blockquote, pre, table) {{
	margin-top: 0;
}}

/* no heading or paragraph ends on a single short word */
.inline-title,
.markdown-rendered :is(p, li, blockquote) {{
	text-wrap: pretty;
}}

/* a number in a list is content; a bullet only holds the list together */
.markdown-rendered ol > li::marker {{
	color: var(--wb-ink-2);
	font-variant-numeric: tabular-nums;
}}

.cm-s-obsidian .cm-formatting-list-ol {{
	color: var(--wb-ink-2);
}}

.markdown-rendered hr {{
	margin-block: 2rem;
}}

/* editing: a quiet band marks the line the caret is on */
.markdown-source-view.mod-cm6 .cm-line.cm-active:not(.HyperMD-header) {{
	background-color: var(--wb-active-line);
	border-radius: 2px;
}}

.cm-s-obsidian .cm-cursor,
.markdown-source-view.mod-cm6 .cm-content {{
	caret-color: var(--wb-accent-text);
}}

/* markdown's own punctuation, list numbers and addresses step back to the
   faintest text colour: they are read, so they are not drawn in a border grey */
.cm-s-obsidian .cm-formatting:not(.cm-formatting-code-block):not(.cm-formatting-hashtag):not(.cm-formatting-task),
.cm-s-obsidian .cm-hmd-table-sep,
.cm-s-obsidian .cm-url {{
	color: var(--wb-ink-3);
}}

/* ==========================================================================
   4  Reading column
   One column for the note, 40 times the text size, about 80 characters a line.
   Wide tables may grow past it.
   ========================================================================== */

body {{
	--file-line-width: var(--wb-measure-text);
}}

body:not(.is-mobile) {{
	--file-margins: var(--wb-space-6) var(--wb-space-7);
}}

/* The column is held by each block, not by the page, so a wide table can grow
   past it. A table starts at the column's width and widens only if it must. */
.markdown-preview-view.is-readable-line-width .markdown-preview-sizer {{
	max-width: 100%;
	width: 100%;
}}

.markdown-preview-view.is-readable-line-width .markdown-preview-sizer > *,
.markdown-source-view.mod-cm6.is-readable-line-width .cm-sizer > :is(.inline-title, .metadata-container, .embedded-backlinks),
.markdown-source-view.mod-cm6.is-readable-line-width .cm-contentContainer.cm-contentContainer > .cm-content > div {{
	width: var(--wb-measure-text);
	max-width: 100%;
	margin-inline: auto !important;
}}

.markdown-source-view.mod-cm6.is-readable-line-width .cm-sizer,
.markdown-source-view.mod-cm6.is-readable-line-width .cm-content {{
	max-width: 100%;
	width: 100%;
}}

.markdown-source-view.mod-cm6.is-readable-line-width .cm-contentContainer.cm-contentContainer > .cm-content > :not(div) {{
	max-width: min(100%, var(--wb-measure-text));
	margin-inline-start: max(calc(50% - var(--wb-measure-text) / 2), 0px) !important;
}}

.markdown-preview-view.is-readable-line-width .markdown-preview-sizer > div:has(> table, > .table-wrapper, .block-language-base, .bases-embed, .block-language-dataview, .block-language-dataviewjs),
.markdown-source-view.mod-cm6.is-readable-line-width .cm-contentContainer.cm-contentContainer > .cm-content > :is(.cm-table-widget, .cm-embed-block:has(table, .block-language-base, .bases-embed, .block-language-dataview, .block-language-dataviewjs)) {{
	width: fit-content;
	min-width: min(100%, var(--wb-measure-text));
	max-width: min(100%, var(--wb-measure-wide));
}}

/* ==========================================================================
   5  Frame: tabs, the breadcrumb, ribbon, status bar
   ========================================================================== */

.workspace-split.mod-root .workspace-tab-header-container {{
	border-bottom: 1px solid var(--wb-line);
}}

.workspace-tab-header,
.workspace-tab-header.is-active {{
	font-weight: 400;
}}

.workspace-split.mod-root .workspace-tab-header.is-active {{
	font-weight: 500;
}}

.workspace-split.mod-root .workspace-tab-header-inner::after {{
	display: none;
}}

/* the breadcrumb says where you are: small and quiet */
.view-header-title-container {{
	font-size: {STY['secondary']['fontSize']};
}}

.view-header-title-parent,
.view-header-breadcrumb,
.view-header-breadcrumb-separator {{
	color: var(--wb-ink-3);
}}

.view-header-title {{
	color: var(--wb-ink);
	font-weight: 400;
}}

.status-bar {{
	font-variant-numeric: tabular-nums;
}}

.workspace-leaf-resize-handle:hover,
.workspace-leaf-resize-handle.is-active {{
	background-color: var(--wb-control-line);
}}

/* ==========================================================================
   6  File list
   Folders carry the structure; files are the quieter level. The open note is
   the only filled row. Obsidian draws no icons here, so the theme adds them.
   ========================================================================== */

.nav-files-container .nav-folder-title {{
	color: var(--wb-ink);
	font-weight: 500;
}}

.nav-files-container .nav-folder-title:hover,
.nav-files-container .nav-file-title:hover,
.nav-files-container .nav-file-title.is-active {{
	color: var(--wb-ink-bright);
}}

.nav-files-container .tree-item-self {{
	align-items: center;
	white-space: nowrap;
}}

.nav-files-container .tree-item-inner {{
	overflow: hidden;
	text-overflow: ellipsis;
}}

/* Obsidian measures the start of these rows once, when it starts, and keeps the number when
   the theme changes. So the rows keep Obsidian's own 24px and the icon steps back into it;
   a narrower padding would leave the rows uneven until the next restart. */
.nav-files-container {{
	--nav-item-padding: 6px var(--wb-space-2) 6px 24px;
	--nav-item-parent-padding: var(--nav-item-padding);
}}

.mod-rtl .nav-files-container {{
	--nav-item-padding: 6px 24px 6px var(--wb-space-2);
	--nav-item-parent-padding: var(--nav-item-padding);
}}

.nav-files-container :is(.nav-file-title, .nav-folder-title)::before {{
	content: "";
	flex: none;
	width: 16px;
	height: 16px;
	margin-inline-start: calc(var(--wb-space-2) - 24px);
	margin-inline-end: var(--wb-space-2);
	background-color: var(--wb-ink-3);
	-webkit-mask: {ICON_FILE} center / contain no-repeat;
	mask: {ICON_FILE} center / contain no-repeat;
}}

.nav-files-container .nav-folder-title::before {{
	-webkit-mask-image: {ICON_FOLDER};
	mask-image: {ICON_FOLDER};
}}

.nav-files-container .nav-folder:not(.is-collapsed) > .nav-folder-title::before {{
	-webkit-mask-image: {ICON_OPEN};
	mask-image: {ICON_OPEN};
}}

.nav-files-container .nav-file-title.is-active::before {{
	background-color: var(--wb-ink-bright);
}}

.nav-files-container .nav-folder.mod-root > .nav-folder-title::before {{
	display: none;
}}

/* the folder icon shows open or closed, so the arrow is not needed here */
.nav-files-container .nav-folder-title > .collapse-icon {{
	display: none;
}}

.nav-file-tag {{
	font-size: {STY['micro']['fontSize']};
	font-weight: {STY['micro']['fontWeight']};
	letter-spacing: {STY['micro']['letterSpacing']};
	line-height: 1;
	padding: 2px var(--wb-space-1);
}}

{MARK_CSS}.workspace-sidedock-vault-profile {{
	border-top: 1px solid var(--wb-line);
}}

.workspace-drawer-vault-name {{
	font-weight: 500;
	color: var(--wb-ink-bright);
}}

/* ==========================================================================
   7  Properties
   A quiet list under the title: name, then value, in one column. No box and
   no rules between rows; one hairline closes the block.
   ========================================================================== */

.metadata-container {{
	--input-height: 28px;
	margin-block: 0 var(--wb-space-5);
	padding-block-end: var(--wb-space-3);
	border-bottom: 1px solid var(--wb-line);
}}

.markdown-rendered .metadata-container .metadata-content,
.markdown-source-view .metadata-container .metadata-content {{
	transform: none;
	width: auto;
	padding: 0;
	background: transparent;
	border-radius: 0;
}}

.metadata-container .metadata-properties-heading {{
	display: none;
}}

/* In a note the block keeps to the text column, so its closing rule lines up
   with the text. Each row lights up a little wider than the text it holds. */
.markdown-source-view .metadata-container,
.markdown-preview-view .metadata-container {{
	transform: none;
}}

:is(.markdown-source-view, .markdown-preview-view) .metadata-container .metadata-property {{
	margin-inline: calc(var(--wb-space-3) * -1);
}}

.metadata-container .metadata-property {{
	overflow: visible;
}}

.metadata-container .metadata-property-key,
.metadata-container .metadata-property-value {{
	border-bottom: 0;
}}

.metadata-container .metadata-property-value {{
	line-height: 20px;
}}

/* in a note, the type icon waits in the margin and shows when the row is in use */
body:not(.is-mobile) .workspace-split.mod-root .metadata-container .metadata-property-icon {{
	position: absolute;
	inset-inline-start: calc(var(--wb-space-6) * -1 + var(--wb-space-3));
	width: var(--wb-space-4);
	justify-content: center;
	opacity: 0;
	transition: opacity 120ms ease;
}}

body:not(.is-mobile) .workspace-split.mod-root .metadata-container .metadata-property:is(:hover, :focus-within) .metadata-property-icon {{
	opacity: 1;
}}

.metadata-container .multi-select-container {{
	gap: var(--wb-space-1) var(--wb-space-2);
	align-items: center;
}}

/* a plain value is a quiet chip */
.metadata-container .multi-select-pill {{
	padding-inline: var(--wb-space-2);
	border-radius: var(--wb-radius-chip);
	font-size: {STY['secondary']['fontSize']};
	line-height: 20px;
}}

/* the app sets a tag tighter than its letters, which cuts the tails off g, p and y */
.metadata-container .metadata-property-value[data-property-type="tags"] .multi-select-pill {{
	padding-block: 0;
	line-height: 20px;
}}

.metadata-container .multi-select-pill-content {{
	margin-inline-start: 0;
}}

/* a link to another note is just a link */
.metadata-container .multi-select-pill:has(.internal-link, .external-link) {{
	padding-inline: 0;
	margin-inline-end: var(--wb-space-1);
	background: transparent;
	font-size: {STY['ui']['fontSize']};
}}

.metadata-container .multi-select-pill .internal-link,
.metadata-container .multi-select-pill .external-link,
.metadata-container .metadata-link-inner {{
	color: var(--wb-accent-text);
	text-decoration: none;
}}

.metadata-container .multi-select-pill .internal-link:hover,
.metadata-container .multi-select-pill .external-link:hover,
.metadata-container .metadata-link-inner:hover {{
	text-decoration: underline;
}}

/* the remove buttons belong to editing: they appear when the field is in use */
body:not(.is-mobile) .metadata-container .multi-select-container:not(:focus-within) .multi-select-pill-remove-button {{
	display: none;
}}

.metadata-container .metadata-add-button {{
	margin-block-start: var(--wb-space-1);
	font-size: {STY['secondary']['fontSize']};
	color: var(--wb-ink-3);
}}

/* on a desktop the "add" row appears only when the list is in use */
body:not(.is-mobile) .metadata-container:not(:hover):not(:focus-within) .metadata-add-button {{
	visibility: hidden;
}}

/* ==========================================================================
   8  Tables: a card with a quiet header
   ========================================================================== */

.markdown-rendered table,
.markdown-source-view.mod-cm6 .cm-table-widget table {{
	border-collapse: separate;
	border-spacing: 0;
	border: 1px solid var(--wb-line);
	border-radius: var(--wb-radius-card);
	overflow: hidden;
	background: var(--wb-card);
	font-variant-numeric: tabular-nums;
}}

.markdown-rendered :is(th, td),
.markdown-source-view.mod-cm6 .cm-table-widget :is(th, td) {{
	border: 0;
	border-bottom: 1px solid var(--wb-line);
	padding: var(--wb-space-2) var(--wb-space-3);
}}

.markdown-rendered th,
.markdown-source-view.mod-cm6 .cm-table-widget th {{
	letter-spacing: 0;
	text-align: start;
}}

.markdown-source-view.mod-cm6 .cm-table-widget thead tr {{
	background: var(--wb-card-2);
}}

.markdown-rendered tbody tr:last-child > td,
.markdown-source-view.mod-cm6 .cm-table-widget tbody tr:last-child > td {{
	border-bottom: 0;
}}

.markdown-rendered tbody tr:hover > td {{
	background: var(--wb-state-hover);
}}

/* ==========================================================================
   9  Callouts and code
   A callout is the one card that may be coloured, and the colour is the meaning.
   ========================================================================== */

/* Obsidian colours each kind itself; every kind that is not named below is the
   plain one, so a title never sits in one colour on a fill of another */
.callout,
.callout[data-callout] {{
	--callout-color: var(--wb-accent-text);
	background: var(--wb-callout-info-fill);
	border: 1px solid var(--wb-callout-info-line);
}}

.callout:is({WARN}) {{
	--callout-color: var(--wb-status-waiting-text);
	background: var(--wb-callout-warning-fill);
	border-color: var(--wb-callout-warning-line);
}}

.callout:is({ALERT}) {{
	--callout-color: var(--wb-status-high-text);
	background: var(--wb-callout-alert-fill);
	border-color: var(--wb-callout-alert-line);
}}

.callout .callout-title,
.callout .callout-icon {{
	color: var(--callout-color);
}}

.callout .callout-content {{
	color: var(--wb-ink);
}}

.callout .callout-content > :first-child {{
	margin-block-start: 0.3em;
}}

.callout .callout-content > :last-child {{
	margin-block-end: 0;
}}

.markdown-rendered pre {{
	padding: var(--wb-space-3) var(--wb-space-4);
	line-height: 1.5;
}}

.markdown-rendered :not(pre) > code,
.cm-s-obsidian .cm-inline-code:not(.cm-formatting) {{
	border: 0;
	border-radius: var(--wb-radius-chip);
	padding: 0.08em 0.4em;
	background-color: var(--wb-code-tint);
	color: inherit;
}}

/* The mono face is kept only where columns have to line up: code blocks, and
   raw YAML and raw tables in source mode. Inline code is set in the text face;
   its chip is what marks it as literal. The same goes for the editing toolbar
   on the iPad and for the plugins' small labels. */
.markdown-rendered :not(pre) > code,
.cm-s-obsidian .cm-inline-code,
.setting-item-description code,
.mobile-toolbar-option,
.tasknotes-plugin .template-variable,
.file-selector-create-footer__shortcut {{
	font-family: var(--font-interface);
}}

.markdown-rendered :not(pre) > code,
.cm-s-obsidian .cm-inline-code {{
	font-size: 1em;
}}

.markdown-rendered pre .code-block-flair,
.markdown-rendered button.copy-code-button {{
	font-family: var(--font-interface);
	font-size: {STY['caption']['fontSize']};
	color: var(--wb-ink-3);
	background: transparent;
	box-shadow: none;
}}

/* ==========================================================================
   10  Tasks in notes
   A round mark with a shape for each state, so it reads without colour.
   ========================================================================== */

input[type="checkbox"].task-list-item-checkbox {{
	border-width: 1.5px;
}}

/* [x] done: turquoise, the colour of the Done status in task views too. The tick
   takes the card colour so it stays clear in both themes. A ticked box in a
   property or a setting is not a task and keeps the control colour. */
:where(input[type="checkbox"].task-list-item-checkbox):checked {{
	--checkbox-color: var(--wb-status-done);
	--checkbox-color-hover: var(--wb-status-done);
	--checkbox-marker-color: var(--wb-card);
}}

/* [/] in progress: half filled */
:is(input[data-task="/"], li[data-task="/"] > input, li[data-task="/"] > p > input):checked {{
	border-color: var(--wb-status-progress);
	background: linear-gradient(90deg, var(--wb-status-progress) 50%, transparent 50%);
}}

:is(input[data-task="/"], li[data-task="/"] > input, li[data-task="/"] > p > input):checked::after {{
	display: none;
}}

/* [?] waiting, or an open question: three dots */
:is(input[data-task="?"], li[data-task="?"] > input, li[data-task="?"] > p > input):checked {{
	border-color: var(--wb-status-waiting);
	background: transparent;
	--checkbox-marker-color: var(--wb-status-waiting);
}}

:is(input[data-task="?"], li[data-task="?"] > input, li[data-task="?"] > p > input):checked::after {{
	-webkit-mask-image: {G_DOTS};
	-webkit-mask-size: 100%;
	-webkit-mask-position: 50% 50%;
}}

/* [!] important: the one warm signal */
:is(input[data-task="!"], li[data-task="!"] > input, li[data-task="!"] > p > input):checked {{
	border-color: var(--wb-status-high);
	background: var(--wb-status-high);
	--checkbox-marker-color: var(--wb-card);
}}

:is(input[data-task="!"], li[data-task="!"] > input, li[data-task="!"] > p > input):checked::after {{
	-webkit-mask-image: {G_BANG};
	-webkit-mask-size: 100%;
	-webkit-mask-position: 50% 50%;
}}

/* [>] passed on and [<] scheduled: an arrow in a quiet ring */
:is(input:is([data-task=">"], [data-task="<"]), li:is([data-task=">"], [data-task="<"]) > input, li:is([data-task=">"], [data-task="<"]) > p > input):checked {{
	border-color: var(--wb-control-line);
	background: transparent;
	--checkbox-marker-color: var(--wb-ink-2);
}}

:is(input[data-task=">"], li[data-task=">"] > input, li[data-task=">"] > p > input):checked::after {{
	-webkit-mask-image: {G_NEXT};
	-webkit-mask-size: 100%;
	-webkit-mask-position: 50% 50%;
}}

:is(input[data-task="<"], li[data-task="<"] > input, li[data-task="<"] > p > input):checked::after {{
	-webkit-mask-image: {G_PREV};
	-webkit-mask-size: 100%;
	-webkit-mask-position: 50% 50%;
}}

/* [-] cancelled: a dash, and the line is struck */
:is(input[data-task="-"], li[data-task="-"] > input, li[data-task="-"] > p > input):checked {{
	border-color: var(--wb-control-line);
	background: transparent;
	--checkbox-marker-color: var(--wb-ink-3);
}}

:is(input[data-task="-"], li[data-task="-"] > input, li[data-task="-"] > p > input):checked::after {{
	-webkit-mask-image: {G_DASH};
	-webkit-mask-size: 100%;
	-webkit-mask-position: 50% 50%;
}}

.markdown-source-view.mod-cm6 .HyperMD-task-line[data-task="-"],
.markdown-rendered li[data-task="-"].task-list-item {{
	color: var(--wb-ink-3);
	text-decoration: line-through;
	text-decoration-color: var(--wb-control-line);
}}

/* A checklist in a note is a list of plain lines, the same in reading and in
   editing. The mark carries the state. A finished line steps back one tone and
   no further, because a finished line is often the record that gets read
   later. */

/* struck text is the one thing set in the faintest tone, stress included */
.markdown-rendered del,
.markdown-rendered del :is(strong, b, em),
.cm-s-obsidian .cm-strikethrough {{
	color: var(--wb-ink-3);
	text-decoration-color: var(--wb-control-line);
}}

/* ==========================================================================
   11  Links and tags
   ========================================================================== */

.markdown-rendered a,
.cm-s-obsidian .cm-hmd-internal-link,
.cm-s-obsidian .cm-link,
.cm-s-obsidian .cm-underline {{
	text-underline-offset: 3px;
	text-decoration-color: color-mix(in srgb, currentColor 45%, transparent);
}}

.markdown-rendered a:hover,
.cm-s-obsidian .cm-hmd-internal-link:hover,
.cm-s-obsidian .cm-link:hover,
.cm-s-obsidian .cm-underline:hover {{
	text-decoration-color: currentColor;
}}

.markdown-rendered mark,
.cm-s-obsidian .cm-highlight {{
	padding: 0.05em 0.2em;
	border-radius: 2px;
	color: var(--wb-ink-bright);
}}

/* ==========================================================================
   12  Quotes and embeds
   A quote is indented behind a rule. It is not a card.
   ========================================================================== */

.markdown-rendered blockquote {{
	padding: 0 0 0 var(--wb-space-5);
}}

.markdown-embed,
.internal-embed .markdown-embed {{
	border-radius: 0;
	box-shadow: none;
}}

.markdown-embed-title {{
	font-size: 0.8em;
	font-weight: 500;
	color: var(--wb-ink-3);
}}

/* ==========================================================================
   13  Controls
   This is an app: controls are toolbar items, an icon and a word with no
   border and no fill. A fill appears only on the buttons of a dialog.
   ========================================================================== */

button:not(.clickable-icon):not(.mod-cta):not(.mod-warning) {{
	box-shadow: none;
	font-weight: 400;
}}

button.mod-cta {{
	box-shadow: none;
	font-weight: 500;
}}

.view-content button.text-icon-button,
.bases-toolbar .text-icon-button,
.bases-toolbar button {{
	background: transparent;
	box-shadow: none;
	color: var(--wb-ink-2);
}}

.view-content button.text-icon-button:hover,
.bases-toolbar .text-icon-button:hover,
.bases-toolbar button:hover {{
	background: var(--wb-state-hover);
	color: var(--wb-ink-bright);
}}

input[type="text"],
input[type="search"],
input[type="number"],
input[type="email"],
input[type="password"],
textarea,
.dropdown {{
	box-shadow: none;
	border: 1px solid var(--wb-control-line);
}}

.metadata-container input:not([type="checkbox"]),
.metadata-container textarea,
.cm-editor input:not([type="checkbox"]),
.prompt input:not([type="checkbox"]),
.nav-files-container input:not([type="checkbox"]) {{
	border: 0;
}}

/* Keyboard focus is one mark everywhere: a 2px ring, 2px clear of the item.
   Obsidian draws a different ring on each kind of control; those are replaced
   so nothing reachable by keyboard is left without one, or with two. */
:focus-visible,
button:focus-visible,
.text-icon-button:focus-visible,
.clickable-icon:focus-visible,
select:focus-visible,
.dropdown:focus-visible,
.combobox-button:focus-visible,
input[type="checkbox"]:focus-visible,
input[type="radio"]:focus-visible,
.vertical-tab-nav-item:focus-visible,
.modal-sidebar-list-item:focus-visible {{
	outline: 2px solid var(--wb-focus);
	outline-offset: 2px;
}}

button:focus-visible,
button.mod-cta:focus-visible,
.clickable-icon:focus-visible,
.text-icon-button:focus-visible,
.text-icon-button.mod-pill:focus-visible,
.empty-state-action-list > .text-icon-button.mod-pill:focus-visible,
input[type="checkbox"]:focus-visible,
input[type="radio"]:focus-visible,
select:focus-visible,
.dropdown:focus-visible,
.combobox-button:focus-visible,
.vertical-tab-nav-item:focus-visible,
.modal-sidebar-list-item:focus-visible {{
	box-shadow: none;
}}

/* A text field shows its caret and its own border, a property row lights up
   as a whole, and a property chip has its own mark, so those take no ring. */
:is(input:not([type="checkbox"]):not([type="radio"]):not([type="range"]), textarea, [contenteditable], .cm-content, .multi-select-pill):focus-visible {{
	outline: none;
}}

/* ==========================================================================
   14  Pop-ups: the palette, menus, dialogs, notices
   The only things with a shadow. The selected row is a tone, not a fill.
   ========================================================================== */

.suggestion-item.is-selected,
.menu-item.selected:not(.is-disabled):not(.is-label),
.menu-item:hover:not(.is-disabled):not(.is-label),
.vertical-tab-nav-item.is-active {{
	background: var(--wb-state-selected);
	color: var(--wb-ink-bright);
}}

.suggestion-highlight {{
	color: var(--wb-accent-text);
}}

.suggestion-hotkey,
.suggestion-note,
.suggestion-flair,
.prompt-instructions,
kbd,
.setting-hotkey {{
	font-family: var(--font-interface);
	font-size: {STY['caption']['fontSize']};
}}

kbd,
.setting-hotkey,
.suggestion-hotkey {{
	background: transparent;
	border: 1px solid var(--wb-line-strong);
	border-radius: var(--wb-radius-chip);
	color: var(--wb-ink-2);
	padding: 0 var(--wb-space-1);
}}

.menu-item.is-warning,
.menu-item.is-warning .menu-item-icon {{
	color: var(--wb-status-high-text);
}}

/* a tooltip is dark in both themes */
.tooltip {{
	background: {val('chrome-active', 'dark')};
	color: {val('chrome-ink-bright', 'dark')};
	border-radius: var(--wb-radius-chip);
}}

.notice {{
	border: 1px solid var(--wb-line-strong);
	box-shadow: var(--wb-shadow-pop);
}}

.vertical-tab-header-group-title {{
	font-size: {STY['caption']['fontSize']};
	font-weight: 500;
	color: var(--wb-ink-3);
}}

/* ==========================================================================
   15  Search and side panels
   ========================================================================== */

.tree-item-flair,
.search-results-info,
.nav-file .nav-file-tag {{
	font-variant-numeric: tabular-nums;
}}

.tree-item-flair {{
	font-size: {STY['caption']['fontSize']};
	color: var(--wb-ink-3);
	background: transparent;
}}

.search-result-file-matched-text {{
	background: var(--wb-callout-info-line);
	color: var(--wb-ink-bright);
	border-radius: 2px;
}}

/* ==========================================================================
   16  Graph, canvas, Bases
   ========================================================================== */

/* The app gives the panel its frame only while it is open; closed, it is two bare
   buttons, and a shadow there shows as a dark patch on the graph. */
.graph-controls:not(.is-close) {{
	background: var(--wb-card);
	border: 1px solid var(--wb-line-strong);
	border-radius: var(--wb-radius-panel);
	box-shadow: var(--wb-shadow-pop);
}}

.canvas-node-container {{
	box-shadow: none;
}}

.bases-view {{
	--bases-table-font-size: var(--table-text-size);
	font-variant-numeric: tabular-nums;
}}

.bases-cards-item {{
	background: var(--wb-card);
	border: 1px solid var(--wb-line);
	border-radius: var(--wb-radius-card);
	box-shadow: none;
}}

.bases-cards-item:hover {{
	border-color: var(--wb-line-strong);
	box-shadow: none;
}}

.table-view-table > thead > tr > th {{
	font-size: var(--table-header-size);
	font-weight: 500;
	color: var(--wb-ink-3);
}}

/* ==========================================================================
   17  Git and task plugins
   ========================================================================== */

.git-tools .type {{
	font-size: {STY['caption']['fontSize']};
	font-weight: 600;
}}

.git-tools .type[data-type="M"] {{
	color: var(--wb-status-waiting-text);
}}

.git-tools .type[data-type="D"] {{
	color: var(--wb-status-high-text);
}}

.git-tools .type[data-type="A"],
.git-tools .type[data-type="U"] {{
	color: var(--wb-status-done-text);
}}

/* The graph's legend: what each colour group is. The groups themselves are an Obsidian
   setting on each device; this only names them. */
{LEGEND_NAMES}.workspace-leaf-content[data-type="graph"] .view-content {{
	position: relative;
}}

{LEGEND_SCOPE}.workspace-leaf-content[data-type="graph"] .view-content::after {{
{ROWS}	content: {' '.join(f'var(--wb-legend-row-{i},)' for i in range(1, 8))};
	position: absolute;
	inset-inline-start: var(--wb-space-4);
	inset-block-end: var(--wb-space-4);
	padding: var(--wb-space-2) var(--wb-space-3);
	border-radius: var(--wb-radius-card);
	background-color: color-mix(in srgb, var(--background-primary) 84%, transparent);
	white-space: pre;
	font-size: {STY['secondary']['fontSize']};
	line-height: 20px;
	color: var(--text-muted);
	pointer-events: none;
}}

{LEGEND_EMPTY}/* The graph keeps the dark ground in both themes, and its header goes with it.
   Obsidian works the header colour out on the body, so it is set again here. */
.workspace-leaf-content:is([data-type="graph"], [data-type="localgraph"]) {{
	--file-header-background: var(--background-primary);
	--file-header-background-focused: var(--background-primary);
}}

/* Task views (TaskNotes 5). The plugin draws from Obsidian's own variables,
   so most of it follows the tokens above. These rules fill the gaps:
   status and priority colours, text that the plugin sets in the dark brand
   violet, and the hierarchy inside a task row. */

.tasknotes-plugin {{
	--tn-hairline: var(--wb-line);
	/* the plugin's sizes, moved onto the same scale: details one step down, a task's title at the text size */
	--tn-type-2xs: calc(var(--tn-type-base) * 0.8);
	--tn-type-xs: calc(var(--tn-type-base) * 0.8);
	--tn-type-sm: calc(var(--tn-type-base) * 0.8);
	--tn-type-md: var(--tn-type-base);
	--tn-type-lg: calc(var(--tn-type-base) * 1.25);
	--tn-type-xl: calc(var(--tn-type-base) * 1.5625);
	--tn-hover: var(--wb-state-hover);
	--tn-active: var(--wb-state-selected);
	--tn-selected: var(--wb-state-selected);
	--tn-text-metadata: var(--wb-ink-2);
	--tn-danger: var(--wb-status-high);
	--tn-warning: var(--wb-status-waiting);
	--tn-success: var(--wb-status-done);
	--tn-info: var(--wb-accent-mark);
	--tn-danger-text: var(--wb-status-high-text);
	--tn-warning-text: var(--wb-status-waiting-text);
	--tn-info-text: var(--wb-accent-text);
	--tn-color-overdue: var(--wb-status-high-text);
	--tn-letter-spacing-label: 0;
	--tn-calendar-date-lane: 88px;
}}

/* Status, by stage: the plugin marks each status as not started, under way, finished or
   skipped, whatever it is called, and the colour follows that mark. A status that waits
   on someone looks the same to the plugin, so those are known by name. The plugin writes its own
   colours straight onto the elements, so these have to be marked important. */
{STAGE_CSS}
/* A status with an icon of its own carries no stage mark; the usual names still get their colour. */
:is(.task-card--status-open, .task-card[data-status="open"]),
:is(.task-card--status-open, .task-card[data-status="open"]) * {{
	--current-status-color: var(--wb-status-open) !important;
}}

:is(.task-card--status-in-progress, .task-card[data-status="in-progress"]),
:is(.task-card--status-in-progress, .task-card[data-status="in-progress"]) * {{
	--current-status-color: var(--wb-status-progress) !important;
}}

:is(.task-card--status-review, .task-card[data-status="review"]),
:is(.task-card--status-review, .task-card[data-status="review"]) * {{
	--current-status-color: var(--wb-status-waiting) !important;
}}

:is(.task-card--status-done, .task-card[data-status="done"]),
:is(.task-card--status-done, .task-card[data-status="done"]) * {{
	--current-status-color: var(--wb-status-done) !important;
}}

/* Priority: only High carries a mark at rest, a rose bar and dot. The other
   levels keep their slot, so titles stay aligned, and show a grey dot under the
   pointer or on keyboard focus, where it can be clicked to change the level. */
.task-card--priority-none,
.task-card--priority-none * {{
	--priority-color: var(--wb-line-strong) !important;
	--current-priority-color: var(--wb-line-strong) !important;
}}

.task-card--priority-low,
.task-card--priority-low * {{
	--priority-color: var(--wb-control-line) !important;
	--current-priority-color: var(--wb-control-line) !important;
}}

:is(.task-card--priority-normal, .task-card--priority-medium),
:is(.task-card--priority-normal, .task-card--priority-medium) * {{
	--priority-color: var(--wb-ink-3) !important;
	--current-priority-color: var(--wb-ink-3) !important;
}}

.task-card--priority-high,
.task-card--priority-high * {{
	--priority-color: var(--wb-status-high) !important;
	--current-priority-color: var(--wb-status-high) !important;
}}

body .tasknotes-plugin .task-card.task-card--has-priority-bar:not(.task-card--layout-inline):not(.task-card--priority-high)::after {{
	background-color: transparent;
}}

.tasknotes-plugin .task-card:not(.task-card--priority-high) > .task-card__main-row .task-card__priority-dot {{
	opacity: 0;
}}

body:not(.is-mobile) .tasknotes-plugin .task-card:not(.task-card--priority-high):hover > .task-card__main-row .task-card__priority-dot,
.tasknotes-plugin .task-card:not(.task-card--priority-high) > .task-card__main-row .task-card__priority-dot:focus-visible {{
	opacity: 1;
}}

/* Inside a row: the title leads, the details step back. */
.tasknotes-plugin .task-card {{
	box-shadow: none;
}}

.tasknotes-plugin .task-card__title {{
	font-weight: 500;
	color: var(--wb-ink-bright);
}}

.tasknotes-plugin .task-card--completed > .task-card__main-row .task-card__title {{
	color: var(--wb-ink-3);
}}

.tasknotes-plugin .task-card__metadata {{
	font-variant-numeric: tabular-nums;
}}

/* links and "today" are set by the plugin in the brand violet, which is too
   dark to read as text on a dark page; they take the link colour instead */
.tasknotes-plugin .task-card__project-link,
.tasknotes-plugin .task-card__metadata-chips .task-card__project-link.internal-link {{
	color: var(--wb-accent-text);
}}

.tasknotes-plugin .tnc-list-day.is-today,
.tasknotes-plugin .tnc-list-day.is-today .tn-calendar-day-number,
.tasknotes-plugin :is(.calendar-view__day--today, .mini-calendar-view__day--today) {{
	color: var(--wb-accent-text);
}}

/* the same for today's number in the day, week and month headers */
body .tasknotes-plugin .tnc-dh.is-today .tnc-dh-num,
body .tasknotes-plugin .tnc-dg-day.is-today .tnc-dg-num,
body .tasknotes-plugin .tnc-ym-day.is-today .tnc-ym-num {{
	color: var(--wb-accent-text);
}}

/* The week strip. Today is a ring and the selected day a quiet fill, so the two
   can be told apart when they are different days. */
.tasknotes-plugin .tnc-strip-day.is-today:not(.is-focus) .tnc-strip-num,
.tasknotes-plugin .tnc-strip-day.is-today.is-focus .tnc-strip-num {{
	border-radius: 50%;
	background: transparent;
	box-shadow: inset 0 0 0 2px var(--wb-accent-mark);
	color: var(--wb-accent-text);
}}

.tasknotes-plugin .tnc-strip-day.is-focus:not(.is-today) .tnc-strip-num,
.tasknotes-plugin .tnc-strip-day.is-today.is-drop-target .tnc-strip-num {{
	background: var(--wb-state-selected);
}}

.tasknotes-plugin .tnc-strip-day.is-focus:not(.is-today) .tnc-strip-num {{
	color: var(--wb-ink-bright);
}}

/* the dots under a day say "there are tasks here"; they stay neutral */
.tasknotes-plugin .tnc-strip-day.has-items .tnc-strip-dot {{
	background: var(--wb-ink-3) !important;
}}

.tasknotes-plugin .tnc-strip-day.has-items.is-today .tnc-strip-dot {{
	background: var(--wb-accent-mark) !important;
}}

/* the date rail: a large day number over a small weekday, with room for "Wednesday" */
.tasknotes-plugin .tn-calendar-agenda-strip .tnc-list-day .tn-calendar-day-number {{
	font-size: 20px;
	line-height: 24px;
	height: auto;
}}

.tasknotes-plugin .tn-calendar-day-weekday {{
	font-size: {STY['secondary']['fontSize']};
	font-weight: 500;
	color: var(--wb-ink-2);
}}

.tasknotes-plugin .tnc-list-day.is-today .tn-calendar-day-weekday {{
	color: var(--wb-accent-text);
}}

.tasknotes-plugin .tnc-list-section.is-empty .tn-calendar-day-weekday {{
	color: var(--wb-ink-3);
}}

/* Dates, in three steps. A coming date is plain. A planned day that has passed
   is amber, a warning. A due date that is today or past is rose, an alarm. */
.tasknotes-plugin .task-card__metadata-date--overdue,
.tasknotes-plugin .task-card--layout-inline .task-card__metadata-date--overdue,
.tasknotes-plugin .task-card__metadata-date--today.task-card__metadata-date--due,
.tasknotes-plugin .task-card--layout-inline .task-card__metadata-date--today.task-card__metadata-date--due,
.tasknotes-plugin .tn-task-date[data-tn-date-urgency="overdue"] {{
	color: var(--wb-status-high-text);
}}

.tasknotes-plugin .task-card__metadata-date--past,
.tasknotes-plugin .task-card--layout-inline .task-card__metadata-date--past {{
	color: var(--wb-status-waiting-text);
}}

/* A finished task steps back by colour. The plugin fades its details instead,
   which takes small text under the contrast it needs. */
body .tasknotes-plugin.tasknotes-plugin .task-card--completed > .task-card__main-row :is(.task-card__metadata, .task-card__badges, .task-card__recurring-indicator) {{
	opacity: 1;
}}

body .tasknotes-plugin.tasknotes-plugin .task-card--completed > .task-card__main-row .task-card__metadata,
body .tasknotes-plugin.tasknotes-plugin .task-card--completed > .task-card__main-row .task-card__metadata :is(a, span, .tag) {{
	color: var(--wb-ink-3);
}}

/* the handle that shows under the pointer is a mark: 3:1 on the row */
body:not(.is-mobile) .tasknotes-plugin.tasknotes-plugin .task-card[draggable="true"]:hover .task-card__drag-handle {{
	color: var(--wb-control-line);
	opacity: 1;
}}

/* a finished task keeps no warning colour on its dates */
.tasknotes-plugin .task-card--completed > .task-card__main-row .task-card__metadata-date:is(.task-card__metadata-date--past, .task-card__metadata-date--overdue, .task-card__metadata-date--today) {{
	color: var(--wb-ink-3);
}}

/* a finished task steps back; only a skipped or cancelled one is struck */
.tasknotes-plugin .task-card--completed-strikethrough > .task-card__main-row .task-card__title,
.tasknotes-plugin .tnc-item.is-completed .tnc-item-title {{
	text-decoration: none;
}}

/* the view picker is a toolbar item like the rest: no box until it is under the pointer */
.tasknotes-plugin .tnc-toolbar .tnc-toolbar-view-select {{
	border-color: transparent;
	background-color: transparent;
	box-shadow: none;
	color: var(--wb-ink-2);
}}

.tasknotes-plugin .tnc-toolbar .tnc-toolbar-view-select:hover {{
	background-color: var(--wb-state-hover);
	color: var(--wb-ink-bright);
}}

/* column and group headings take the same status colours as the tasks under them */
:is([data-column-key="open"], [data-group-key="open"], [data-group="open"]),
:is([data-column-key="open"], [data-group-key="open"], [data-group="open"]) :is(.kanban-view__column-icon, .kanban-view__column-header, .task-group-header, .task-group-header *) {{
	--tn-kanban-status-color: var(--wb-status-open) !important;
	--current-status-color: var(--wb-status-open) !important;
}}

:is([data-column-key="in-progress"], [data-group-key="in-progress"], [data-group="in-progress"]),
:is([data-column-key="in-progress"], [data-group-key="in-progress"], [data-group="in-progress"]) :is(.kanban-view__column-icon, .kanban-view__column-header, .task-group-header, .task-group-header *) {{
	--tn-kanban-status-color: var(--wb-status-progress) !important;
	--current-status-color: var(--wb-status-progress) !important;
}}

:is([data-column-key="review"], [data-group-key="review"], [data-group="review"]),
:is([data-column-key="review"], [data-group-key="review"], [data-group="review"]) :is(.kanban-view__column-icon, .kanban-view__column-header, .task-group-header, .task-group-header *) {{
	--tn-kanban-status-color: var(--wb-status-waiting) !important;
	--current-status-color: var(--wb-status-waiting) !important;
}}

:is([data-column-key="done"], [data-group-key="done"], [data-group="done"]),
:is([data-column-key="done"], [data-group-key="done"], [data-group="done"]) :is(.kanban-view__column-icon, .kanban-view__column-header, .task-group-header, .task-group-header *) {{
	--tn-kanban-status-color: var(--wb-status-done) !important;
	--current-status-color: var(--wb-status-done) !important;
}}

/* the task list writes the status colour straight onto a group's icon; the ones with a stage mark are done above */
.tasknotes-plugin .task-group[data-group-key="open"] > .task-group-header > .task-group-glyph:not([data-tn-glyph]) {{ color: var(--wb-status-open) !important; }}
.tasknotes-plugin .task-group[data-group-key="in-progress"] > .task-group-header > .task-group-glyph:not([data-tn-glyph]) {{ color: var(--wb-status-progress) !important; }}
.tasknotes-plugin .task-group[data-group-key="review"] > .task-group-header > .task-group-glyph:not([data-tn-glyph]) {{ color: var(--wb-status-waiting) !important; }}
.tasknotes-plugin .task-group[data-group-key="done"] > .task-group-header > .task-group-glyph:not([data-tn-glyph]) {{ color: var(--wb-status-done) !important; }}

/* the list: a row has a hairline above it and room inside it, so a long list
   scans as rows. The line starts at the task mark; the row under the pointer and
   the row after it drop theirs, so the hover surface keeps clean edges. Subtasks
   nested under a task stay close together, as the plugin draws them, and a row
   being dragged onto keeps the plugin's own drop line. */
.tasknotes-plugin.tn-tasknotesTaskList .task-card:not(.task-card--layout-inline, .task-card__subtasks .task-card) {{
	--wb-row-pad: var(--wb-space-2);
}}

.tasknotes-plugin.tn-tasknotesTaskList .task-card.task-card--layout-compact:not(.task-card--layout-inline, .task-card__subtasks .task-card) {{
	--wb-row-pad: var(--wb-space-1);
}}

body .tasknotes-plugin.tn-tasknotesTaskList .task-card:not(.task-card--layout-inline, .task-card__subtasks .task-card) {{
	padding-block: var(--wb-row-pad);
}}

/* the surface under the pointer fills the row, whatever its height */
.tasknotes-plugin.tn-tasknotesTaskList .task-card:not(.task-card--layout-inline, .task-card__subtasks .task-card) > .task-card__main-row::before {{
	inset-block: calc(-1 * var(--wb-row-pad));
}}

.tasknotes-plugin.tn-tasknotesTaskList .task-card + .task-card:not(.task-card--layout-inline, .task-card__subtasks .task-card, .task-list-view__nest-target) > .task-card__main-row::after {{
	content: "";
	position: absolute;
	inset-block-start: calc(-1 * var(--wb-row-pad));
	inset-inline: 0 calc(-1 * var(--tn-space-2, 8px));
	height: 1px;
	background: var(--wb-line);
	pointer-events: none;
}}

body:not(.is-mobile, .tn-drag-active) .tasknotes-plugin.tn-tasknotesTaskList .task-card:not(.task-card--layout-inline, .task-card__subtasks .task-card):not(.task-card--nested-interactive-hover, .task-list-view__nest-target):hover > .task-card__main-row::after,
body:not(.is-mobile, .tn-drag-active) .tasknotes-plugin.tn-tasknotesTaskList .task-card:not(.task-card--layout-inline, .task-card__subtasks .task-card):not(.task-card--nested-interactive-hover):hover + .task-card:not(.task-list-view__nest-target) > .task-card__main-row::after,
.tasknotes-plugin.tn-tasknotesTaskList .task-card:not(.task-card--layout-inline, .task-card__subtasks .task-card).task-card--selected:not(.task-list-view__nest-target) > .task-card__main-row::after,
.tasknotes-plugin.tn-tasknotesTaskList .task-card:not(.task-card--layout-inline, .task-card__subtasks .task-card).task-card--selected + .task-card:not(.task-list-view__nest-target) > .task-card__main-row::after {{
	background: transparent;
}}

/* the priority bar runs the height of the row's content */
body .tasknotes-plugin.tn-tasknotesTaskList .task-card.task-card--has-priority-bar:not(.task-card--layout-inline, .task-card__subtasks .task-card)::after {{
	top: var(--wb-row-pad);
	bottom: var(--wb-row-pad);
}}

/* groups: more room before the next one, and its rule as strong as the row lines */
.tasknotes-plugin.tn-tasknotesTaskList .task-list-group + .task-list-group {{
	margin-top: var(--wb-space-3);
	padding-top: var(--wb-space-2);
	border-top-color: var(--wb-line);
}}

/* two-line rows (the view's "properties on a new line" option): the date and the tags
   under a title are spaced alike */
body .tasknotes-plugin.tn-tasknotesTaskList.tn-tasknotesTaskList--properties-new-line .task-card:not(.task-card--layout-inline) .task-card__metadata {{
	column-gap: var(--wb-space-3);
}}

/* a card's title stops before the note icon in its corner; the plugin lets the two overlap */
body .tasknotes-plugin .kanban-view__card-wrapper .task-card.task-card--has-decorative-badges:not(.task-card--layout-inline) .task-card__title-text {{
	padding-inline-end: calc(var(--tn-board-control-size, 24px) + var(--wb-space-1));
}}

/* on a card the note icon and the menu sit on the title's first line, beside the priority */
body .tasknotes-plugin.tasknotes-plugin .kanban-view__card-wrapper .task-card:not(.task-card--layout-inline) :is(.task-card__title > .task-card__badges, .task-card__context-menu) {{
	align-self: start;
}}

.tasknotes-plugin .kanban-view__column-icon {{
	margin-inline-end: var(--wb-space-1);
}}

/* in the agenda a priority that only shows on hover waits at the end of its line,
   so the details start under the title */
body .tasknotes-plugin.advanced-calendar-view--list .task-card:not(.task-card--priority-high) .task-card__metadata > .task-card__priority-dot {{
	order: 99;
}}

/* the board: columns are wells that hold real cards */
.tasknotes-plugin .kanban-view__column {{
	background: var(--wb-column);
	border-color: var(--wb-line);
	border-radius: var(--wb-radius-panel);
}}

.tasknotes-plugin .kanban-view__card-wrapper .task-card {{
	background: var(--wb-card);
	border: 1px solid var(--wb-line);
	border-radius: var(--wb-radius-card);
}}

/* in light a card is the page white on the grey column */
.theme-light .tasknotes-plugin .kanban-view__card-wrapper .task-card {{
	background: var(--wb-page);
}}

.tasknotes-plugin .kanban-view__card-wrapper .task-card:hover {{
	border-color: var(--wb-line-strong);
}}

/* ==========================================================================
   18  Touch: the iPad and a phone
   Nothing pressed is smaller than the touch minimum.
   ========================================================================== */

.is-mobile {{
	--nav-item-size: {STY['touch-ui']['fontSize']};
	--nav-item-padding: 0 var(--wb-space-3);
	--tab-font-size: {STY['touch-secondary']['fontSize']};
	--checkbox-size: 24px;
	--metadata-label-font-size: {STY['touch-secondary']['fontSize']};
	--metadata-input-font-size: {STY['touch-secondary']['fontSize']};
}}

.is-mobile .nav-files-container .tree-item-self,
.is-mobile .workspace-drawer .tree-item-self {{
	min-height: var(--wb-touch-min);
}}

.is-mobile .nav-files-container {{
	--nav-item-padding: 0 var(--wb-space-3) 0 24px;
	--nav-item-parent-padding: var(--nav-item-padding);
}}

.is-mobile.mod-rtl .nav-files-container {{
	--nav-item-padding: 0 24px 0 var(--wb-space-3);
	--nav-item-parent-padding: var(--nav-item-padding);
}}

.is-mobile .nav-files-container :is(.nav-file-title, .nav-folder-title)::before {{
	width: 20px;
	height: 20px;
	margin-inline-start: calc(var(--wb-space-3) - 24px);
	margin-inline-end: var(--wb-space-3);
}}

.is-mobile .view-header-title-container {{
	font-size: {STY['touch-caption']['fontSize']};
}}

.is-mobile .metadata-container {{
	--input-height: var(--wb-touch-min);
}}

.is-mobile .markdown-rendered :is(th, td) {{
	padding-block: 12px;
}}

.is-mobile :is(button.text-icon-button, .bases-toolbar button) {{
	min-height: var(--wb-touch-min);
}}

@media (prefers-reduced-motion: reduce) {{
	*,
	*::before,
	*::after {{
		transition-duration: 0.01ms !important;
		animation-duration: 0.01ms !important;
	}}
}}
''' + (FONT_FACE and '\n' + FONT_FACE.rstrip('\n') + '\n')
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'theme.css'), 'w').write(css)
open(os.path.join(OUT, 'manifest.json'), 'w').write(json.dumps({"name": NAME, "version": VERSION, "minAppVersion": "1.9.0", "author": "Zerothirteen Studio"}, indent='\t') + '\n')
print('wrote', os.path.join(OUT, 'theme.css'), css.count('\n'), 'lines')
