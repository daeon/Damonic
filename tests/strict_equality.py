#!/usr/bin/env python3
"""Check that optional strict-equality markers preserve the source-cell grid."""
from pathlib import Path

from fontTools.ttLib import TTFont
import uharfbuzz as hb


DIST = Path(__file__).resolve().parents[1] / "dist"
TRIPLES = {"===": "lig.strictequal", "!==": "lig.strictnotequal"}
ADJACENT = ("====", "!====", "===!==", "!!==", "!==!", "==!==")
PAIRS = {"==": "lig.equal", "!=": "lig.notequal", "=>": "lig.fatright"}


def check(path):
    tt = TTFont(path)
    order = tt.getGlyphOrder()
    cmap = tt.getBestCmap()
    font = hb.Font(hb.Face(path.read_bytes()))

    def shape(text, enabled):
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        hb.shape(font, buffer, {"dlig": enabled})
        assert sum(p.x_advance for p in buffer.glyph_positions) == 600 * len(text), text
        glyphs = [order[i.codepoint] for i in buffer.glyph_infos]
        if not enabled:
            assert glyphs == [cmap[ord(c)] for c in text], text
        return glyphs

    for text, glyph in TRIPLES.items():
        assert shape(text, True) == [glyph], text
        assert shape(f"x {text} y", True).count(glyph) == 1, text
        shape(text, False)
    for text, glyph in PAIRS.items():
        assert shape(text, True) == [glyph], text
    for text in ADJACENT:
        assert not set(shape(text, True)).intersection(TRIPLES.values()), text
    carets = tt["GDEF"].table.LigCaretList
    caret_map = {
        name: [c.Coordinate for c in entry.CaretValue]
        for name, entry in zip(carets.Coverage.glyphs, carets.LigGlyph)
    }
    for glyph in TRIPLES.values():
        assert caret_map[glyph] == [600, 1200], glyph


if __name__ == "__main__":
    paths = sorted(DIST.glob("Damonic-*.ttf")) + sorted(DIST.glob("DamonicNerdFontMono-*.ttf"))
    assert len(paths) == 8, "Run python release.py build before this test."
    for path in paths:
        check(path)
    print("Strict equality, controls and source-cell carets passed: all eight TTF faces.")
