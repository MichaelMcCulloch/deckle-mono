"""OpenType OTF (PostScript CFF) and TTF (TrueType glyf) compiler for Deckle Mono.

Builds all 5 styles x 2 binary formats = 10 standalone production fonts from scratch,
including CFF BlueValues/StemSnap hinting for Adobe/FreeType E-Ink rasterizers, TrueType
quadratic conversion via Cu2Qu + symmetric grayscale `gasp` hints, and `GSUB` `calt`
coding ligatures + `zero` / `ss01` / `ss02` OpenType features.
"""

from __future__ import annotations

from pathlib import Path
import time

import pathops
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.timeTools import timestampNow
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._g_a_s_p import (
    GASP_DOGRAY,
    GASP_GRIDFIT,
    GASP_SYMMETRIC_GRIDFIT,
    GASP_SYMMETRIC_SMOOTHING,
    table__g_a_s_p,
)

from .cmap_data import BASE_CMAP
from .geometry import diff_path, draw_path_to_pen, rect, union_all
from .glyphs_digits_punct import build_digits_and_ascii_punct
from .glyphs_ligatures import LigatureSpec, build_coding_ligatures, generate_fea_code
from .glyphs_lower import build_lowercase
from .glyphs_symbols import build_extended_symbols
from .glyphs_upper import build_uppercase
from .params import (
    ADVANCE,
    ASCENDER,
    CAP_HEIGHT,
    DESCENDER,
    FIG_HEIGHT,
    STYLES,
    TYPO_ASCENDER,
    TYPO_DESCENDER,
    TYPO_LINE_GAP,
    UPM,
    WIN_ASCENT,
    WIN_DESCENT,
    X_HEIGHT,
    StyleParams,
)


VERSION_STR = "Version 1.100"
COPYRIGHT_STR = "Copyright 2026 Deckle Mono Project. Original parametric outlines licensed under SIL OFL 1.1."


def _build_notdef(s: StyleParams) -> pathops.Path:
    outer = rect(68.0, 0.0, 532.0, CAP_HEIGHT)
    inner = rect(68.0 + s.stem_h, s.stem_h, 532.0 - s.stem_h, CAP_HEIGHT - s.stem_h)
    frame = diff_path(outer, inner)
    from .geometry import diagonal_bar_butt

    d1 = diagonal_bar_butt(88.0, 20.0, 512.0, CAP_HEIGHT - 20.0, s.stem_h * 0.72)
    d2 = diagonal_bar_butt(88.0, CAP_HEIGHT - 20.0, 512.0, 20.0, s.stem_h * 0.72)
    return union_all([frame, d1, d2])


def synthesize_master_glyphs(
    s: StyleParams,
) -> tuple[list[str], dict[str, pathops.Path], dict[int, str], list[LigatureSpec]]:
    """Synthesize every glyph contour, cmap entry, and GSUB ligature spec for style `s`."""
    upper = build_uppercase(s)
    lower = build_lowercase(s)
    digits_punct = build_digits_and_ascii_punct(s)
    ext_glyphs, ext_cmap = build_extended_symbols(s, upper, lower)
    lig_glyphs, lig_specs = build_coding_ligatures(s)

    all_paths: dict[str, pathops.Path] = {
        ".notdef": _build_notdef(s),
        "space": pathops.Path(),
        "nbspace": pathops.Path(),
    }
    all_paths.update(upper)
    all_paths.update(lower)
    all_paths.update(digits_punct)
    all_paths.update(ext_glyphs)
    all_paths.update(lig_glyphs)

    cmap: dict[int, str] = {}
    cmap.update(BASE_CMAP)
    cmap.update(ext_cmap)

    # Sanity-check every mapped glyph exists
    missing = [f"U+{cp:04X}->{gn}" for cp, gn in cmap.items() if gn not in all_paths]
    if missing:
        raise RuntimeError(f"Missing synthesized glyphs for cmap entries: {missing}")

    # Deterministic glyph ordering: .notdef, space, ASCII, mapped Unicode, alternates/ligatures
    ordered: list[str] = [".notdef", "space"]
    seen = set(ordered)
    for cp in sorted(cmap):
        gn = cmap[cp]
        if gn not in seen:
            ordered.append(gn)
            seen.add(gn)
    for gn in all_paths:
        if gn not in seen:
            ordered.append(gn)
            seen.add(gn)

    return ordered, all_paths, cmap, lig_specs


