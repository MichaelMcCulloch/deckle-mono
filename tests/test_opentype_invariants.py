"""Automated OpenType structural, metric, coverage, and GSUB invariant checks for Deckle Mono."""

from __future__ import annotations

from pathlib import Path
import subprocess

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

from deckle_mono.params import ADVANCE, STYLES, UPM


ROOT = Path(__file__).resolve().parents[1]


def verify_all_binaries() -> None:
    otf_files = sorted((ROOT / "dist" / "otf").glob("*.otf"))
    ttf_files = sorted((ROOT / "dist" / "ttf").glob("*.ttf"))
    assert len(otf_files) == len(STYLES), f"Expected {len(STYLES)} OTFs, found {len(otf_files)}"
    assert len(ttf_files) == len(STYLES), f"Expected {len(STYLES)} TTFs, found {len(ttf_files)}"

    for fpath in [*otf_files, *ttf_files]:
        is_ttf = fpath.suffix == ".ttf"
        font = TTFont(str(fpath))
        gset = font.getGlyphSet()
        glyph_order = font.getGlyphOrder()

        # 1. Units per Em & strict fixed-pitch monospace flags
        assert font["head"].unitsPerEm == UPM, f"{fpath.name}: bad UPM"
        assert font["hhea"].advanceWidthMax == ADVANCE, f"{fpath.name}: advanceWidthMax != {ADVANCE}"
        assert font["OS/2"].xAvgCharWidth == ADVANCE, f"{fpath.name}: xAvgCharWidth != {ADVANCE}"
        assert font["OS/2"].panose.bProportion == 9, f"{fpath.name}: PANOSE bProportion != 9 (Monospaced)"
        assert font["post"].isFixedPitch == 1, f"{fpath.name}: post.isFixedPitch != 1"

        if not is_ttf:
            top_dict = font["CFF "].cff.topDictIndex[0]
            assert bool(top_dict.isFixedPitch) is True, f"{fpath.name}: CFF isFixedPitch != True"
        else:
            assert "gasp" in font, f"{fpath.name}: missing E-Ink symmetric grayscale gasp table"

        # 2. Every single glyph in hmtx has exact 600 UPM advance width
        hmtx = font["hmtx"].metrics
        bad_widths = {gn: w for gn, (w, _) in hmtx.items() if w != ADVANCE}
        assert not bad_widths, f"{fpath.name}: non-600 widths found: {bad_widths}"

        # 3. 100% of printable ASCII (0x20..0x7E) & printable Latin-1 (0xA0..0xFF) mapped & non-empty
        cmap = font.getBestCmap()
        assert cmap is not None
        for cp in [*range(0x0020, 0x007F), *range(0x00A0, 0x0100)]:
            assert cp in cmap, f"{fpath.name}: missing U+{cp:04X} in cmap"
            gn = cmap[cp]
            if cp not in (0x0020, 0x00A0):
                bp = BoundsPen(gset)
                gset[gn].draw(bp)
                assert bp.bounds is not None, f"{fpath.name}: empty outline for U+{cp:04X} ({gn})"

        # 4. GSUB OpenType features (calt, zero, ss01, ss02) & all 38 coding ligatures
        assert "GSUB" in font, f"{fpath.name}: missing GSUB table"
        feats = {r.FeatureTag for r in font["GSUB"].table.FeatureList.FeatureRecord}
        for req in ("calt", "zero", "ss01", "ss02"):
            assert req in feats, f"{fpath.name}: missing GSUB feature '{req}'"

        liga_glyphs = [gn for gn in glyph_order if gn.endswith(".liga")]
        assert len(liga_glyphs) >= 38, f"{fpath.name}: expected >= 38 .liga glyphs, got {len(liga_glyphs)}"
        for lgn in liga_glyphs:
            bp = BoundsPen(gset)
            gset[lgn].draw(bp)
            assert bp.bounds is not None, f"{fpath.name}: empty ligature {lgn}"
            # Multi-cell overhanging ligatures extend left into negative X (< 0)
            assert bp.bounds[0] < 0, f"{fpath.name}: ligature {lgn} missing negative-LSB multi-cell span ({bp.bounds})"

        # 5. Fontconfig validation & spacing=100 (FC_MONO)
        subprocess.run(["fc-validate", str(fpath)], check=True, stdout=subprocess.DEVNULL)
        fc_out = subprocess.check_output(["fc-query", "--format=%{spacing}", str(fpath)], text=True).strip()
        assert fc_out == "100", f"{fpath.name}: fc-query spacing={fc_out} != 100 (FC_MONO)"

        font.close()

    print(f"ALL INVARIANTS PASSED across {len(otf_files) + len(ttf_files)} OTF/TTF binaries!")


if __name__ == "__main__":
    verify_all_binaries()
