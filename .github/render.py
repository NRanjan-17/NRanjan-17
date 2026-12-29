"""Render the profile from public data. Run from the repository root."""
from html import escape
import math
from urllib.error import URLError
from pathlib import Path
import random
import xml.etree.ElementTree as ET

from stats import fetch, profile_views

BG, BLUE, CREAM, ORANGE, RED = '#10131B', '#8096CF', '#DEDAD3', '#D3A578', '#C8786C'
CELL = 10.2


def text(x, y, value, color=CREAM, extra=''):
    length = len(value) * CELL
    return (f'<text x="{x:g}" y="{y:g}" fill="{color}" {extra} '
            f'textLength="{length:.1f}" lengthAdjust="spacingAndGlyphs">{escape(value)}</text>')


def logo():
    # Give every glyph a fixed origin and leave breathing room between rows.
    rng = random.Random(17)
    for row in range(18):
        runs = []
        for col in range(45):
            h = col < 5 or 12 <= col < 17 or (5 <= col < 12 and 7 <= row < 11)
            one = 23 <= col < 28 or (19 <= col < 23 and row < 4)
            seven = (col >= 30 if row < 4 else 40 <= col + (row - 3) // 2 < 45)
            if not (h or one or seven):
                continue
            shade = row + 3.3 * math.sin(col / 8 - .75) + rng.uniform(-1, 1)
            color = CREAM if shade < 4 else ORANGE if shade < 9 else RED if shade < 13 else BLUE
            glyph = rng.choice('MW8@#%') if shade >= 4 else rng.choice('%#@&')
            if (col < 5 or (one and row > 4) or (seven and row < 8)) and (col + row) % 3 == 0:
                glyph = '/'
            if runs and runs[-1][1] == color and runs[-1][0] + len(runs[-1][2]) == col:
                runs[-1][2] += glyph
            else:
                runs.append([col, color, glyph])
        for col, color, run in runs:
            x = " ".join(f"{(col + n)*CELL:.1f}" for n in range(len(run)))
            yield f'<text x="{x}" y="{row * 19 + 14}" fill="{color}" font-size="14">{escape(run)}</text>'


def render(data, mobile):
    width, height = (660, 1028) if mobile else (1080, 588)
    art = 'translate(84 26) scale(1.075)' if mobile else 'translate(25 122)'
    info = 'translate(24 409) scale(1.07)' if mobile else 'translate(506 10)'
    markup = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" data-views="{data["views"]}" viewBox="0 0 {width} {height}">',
        '<title>Nalinish Ranjan · NRanjan-17</title>',
        f'<rect width="100%" height="100%" rx="14" fill="{BG}"/>',
        '<g font-family="Consolas,DejaVu Sans Mono,monospace" font-size="17">',
        f'<g transform="{art}">', *logo(), '</g>', f'<g transform="{info}">',
    ]

    def header(i, value):
        y = 27 + i * 22
        markup.append(text(0, y, value, CREAM, 'font-weight="bold"'))
        markup.append(f'<path d="M{len(value)*CELL+12:g} {y-5}H550" stroke="{CREAM}" opacity=".5"/>')

    def field(i, key, value, left=11, right=550):
        y = 27 + i * 22
        markup.append(text(left, y, key + ':', ORANGE))
        markup.append(text(right, y, value, CREAM, 'text-anchor="end"'))
        x1 = left + (len(key)+2)*CELL
        x2 = right - (len(value)+1)*CELL
        if x2 > x1:
            markup.append(f'<path d="M{x1:g} {y-3}H{x2:g}" stroke="{CREAM}" opacity=".42" '
                          'stroke-width="1.8" stroke-dasharray="1.8 7"/>')

    header(0, 'nalinish@ranjan')
    field(1, 'Name', 'Nalinish Ranjan')
    field(2, 'Location', 'India')
    field(3, 'Role', 'Software developer')
    field(4, 'Stack', 'Swift, SwiftUI, Java, Python')
    field(5, 'OS', 'Android 17, Windows 11, macOS 27, Linux')
    field(6, 'Award', 'Swift Student Challenge 2025 Winner')
    header(8, '- Projects')
    field(9, 'Elementum', 'Interactive periodic table')
    field(10, 'Sapient Studio', 'On-device AI')
    field(11, 'DhanurVeda', 'Archery form analysis')
    field(12, 'Annex', 'Cross-platform second display')
    field(13, 'mido-nxt', 'Android for Redmi Note 4X')
    header(15, '- Contact')
    field(16, 'Email', 'nalinishranjan05@gmail.com')
    field(17, 'LinkedIn', 'in/nranjan17')
    field(18, 'Discord', 'hyperpower_17')
    field(19, 'X', '@ranjan_nalinish')
    header(21, '- GitHub Stats')
    counts = {key: f'{value:,}' for key, value in data.items()}
    field(22, 'Repos', counts['repos'], right=162)
    field(22, 'Contributed', counts['contributed'], left=188, right=370)
    field(22, 'Stars', counts['stars'], left=396)
    field(23, 'Commits (12 mo)', counts['commits'], right=295)
    field(23, 'Followers', counts['followers'], left=322)
    field(24, 'Contribs (12 mo)', counts['contributions'], right=295)
    field(24, 'Profile views', counts['views'], left=322)
    markup.append('</g></g></svg>')
    return '\n'.join(markup) + '\n'


def main():
    data = fetch()
    try:
        data['views'] = profile_views()
    except (URLError, OSError, ValueError, KeyError, TypeError):
        print("::warning::Hits.sh unavailable. Keeping the previous view total.")
        data['views'] = int(ET.parse('assets/profile.svg').getroot().attrib['data-views'])
    files = {Path('assets/profile.svg'): render(data, False),
             Path('assets/mobile.svg'): render(data, True)}
    for svg in files.values():
        ET.fromstring(svg)
    for path, svg in files.items():
        path.write_text(svg, encoding='utf-8')


if __name__ == '__main__':
    main()