def _name_strings(s: StyleParams) -> dict[str, str]:
    # Legacy RIBBI family (nameID 1/2) vs Modern Typographic family (nameID 16/17):
    # - Regular / Italic / Bold / Bold Italic belong directly to RIBBI "Deckle Mono".
    # - Medium & Medium Italic pair under legacy RIBBI family "Deckle Mono Medium"
    #   (styles "Regular" and "Italic"), while nameID 16/17 unifies all 6 styles under "Deckle Mono"!
    if s.style_name in {"Regular", "Italic", "Bold", "Bold Italic"}:
        ribbi_family = s.family_name
        ribbi_style = s.style_name
    elif s.style_name == "Medium Italic":
        ribbi_family = f"{s.family_name} Medium"
        ribbi_style = "Italic"
    else:
        ribbi_family = f"{s.family_name} {s.style_name}"
        ribbi_style = "Regular"

    names: dict[str, str] = {
        "copyright": COPYRIGHT_STR,
        "familyName": ribbi_family,
        "styleName": ribbi_style,
        "uniqueFontIdentifier": f"1.100;DCKL;{s.ps_name}",
        "fullName": s.full_name,
        "version": VERSION_STR,
        "psName": s.ps_name,
        "designer": "Deckle Mono Parametric Type Foundry",
        "description": (
            "Original humanist book-serif monospace typeface engineered for reading code on "
            "300 PPI E-Ink displays, with seamless contextual programming ligatures."
        ),
        "licenseDescription": "Licensed under the SIL Open Font License, Version 1.1.",
        "licenseInfoURL": "https://openfontlicense.org",
    }
    if ribbi_family != s.family_name:
        names["typographicFamily"] = s.family_name
        names["typographicSubfamily"] = s.style_name
    return names


def _configure_common_tables(
    fb: FontBuilder,
    s: StyleParams,
    glyph_order: list[str],
    cmap: dict[int, str],
    lsb_map: dict[str, int],
    fea_code: str,
) -> None:
    fb.setupCharacterMap(cmap)

    # Strict 600 UPM fixed advance across every single glyph in hmtx!
    metrics = {gn: (ADVANCE, lsb_map.get(gn, 0)) for gn in glyph_order}
    fb.setupHorizontalMetrics(metrics)

    fb.setupHorizontalHeader(
        ascent=TYPO_ASCENDER,
        descent=TYPO_DESCENDER,
        lineGap=TYPO_LINE_GAP,
    )

    fb.setupNameTable(_name_strings(s))

    now_ts = timestampNow()
    mac_style = (0x01 if s.is_bold else 0) | (0x02 if s.is_italic else 0)
    fb.setupHead(
        unitsPerEm=UPM,
        created=now_ts,
        modified=now_ts,
        macStyle=mac_style,
        lowestRecPPEM=8,
        fontRevision=1.1,
    )

    # fsSelection bits: bit 0 = ITALIC, bit 5 = BOLD, bit 6 = REGULAR, bit 7 = USE_TYPO_METRICS
    fs_sel = 0x0080  # USE_TYPO_METRICS
    if s.is_italic:
        fs_sel |= 0x0001
    if s.is_bold:
        fs_sel |= 0x0020
    if not s.is_bold and not s.is_italic:
        fs_sel |= 0x0040

    panose_weight = 5 if s.us_weight_class <= 400 else (6 if s.us_weight_class <= 500 else 8)
    panose = {
        "bFamilyType": 2,           # Latin Text
        "bSerifStyle": 4,           # Cove (Bracketed book serif)
        "bWeight": panose_weight,
        "bProportion": 9,           # STRICT MONOSPACED!
        "bContrast": 4,             # Low-Medium contrast tuned for E-Ink
        "bStrokeVariation": 3,      # Gradual/Transitional
        "bArmStyle": 2,
        "bLetterForm": 11 if s.is_italic else 2,
        "bMidline": 2,
        "bXHeight": 4,              # Large x-height
    }

    fb.setupOS2(
        version=4,
        xAvgCharWidth=ADVANCE,
        usWeightClass=s.us_weight_class,
        usWidthClass=5,
        fsType=0,                   # Installable embedding (0 restrictions)
        achVendID="DCKL",
        fsSelection=fs_sel,
        sTypoAscender=TYPO_ASCENDER,
        sTypoDescender=TYPO_DESCENDER,
        sTypoLineGap=TYPO_LINE_GAP,
        usWinAscent=WIN_ASCENT,
        usWinDescent=WIN_DESCENT,
        sxHeight=int(round(X_HEIGHT)),
        sCapHeight=int(round(CAP_HEIGHT)),
        panose=panose,
    )
    # Explicitly ensure xAvgCharWidth stays strictly 600 (FontTools recalculates average by default!)
    fb.font["OS/2"].xAvgCharWidth = ADVANCE

    fb.setupPost(
        italicAngle=-s.slope_deg if s.is_italic else 0.0,
        underlinePosition=-128,
        underlineThickness=int(round(s.stem_h * 0.92)),
        isFixedPitch=1,
        keepGlyphNames=True,
    )

    addOpenTypeFeaturesFromString(fb.font, fea_code)


