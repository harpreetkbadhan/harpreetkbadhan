#!/usr/bin/env python3
"""One-time tool: subset JetBrains Mono for embedding (needs fonttools + brotli, the daily build does not).

    python3 scripts/pixel_profile/tools/make_fonts.py path/to/JetBrainsMono/fonts/ttf

SVGs shown through <img> cannot load web fonts, so each card carries its own small copy.
The "NL" files are used because they have no ligatures.
"""
import sys
from pathlib import Path

from fontTools import subset

OUT = Path(__file__).resolve().parent.parent / "fonts"
CHARS = "".join(map(chr, range(0x20, 0x7F))) + "·…–—→↓★’“”✓›■éüöä"


def main():
    source = Path(sys.argv[1])
    for weight, name in ((400, "Regular"), (700, "Bold")):
        options = subset.Options()
        options.flavor = "woff2"
        options.layout_features = []
        options.hinting = False
        font = subset.load_font(str(source / f"JetBrainsMonoNL-{name}.ttf"), options)
        missing = [c for c in CHARS if ord(c) not in font.getBestCmap()]
        subsetter = subset.Subsetter(options)
        subsetter.populate(text=CHARS)
        subsetter.subset(font)
        target = OUT / f"jetbrains-mono-{weight}.woff2"
        subset.save_font(font, str(target), options)
        print(target.name, target.stat().st_size, "bytes; missing:", missing)


if __name__ == "__main__":
    main()
