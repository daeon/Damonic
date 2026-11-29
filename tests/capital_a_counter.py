"""Protect the low bar and open counter of the narrowed upright A."""
from pathlib import Path

from fontTools.ttLib import TTFont

DIST = Path(__file__).resolve().parents[1] / "dist"
for family in ("Damonic", "DamonicNerdFontMono"):
    for style, max_counter_floor in (("Regular", 246), ("Bold", 257)):
        with TTFont(DIST / f"{family}-{style}.ttf") as font:
            name = font.getBestCmap()[ord("A")]
            glyph = font["glyf"][name]
            assert glyph.numberOfContours == 2, (family, style, "counter topology")
            first_counter_point = glyph.endPtsOfContours[0] + 1
            counter = glyph.coordinates[first_counter_point:]
            floor = min(y for _, y in counter)
            ceiling = max(y for _, y in counter)
            assert floor <= max_counter_floor and ceiling - floor >= 300, (family, style, floor, ceiling)
            assert font["hmtx"][name][0] == 600, (family, style, "advance")
print("Upright A counter verified in four faces.")