def compile_otf(
    s: StyleParams,
    glyph_order: list[str],
    paths: dict[str, pathops.Path],
    cmap: dict[int, str],
    fea_code: str,
    out_path: Path,
) -> None:
    fb = FontBuilder(UPM, isTTF=False)
    fb.setupGlyphOrder(glyph_order)

    charstrings = {}
    lsb_map: dict[str, int] = {}
    for gn in glyph_order:
        p = paths[gn]
        bpen = BoundsPen(None)
        draw_path_to_pen(p, bpen)
        lsb_map[gn] = int(round(bpen.bounds[0])) if bpen.bounds else 0

        t2pen = T2CharStringPen(width=ADVANCE, glyphSet=None)
        draw_path_to_pen(p, t2pen)
        charstrings[gn] = t2pen.getCharString()

    ov = int(round(s.overshoot))
    xh = int(round(X_HEIGHT))
    fh = int(round(FIG_HEIGHT))
    ch = int(round(CAP_HEIGHT))
    ah = int(round(ASCENDER))
    dh = int(round(DESCENDER))
    # Note: PostScript BlueValues pairs cannot overlap; keep cap/fig unified zone [fh, ch + ov]
    private_dict = {
        "BlueValues": [-ov, 0, xh, xh + ov, fh, ch + ov, ah, ah + ov],
        "OtherBlues": [dh - ov, dh],
        "BlueScale": 0.039625,
        "BlueShift": 7,
        "BlueFuzz": 1,
        "StdHW": int(round(s.stem_h)),
        "StdVW": int(round(s.stem_v)),
        "StemSnapH": sorted({int(round(s.serif_slab)), int(round(s.stem_h)), int(round(s.code_stroke))}),
        "StemSnapV": sorted({int(round(s.stem_v * 0.85)), int(round(s.stem_v)), int(round(s.bowl_v))}),
        "ForceBold": bool(s.is_bold),
    }

    fb.setupCFF(
        psName=s.ps_name,
        fontInfo={
            "FullName": s.full_name,
            "FamilyName": s.family_name,
            "Weight": s.style_name,
            "ItalicAngle": -s.slope_deg if s.is_italic else 0.0,
            "isFixedPitch": True,
            "UnderlinePosition": -128,
            "UnderlineThickness": int(round(s.stem_h * 0.92)),
        },
        charStringsDict=charstrings,
        privateDict=private_dict,
    )

    _configure_common_tables(fb, s, glyph_order, cmap, lsb_map, fea_code)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fb.save(str(out_path))


def compile_ttf(
    s: StyleParams,
    glyph_order: list[str],
    paths: dict[str, pathops.Path],
    cmap: dict[int, str],
    fea_code: str,
    out_path: Path,
) -> None:
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(glyph_order)

    tt_glyphs = {}
    lsb_map: dict[str, int] = {}
    for gn in glyph_order:
        p = paths[gn]
        bpen = BoundsPen(None)
        draw_path_to_pen(p, bpen)
        lsb_map[gn] = int(round(bpen.bounds[0])) if bpen.bounds else 0

        gpen = TTGlyphPen(None)
        # Convert cubic Béziers to exact sub-unit quadratic splines & reverse CCW -> CW for TrueType
        c2q = Cu2QuPen(gpen, max_err=0.6, reverse_direction=True)
        draw_path_to_pen(p, c2q)
        tt_glyphs[gn] = gpen.glyph()

    fb.setupGlyf(tt_glyphs)
    _configure_common_tables(fb, s, glyph_order, cmap, lsb_map, fea_code)
    fb.setupMaxp()

    # E-Ink symmetric grayscale + gridfit `gasp` table across all PPEM sizes
    gasp = table__g_a_s_p()
    gasp.version = 1
    gasp.gaspRange = {
        0xFFFF: GASP_GRIDFIT | GASP_DOGRAY | GASP_SYMMETRIC_GRIDFIT | GASP_SYMMETRIC_SMOOTHING
    }
    fb.font["gasp"] = gasp

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fb.save(str(out_path))


def build_all(root_dir: Path | None = None) -> list[Path]:
    if root_dir is None:
        root_dir = Path(__file__).resolve().parents[2]
    otf_dir = root_dir / "dist" / "otf"
    ttf_dir = root_dir / "dist" / "ttf"
    built: list[Path] = []

    t0 = time.perf_counter()
    for s in STYLES:
        ts = time.perf_counter()
        glyph_order, paths, cmap, lig_specs = synthesize_master_glyphs(s)
        fea_code = generate_fea_code(lig_specs)

        otf_path = otf_dir / f"{s.ps_name}.otf"
        ttf_path = ttf_dir / f"{s.ps_name}.ttf"
        compile_otf(s, glyph_order, paths, cmap, fea_code, otf_path)
        compile_ttf(s, glyph_order, paths, cmap, fea_code, ttf_path)
        dt = time.perf_counter() - ts
        print(
            f"[OK] {s.ps_name:22s} | {len(glyph_order)} glyphs | {len(cmap)} codepoints | "
            f"{len(lig_specs)} calt ligatures | {dt:.2f}s"
        )
        built.extend([otf_path, ttf_path])

    print(f"Built {len(built)} font binaries in {time.perf_counter() - t0:.2f}s.")
    return built


def main() -> None:
    build_all()


if __name__ == "__main__":
    main()
