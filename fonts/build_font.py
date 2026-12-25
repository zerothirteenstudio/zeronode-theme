"""Trims Inter for the theme: the alphabets most people write in, and the weights the theme uses.

usage: build_font.py <Inter-VariableFont_opsz,wght.ttf>

Writes inter-trimmed.woff2 beside this script; build_theme.py packs it into theme.css.
Needs fontTools (https://github.com/fonttools/fonttools) and woff2_compress
(https://github.com/google/woff2). Inter is at https://github.com/rsms/inter.

Kept: Latin with its accents, Greek, Cyrillic, Vietnamese, punctuation, currency, arrows
and keyboard signs; weights 400 to 700; the text cut (optical size 14) at every size.
Anything else shows in the device's own font.
"""
import io, os, subprocess, sys
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

CHARS = ','.join([
    'U+0020-007E,U+00A0-017F,U+0192,U+0218-021B,U+0237,U+02C6-02C7,U+02D8-02DD,U+0300-0304,U+0306-030C,U+0326-0328,U+1E80-1E85,U+1E9E,U+1EF2-1EF3',  # Latin
    'U+0384-03CE',                                           # Greek
    'U+0400-045F,U+0490-0491,U+04B0-04B1',                   # Cyrillic
    'U+01A0-01A1,U+01AF-01B0,U+0309,U+0323,U+1EA0-1EF9',     # Vietnamese
    'U+2002-200A,U+2010-2015,U+2018-201E,U+2020-2022,U+2026,U+2030,U+2032-2033,U+2039-203A,U+2044,U+2070-208E',  # punctuation, small figures
    'U+20AB,U+20AC,U+20B4,U+20BD,U+20BF,U+2113,U+2116,U+2117,U+2122',  # currency and signs
    'U+2190-2199,U+21A9-21AA,U+21E5,U+21E7,U+2303,U+2318,U+2325,U+232B,U+238B,U+23CE',  # arrows and keys
    'U+2212,U+2215,U+221E,U+2248,U+2260,U+2264-2265,U+2713,U+2717,U+FFFD',  # maths and marks
])
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inter-trimmed.ttf')

font = TTFont(sys.argv[1])
opts = subset.Options()
opts.layout_features = ['calt', 'case', 'ccmp', 'dnom', 'frac', 'kern', 'locl', 'mark', 'mkmk', 'numr', 'ordn', 'subs', 'sups', 'tnum']
opts.name_IDs = [0, 1, 2, 3, 4, 5, 6, 7, 13, 14]  # the copyright and the licence travel with the font
opts.hinting = False
s = subset.Subsetter(opts)
s.populate(unicodes=subset.parse_unicodes(CHARS))
s.subset(font)
buf = io.BytesIO(); font.save(buf); buf.seek(0)  # the axes can only be narrowed on a freshly read font
font = instancer.instantiateVariableFont(TTFont(buf), {'opsz': 14, 'wght': (400, 700)})
font.save(OUT)
subprocess.run(['woff2_compress', OUT], check=True, capture_output=True)
os.remove(OUT)
print('wrote', OUT[:-3] + 'woff2', os.path.getsize(OUT[:-3] + 'woff2'), 'bytes,', len(font.getBestCmap()), 'characters')
