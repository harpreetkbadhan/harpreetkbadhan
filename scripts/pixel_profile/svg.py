"""Theme, animation and drawing helpers shared by every card."""
import base64
from functools import lru_cache
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

FONT_DIR = Path(__file__).resolve().parent / "fonts"
W, PAD = 880, 32
CYCLE = 14  # seconds: squares build, hold, clear, repeat. Text never disappears.

BG, BORDER, EMPTY, LINE = "#0b0404", "#3a1311", "#1f0d0c", "#2c1110"
TEXT, DIM, ACCENT, HOT = "#f7f1ef", "#a89a97", "#f04a36", "#f0705f"
RAMP = ["#2a0b0a", "#4d1210", "#7d1b17", "#ad271f", "#d63a2b", "#f0705f", "#ffb8aa"]
HEAT = [EMPTY, "#5a1512", "#96211b", "#d63a2b", "#f0705f"]

CSS = f"""
text{{font-family:'JBM',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-weight:400}}
.b{{font-weight:700}}
.k{{animation:cell {CYCLE}s linear infinite both}}
.r{{animation:rise .6s ease-out both}}
.p{{animation:pulse 2.4s ease-in-out infinite}}
@keyframes cell{{0%{{opacity:.1}}3%,90%{{opacity:1}}93%,100%{{opacity:.1}}}}
@keyframes rise{{from{{opacity:.15;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
@keyframes pulse{{50%{{opacity:.35}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""

# Stroke icons on a 32x32 grid.
ICONS = {
    "globe": '<circle cx="16" cy="16" r="12"/><ellipse cx="16" cy="16" rx="5" ry="12"/><path d="M4 16h24"/>',
    "linkedin": '<rect x="5" y="5" width="22" height="22" rx="4"/><path d="M11 14v8M11 10v.5M16 22v-8M16 17a3 3 0 0 1 6 0v5"/>',
    "mail": '<rect x="4" y="7" width="24" height="18" rx="3"/><path d="M5 9l11 8 11-8"/>',
    "receipt": '<path d="M7 3h18v26l-3-2-3 2-3-2-3 2-3-2-3 2z"/><path d="M11 10h10M11 15h10M11 20h6"/>',
    "play": '<circle cx="16" cy="16" r="12"/><path d="M13 11l8 5-8 5z"/>',
    "people": '<circle cx="12" cy="11" r="5"/><path d="M3 27c0-6 4-9 9-9s9 3 9 9M21 6.5a5 5 0 0 1 0 9M24 19c3 1 5 4 5 8"/>',
    "repo": '<path d="M7 25V6a3 3 0 0 1 3-3h15v20H10a3 3 0 0 0-3 3 3 3 0 0 0 3 3h2M18 29h7v-6"/><path d="M12 25v6l2.5-2 2.5 2v-6"/>',
}
STAR = "M6 0l1.8 3.9 4.2.5-3.1 2.9.8 4.2L6 9.4l-3.7 2.1.8-4.2L0 4.4l4.2-.5z"


@lru_cache(maxsize=None)
def font_face(weight):
    data = base64.b64encode((FONT_DIR / f"jetbrains-mono-{weight}.woff2").read_bytes()).decode("ascii")
    return f"@font-face{{font-family:'JBM';font-weight:{weight};src:url(data:font/woff2;base64,{data}) format('woff2')}}"


def num(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


def text(x, y, content, size=14, fill=TEXT, bold=False, anchor="start"):
    weight = ' class="b"' if bold else ""
    side = "" if anchor == "start" else f' text-anchor="{anchor}"'
    return f'<text x="{num(x)}" y="{num(y)}" font-size="{size}" fill="{fill}"{weight}{side} xml:space="preserve">{escape(content)}</text>'


def text_width(content, size):
    return len(content) * size * .6


def square(x, y, size, fill, radius=2.5, extra=""):
    return f'<rect x="{num(x)}" y="{num(y)}" width="{num(size)}" height="{num(size)}" rx="{radius}" fill="{fill}"{extra}/>'


def cells_path(points, size, fill):
    """Many same-coloured squares as one path, which keeps big grids small."""
    side = num(size)
    return f'<path fill="{fill}" d="{"".join(f"M{num(x)} {num(y)}h{side}v{side}h-{side}z" for x, y in points)}"/>'


def group(body, delay=0.0, kind="k"):
    return f'<g class="{kind}" style="animation-delay:{num(delay)}s">{body}</g>'


def icon(name, x, y, size=20, color=TEXT, stroke=2.4):
    return (f'<g transform="translate({num(x)} {num(y)}) scale({num(size / 32)})" fill="none" stroke="{color}" '
            f'stroke-width="{stroke}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


def title(label, note="", y=44, x=PAD):
    head = square(x, y - 13, 13, ACCENT, 3, ' class="p"') + text(x + 24, y, label, 19, TEXT, True)
    return head + (text(x + 24 + text_width(label, 19) + 16, y, note, 14, DIM) if note else "")


def card(height, label, body, width=W):
    fonts = font_face(400) + (font_face(700) if 'class="b"' in body else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            f'role="img" aria-label={quoteattr(label)}><style>{fonts}{CSS}</style>'
            f'<clipPath id="frame"><rect width="{width}" height="{height}" rx="14"/></clipPath>'
            f'<g clip-path="url(#frame)"><rect width="{width}" height="{height}" fill="{BG}"/>{body}</g>'
            f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="13.5" fill="none" stroke="{BORDER}"/></svg>')
