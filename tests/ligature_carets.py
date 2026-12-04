"""Check every shipping face and collection member, without a native app."""
from pathlib import Path
from fontTools.ttLib import TTCollection, TTFont

DIST = Path(__file__).resolve().parents[1] / "dist"
EXPECTED = {"lig.arrowright", "lig.arrowleft", "lig.fatright", "lig.equal",
            "lig.notequal", "lig.lessequal", "lig.greaterequal"}

def verify(font):
    table = font["GDEF"].table.LigCaretList
    assert table is not None, "operator ligature caret list is missing"
    assert set(table.Coverage.glyphs) == EXPECTED
    for name, lig in zip(table.Coverage.glyphs, table.LigGlyph, strict=True):
        advance = font["hmtx"].metrics[name][0]
        assert advance == 1200, (name, advance)
        assert [(v.Format, v.Coordinate) for v in lig.CaretValue] == [(1, advance // 2)], name

fonts = sorted(DIST.glob("*.ttf"))
assert len(fonts) == 8
with TTCollection(DIST / "Damonic.ttc") as collection:
    assert len(collection.fonts) == 8
    for font in collection.fonts:
        verify(font)
for path in fonts:
    with TTFont(path) as font:
        verify(font)
print("Verified all seven 600-unit carets in 8 TTF faces and 8 collection members.")
