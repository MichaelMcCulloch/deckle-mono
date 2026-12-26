"""Extended printable symbols: accented Latin, Greek, Math/Logic, Arrows, Technical, Box-Drawing & UI shapes.

Every symbol fits cleanly on the 600 UPM monospace grid; box-drawing and block elements span the
exact [0, 600] x [TYPO_DESCENDER, TYPO_ASCENDER+TYPO_LINE_GAP] cell bounds so TUI panels (`tmux`,
`htop`, `btop`, `lazygit`, `neovim` floats) join edge-to-edge without subpixel cracks.
"""

from __future__ import annotations

import math
import pathops

from .geometry import (
    CubicSeg,
    book_dot,
    calligraphic_oval_ring,
    diagonal_bar_butt,
    diagonal_limb,
    diff_path,
    hbar,
    modulated_stroke,
    polygon,
    rect,
    rotate_about,
    scale_about,
    slant_italic,
    superellipse,
    translate,
    union_all,
    vstem,
)
from .params import (
    ADVANCE,
    ASCENDER,
    CAP_HEIGHT,
    CENTER_X,
    DESCENDER,
    FIG_HEIGHT,
    MATH_AXIS,
    PAREN_BOT,
    PAREN_TOP,
    TYPO_ASCENDER,
    TYPO_DESCENDER,
    TYPO_LINE_GAP,
    X_HEIGHT,
    StyleParams,
)


# Box-drawing full vertical cell bounds (seamless line-to-line TUI continuity)
CELL_TOP: float = float(TYPO_ASCENDER + TYPO_LINE_GAP // 2)   # +835
CELL_BOT: float = float(TYPO_DESCENDER - TYPO_LINE_GAP // 2)  # -275
CELL_MID_Y: float = 0.5 * (CELL_TOP + CELL_BOT)               # +280


def build_extended_symbols(
    s: StyleParams,
    upper: dict[str, pathops.Path],
    lower: dict[str, pathops.Path],
) -> tuple[dict[str, pathops.Path], dict[int, str]]:
    """Return (glyph_name -> Path, unicode_codepoint -> glyph_name) for all extended symbols."""
    glyphs: dict[str, pathops.Path] = {}
    cmap_ext: dict[int, str] = {}

    def reg(cp: int, name: str, path: pathops.Path) -> None:
        glyphs[name] = path
        cmap_ext[cp] = name

    # 1. Standalone spacing & combining diacritics + composed accented Latin
    _add_diacritics_and_accented_latin(s, upper, lower, reg)

    # 2. Greek letters for math, physics & technical prose
    _add_greek_symbols(s, reg)

    # 3. Mathematical & Logical operators
    _add_math_operators(s, reg)

    # 4. Arrows & Keyboard / Technical marks
    _add_arrows_and_tech(s, reg)

    # 5. Box-drawing, Block elements & Geometric/UI status icons
    _add_box_blocks_and_shapes(s, reg)

    # 6. Superscripts, Subscripts & Blackboard-Bold Number Sets (F₂⁶⁴, ℕ, ℤ, ℝ, ℚ, ℂ)
    _add_super_sub_and_number_sets(s, upper, lower, reg)

    return glyphs, cmap_ext


# ============================================================================
# 1. DIACRITICS & ACCENTED LATIN (Full Latin-1 + Key Latin Extended-A)
# ============================================================================


def _mark_acute(s: StyleParams, y_base: float, compact: bool) -> pathops.Path:
    h = 104.0 if compact else 128.0
    return diagonal_bar_butt(262.0, y_base, 378.0, y_base + h, s.stem_h * 0.92, round_caps=True)


def _mark_grave(s: StyleParams, y_base: float, compact: bool) -> pathops.Path:
    return scale_about(_mark_acute(s, y_base, compact), -1.0, 1.0, CENTER_X, y_base)


def _mark_circumflex(s: StyleParams, y_base: float, compact: bool) -> pathops.Path:
    h = 102.0 if compact else 124.0
    w = s.stem_h * 0.86
    return union_all([
        diagonal_bar_butt(188.0, y_base, CENTER_X, y_base + h, w, round_caps=True),
        diagonal_bar_butt(CENTER_X, y_base + h, 412.0, y_base, w, round_caps=True),
    ])


def _mark_caron(s: StyleParams, y_base: float, compact: bool) -> pathops.Path:
    h = 102.0 if compact else 124.0
    return scale_about(_mark_circumflex(s, y_base, compact), 1.0, -1.0, CENTER_X, y_base + h * 0.5)


def _mark_tilde(s: StyleParams, y_base: float, compact: bool) -> pathops.Path:
    ym = y_base + (52.0 if compact else 62.0)
    amp = 62.0 if compact else 74.0
    seg: CubicSeg = ((176.0, ym - 24.0), (246.0, ym + amp), (354.0, ym - amp), (424.0, ym + 24.0))
    return modulated_stroke([seg], w_v=s.stem_h * 0.88, w_h=s.stem_h * 0.82, stress_deg=12.0, cap_start="round", cap_end="round")


def _mark_dieresis(s: StyleParams, y_base: float, compact: bool) -> pathops.Path:
    r = s.dot_radius * (0.82 if compact else 0.90)
    yc = y_base + r + 8.0
    return union_all([book_dot(212.0, yc, r), book_dot(388.0, yc, r)])


def _mark_ring(s: StyleParams, y_base: float, compact: bool) -> pathops.Path:
    r = 68.0 if compact else 78.0
    return calligraphic_oval_ring(CENTER_X, y_base + r - 4.0, r, r, s.stem_h * 0.72, s.stem_h * 0.70, stress_deg=0.0)


def _mark_macron(s: StyleParams, y_base: float, compact: bool) -> pathops.Path:
    return hbar(176.0, 424.0, y_base + (48.0 if compact else 58.0), s.stem_h * 0.86)


def _mark_breve(s: StyleParams, y_base: float, compact: bool) -> pathops.Path:
    yt = y_base + (104.0 if compact else 122.0)
    yb = y_base + 14.0
    seg: CubicSeg = ((188.0, yt), (218.0, yb - 12.0), (382.0, yb - 12.0), (412.0, yt))
    return modulated_stroke([seg], w_v=s.stem_h * 0.84, w_h=s.stem_h * 0.86, cap_start="round", cap_end="round")


def _mark_dotaccent(s: StyleParams, y_base: float, compact: bool) -> pathops.Path:
    r = s.dot_radius * (0.86 if compact else 0.94)
    return book_dot(CENTER_X, y_base + r + 10.0, r)


def _mark_hungarumlaut(s: StyleParams, y_base: float, compact: bool) -> pathops.Path:
    h = 104.0 if compact else 124.0
    w = s.stem_h * 0.84
    return union_all([
        diagonal_bar_butt(196.0, y_base, 282.0, y_base + h, w, round_caps=True),
        diagonal_bar_butt(308.0, y_base, 394.0, y_base + h, w, round_caps=True),
    ])


def _mark_cedilla(s: StyleParams, x_attach: float = CENTER_X) -> pathops.Path:
    neck = vstem(x_attach, -64.0, 14.0, s.stem_h * 0.76)
    seg: CubicSeg = (
        (x_attach - 10.0, -56.0),
        (x_attach + 72.0, -58.0),
        (x_attach + 76.0, -168.0),
        (x_attach - 58.0, -162.0),
    )
    hook = modulated_stroke([seg], w_v=s.stem_h * 0.86, w_h=s.stem_h * 0.80, cap_end="round")
    return union_all([neck, hook])


def _mark_ogonek(s: StyleParams, x_attach: float = 380.0) -> pathops.Path:
    seg: CubicSeg = (
        (x_attach, 18.0),
        (x_attach - 48.0, -48.0),
        (x_attach - 44.0, -152.0),
        (x_attach + 58.0, -146.0),
    )
    return modulated_stroke([seg], w_v=s.stem_h * 0.86, w_h=s.stem_h * 0.80, cap_end="round")


def _add_diacritics_and_accented_latin(
    s: StyleParams,
    upper: dict[str, pathops.Path],
    lower: dict[str, pathops.Path],
    reg,
) -> None:
    y_low = X_HEIGHT + 52.0
    y_cap = CAP_HEIGHT + 34.0

    def place_top(mark_fn, is_cap: bool, dx: float = 0.0) -> pathops.Path:
        m = mark_fn(s, y_cap if is_cap else y_low, compact=is_cap)
        if s.is_italic:
            m = slant_italic(m, s.slope_deg, pivot_y=(CAP_HEIGHT if is_cap else X_HEIGHT) * 0.5)
        return translate(m, dx, 0.0)

    # Standalone spacing modifiers
    reg(0x00A8, "dieresis", place_top(_mark_dieresis, False))
    reg(0x00AF, "macron", place_top(_mark_macron, True))
    reg(0x00B4, "acuteaccent", place_top(_mark_acute, False))
    reg(0x00B8, "cedilla", _mark_cedilla(s))
    reg(0x02C6, "circumflex", place_top(_mark_circumflex, False))
    reg(0x02C7, "caron", place_top(_mark_caron, False))
    reg(0x02D8, "breve", place_top(_mark_breve, False))
    reg(0x02D9, "dotaccent", place_top(_mark_dotaccent, False))
    reg(0x02DA, "ring", place_top(_mark_ring, False))
    reg(0x02DB, "ogonek", _mark_ogonek(s, CENTER_X))
    reg(0x02DC, "tilde", place_top(_mark_tilde, False))
    reg(0x02DD, "hungarumlaut", place_top(_mark_hungarumlaut, False))

    # Dotless i (U+0131) & florin f (U+0192) & Lslash / lslash
    reg(0x0131, "dotlessi", lower["dotlessi"])
    from .glyphs_lower import _ital_f

    reg(0x0192, "florin", slant_italic(_ital_f(s), 9.0, X_HEIGHT * 0.5) if not s.is_italic else lower["f"])

    lslash_bar_cap = diagonal_bar_butt(76.0, CAP_HEIGHT * 0.36, 266.0, CAP_HEIGHT * 0.58, s.stem_h * 0.88, round_caps=True)
    lslash_bar_low = diagonal_bar_butt(196.0, X_HEIGHT * 0.58, 412.0, X_HEIGHT * 0.84, s.stem_h * 0.86, round_caps=True)
    if s.is_italic:
        lslash_bar_cap = slant_italic(lslash_bar_cap, s.slope_deg, CAP_HEIGHT * 0.46)
        lslash_bar_low = slant_italic(lslash_bar_low, s.slope_deg, X_HEIGHT * 0.5)
    reg(0x0141, "Lslash", union_all([upper["L"], lslash_bar_cap]))
    reg(0x0142, "lslash", union_all([lower["l"], lslash_bar_low]))

    top_marks = {
        "grave": _mark_grave,
        "acute": _mark_acute,
        "circumflex": _mark_circumflex,
        "tilde": _mark_tilde,
        "dieresis": _mark_dieresis,
        "ring": _mark_ring,
        "caron": _mark_caron,
        "macron": _mark_macron,
        "breve": _mark_breve,
        "dotaccent": _mark_dotaccent,
        "hungarumlaut": _mark_hungarumlaut,
    }

    # Complete Latin-1 & Latin Extended-A table: (codepoint, glyph_name, base_key, is_cap, mark_kind)
    specs: list[tuple[int, str, str, bool, str]] = [
        # Uppercase Latin-1
        (0x00C0, "Agrave", "A", True, "grave"),
        (0x00C1, "Aacute", "A", True, "acute"),
        (0x00C2, "Acircumflex", "A", True, "circumflex"),
        (0x00C3, "Atilde", "A", True, "tilde"),
        (0x00C4, "Adieresis", "A", True, "dieresis"),
        (0x00C5, "Aring", "A", True, "ring"),
        (0x00C7, "Ccedilla", "C", True, "cedilla"),
        (0x00C8, "Egrave", "E", True, "grave"),
        (0x00C9, "Eacute", "E", True, "acute"),
        (0x00CA, "Ecircumflex", "E", True, "circumflex"),
        (0x00CB, "Edieresis", "E", True, "dieresis"),
        (0x00CC, "Igrave", "I", True, "grave"),
        (0x00CD, "Iacute", "I", True, "acute"),
        (0x00CE, "Icircumflex", "I", True, "circumflex"),
        (0x00CF, "Idieresis", "I", True, "dieresis"),
        (0x00D1, "Ntilde", "N", True, "tilde"),
        (0x00D2, "Ograve", "O", True, "grave"),
        (0x00D3, "Oacute", "O", True, "acute"),
        (0x00D4, "Ocircumflex", "O", True, "circumflex"),
        (0x00D5, "Otilde", "O", True, "tilde"),
        (0x00D6, "Odieresis", "O", True, "dieresis"),
        (0x00D9, "Ugrave", "U", True, "grave"),
        (0x00DA, "Uacute", "U", True, "acute"),
        (0x00DB, "Ucircumflex", "U", True, "circumflex"),
        (0x00DC, "Udieresis", "U", True, "dieresis"),
        (0x00DD, "Yacute", "Y", True, "acute"),
        # Lowercase Latin-1
        (0x00E0, "agrave", "a", False, "grave"),
        (0x00E1, "aacute", "a", False, "acute"),
        (0x00E2, "acircumflex", "a", False, "circumflex"),
        (0x00E3, "atilde", "a", False, "tilde"),
        (0x00E4, "adieresis", "a", False, "dieresis"),
        (0x00E5, "aring", "a", False, "ring"),
        (0x00E7, "ccedilla", "c", False, "cedilla"),
        (0x00E8, "egrave", "e", False, "grave"),
        (0x00E9, "eacute", "e", False, "acute"),
        (0x00EA, "ecircumflex", "e", False, "circumflex"),
        (0x00EB, "edieresis", "e", False, "dieresis"),
        (0x00EC, "igrave", "dotlessi", False, "grave"),
        (0x00ED, "iacute", "dotlessi", False, "acute"),
        (0x00EE, "icircumflex", "dotlessi", False, "circumflex"),
        (0x00EF, "idieresis", "dotlessi", False, "dieresis"),
        (0x00F1, "ntilde", "n", False, "tilde"),
        (0x00F2, "ograve", "o", False, "grave"),
        (0x00F3, "oacute", "o", False, "acute"),
        (0x00F4, "ocircumflex", "o", False, "circumflex"),
        (0x00F5, "otilde", "o", False, "tilde"),
        (0x00F6, "odieresis", "o", False, "dieresis"),
        (0x00F9, "ugrave", "u", False, "grave"),
        (0x00FA, "uacute", "u", False, "acute"),
        (0x00FB, "ucircumflex", "u", False, "circumflex"),
        (0x00FC, "udieresis", "u", False, "dieresis"),
        (0x00FD, "yacute", "y", False, "acute"),
        (0x00FF, "ydieresis", "y", False, "dieresis"),
        # Key Latin Extended-A
        (0x0100, "Amacron", "A", True, "macron"),
        (0x0101, "amacron", "a", False, "macron"),
        (0x0102, "Abreve", "A", True, "breve"),
        (0x0103, "abreve", "a", False, "breve"),
        (0x0104, "Aogonek", "A", True, "ogonek"),
        (0x0105, "aogonek", "a", False, "ogonek"),
        (0x0106, "Cacute", "C", True, "acute"),
        (0x0107, "cacute", "c", False, "acute"),
        (0x010C, "Ccaron", "C", True, "caron"),
        (0x010D, "ccaron", "c", False, "caron"),
        (0x0112, "Emacron", "E", True, "macron"),
        (0x0113, "emacron", "e", False, "macron"),
        (0x0118, "Eogonek", "E", True, "ogonek"),
        (0x0119, "eogonek", "e", False, "ogonek"),
        (0x011A, "Ecaron", "E", True, "caron"),
        (0x011B, "ecaron", "e", False, "caron"),
        (0x011E, "Gbreve", "G", True, "breve"),
        (0x011F, "gbreve", "g", False, "breve"),
        (0x012A, "Imacron", "I", True, "macron"),
        (0x012B, "imacron", "dotlessi", False, "macron"),
        (0x0130, "Idotaccent", "I", True, "dotaccent"),
        (0x0143, "Nacute", "N", True, "acute"),
        (0x0144, "nacute", "n", False, "acute"),
        (0x0147, "Ncaron", "N", True, "caron"),
        (0x0148, "ncaron", "n", False, "caron"),
        (0x014C, "Omacron", "O", True, "macron"),
        (0x014D, "omacron", "o", False, "macron"),
        (0x0150, "Ohungarumlaut", "O", True, "hungarumlaut"),
        (0x0151, "ohungarumlaut", "o", False, "hungarumlaut"),
        (0x0158, "Rcaron", "R", True, "caron"),
        (0x0159, "rcaron", "r", False, "caron"),
        (0x015A, "Sacute", "S", True, "acute"),
        (0x015B, "sacute", "s", False, "acute"),
        (0x015E, "Scedilla", "S", True, "cedilla"),
        (0x015F, "scedilla", "s", False, "cedilla"),
        (0x0160, "Scaron", "S", True, "caron"),
        (0x0161, "scaron", "s", False, "caron"),
        (0x016A, "Umacron", "U", True, "macron"),
        (0x016B, "umacron", "u", False, "macron"),
        (0x016E, "Uring", "U", True, "ring"),
        (0x016F, "uring", "u", False, "ring"),
        (0x0170, "Uhungarumlaut", "U", True, "hungarumlaut"),
        (0x0171, "uhungarumlaut", "u", False, "hungarumlaut"),
        (0x0178, "Ydieresis", "Y", True, "dieresis"),
        (0x0179, "Zacute", "Z", True, "acute"),
        (0x017A, "zacute", "z", False, "acute"),
        (0x017B, "Zdotaccent", "Z", True, "dotaccent"),
        (0x017C, "zdotaccent", "z", False, "dotaccent"),
        (0x017D, "Zcaron", "Z", True, "caron"),
        (0x017E, "zcaron", "z", False, "caron"),
    ]

    for cp, gname, bkey, is_cap, mkind in specs:
        base = upper[bkey] if is_cap else lower[bkey]
        if mkind == "cedilla":
            mark = _mark_cedilla(s, 310.0)
            if s.is_italic:
                mark = slant_italic(mark, s.slope_deg, 0.0)
        elif mkind == "ogonek":
            ax = 468.0 if bkey == "A" else (432.0 if bkey == "a" else 390.0)
            mark = _mark_ogonek(s, ax)
            if s.is_italic:
                mark = slant_italic(mark, s.slope_deg, 0.0)
        else:
            dx = 10.0 if (not is_cap and bkey == "dotlessi" and not s.is_italic) else 0.0
            mark = place_top(top_marks[mkind], is_cap, dx=dx)
        reg(cp, gname, union_all([base, mark]))


# ============================================================================
# 2. GREEK LETTERS COMMON IN CODE, MATH & SCIENCE
# ============================================================================


def _add_greek_symbols(s: StyleParams, reg) -> None:
    X = X_HEIGHT
    H = CAP_HEIGHT
    ov = s.overshoot

    # µ / μ (micro / mu)
    mu_L = vstem(160.0, DESCENDER, X, s.stem_v)
    mu_R = vstem(442.0, 0.0, X, s.stem_v)
    mu_arch: list[CubicSeg] = [
        ((160.0, 146.0), (160.0, 42.0), (226.0, -ov + s.stem_h * 0.5), (294.0, -ov + s.stem_h * 0.5)),
        ((294.0, -ov + s.stem_h * 0.5), (364.0, -ov + s.stem_h * 0.5), (416.0, 26.0), (442.0, 110.0)),
    ]
    mu = union_all([
        mu_L,
        mu_R,
        modulated_stroke(mu_arch, w_v=s.stem_v, w_h=s.stem_h, stress_deg=s.stress_deg),
        rect(442.0, 0.0, 504.0, s.serif_slab),
    ])
    if s.is_italic:
        mu = slant_italic(mu, s.slope_deg, X * 0.5)
    reg(0x00B5, "mu", mu)
    reg(0x03BC, "uni03BC", mu)

    # π (pi)
    pi_top = rect(102.0, X - s.stem_h, 502.0, X)
    pi_L = diagonal_limb(216.0, X - 10.0, 174.0, 0.0, s.stem_v * 0.90)
    pi_R_seg: CubicSeg = ((392.0, X - 10.0), (392.0, 128.0), (392.0, -4.0), (476.0, 34.0))
    pi = union_all([
        pi_top,
        pi_L,
        modulated_stroke([pi_R_seg], w_v=s.stem_v * 0.92, w_h=s.stem_h, cap_end="round"),
    ])
    if s.is_italic:
        pi = slant_italic(pi, s.slope_deg, X * 0.5)
    reg(0x03C0, "pi", pi)

    # λ (lambda)
    lam_main = diagonal_limb(186.0, ASCENDER, 474.0, 0.0, s.diag_thick * 0.95)
    lam_leg = diagonal_limb(318.0, X * 0.72, 126.0, 0.0, s.diag_thin * 0.95)
    lam_hook = hbar(124.0, 212.0, ASCENDER - s.stem_h * 0.5, s.stem_h * 0.92)
    lam = union_all([lam_main, lam_leg, lam_hook])
    if s.is_italic:
        lam = slant_italic(lam, s.slope_deg, X * 0.5)
    reg(0x03BB, "uni03BB", lam)

    # α (alpha)
    al_bowl = calligraphic_oval_ring(256.0, X * 0.5, 148.0, X * 0.5 + ov, s.bowl_v * 0.90, s.stem_h * 0.92, stress_deg=s.stress_deg)
    al_cross = diagonal_limb(472.0, X, 368.0, 24.0, s.stem_v * 0.86)
    al_tail = modulated_stroke([((384.0, 96.0), (402.0, 12.0), (446.0, -4.0), (502.0, 42.0))], w_v=s.stem_v * 0.86, w_h=s.stem_h * 0.88, cap_end="round")
    alpha = union_all([al_bowl, al_cross, al_tail])
    if s.is_italic:
        alpha = slant_italic(alpha, s.slope_deg, X * 0.5)
    reg(0x03B1, "alpha", alpha)

    # β (beta)
    from .glyphs_lower import _rom_germandbls

    beta = union_all([_rom_germandbls(s), vstem(160.0, DESCENDER, 10.0, s.stem_v)])
    if s.is_italic:
        beta = slant_italic(beta, s.slope_deg, X * 0.5)
    reg(0x03B2, "beta", beta)

    # γ (gamma)
    gam = union_all([
        diagonal_limb(134.0, X, 300.0, 12.0, s.diag_thick * 0.92),
        diagonal_limb(466.0, X, 256.0, DESCENDER, s.diag_thin * 0.94),
    ])
    reg(0x03B3, "gamma", slant_italic(gam, s.slope_deg, X * 0.5) if s.is_italic else gam)

    # δ (delta)
    del_b = calligraphic_oval_ring(300.0, X * 0.46, 178.0, X * 0.46 + ov, s.bowl_v * 0.90, s.stem_h * 0.92, stress_deg=s.stress_deg)
    del_top: CubicSeg = ((368.0, X * 0.84), (206.0, X + 52.0), (166.0, ASCENDER - 18.0), (424.0, ASCENDER - 8.0))
    delta = union_all([del_b, modulated_stroke([del_top], w_v=s.stem_v * 0.88, w_h=s.stem_h * 0.92, cap_end="lobe")])
    reg(0x03B4, "delta", slant_italic(delta, s.slope_deg, X * 0.5) if s.is_italic else delta)

    # ε (epsilon)
    eps_t = calligraphic_oval_ring(316.0, X * 0.74, 152.0, X * 0.27, s.bowl_v * 0.86, s.stem_h * 0.88)
    eps_b = calligraphic_oval_ring(312.0, X * 0.25, 168.0, X * 0.27, s.bowl_v * 0.88, s.stem_h * 0.90)
    eps = diff_path(union_all([eps_t, eps_b]), rect(348.0, X * 0.20, 600.0, X * 0.80))
    reg(0x03B5, "epsilon", slant_italic(eps, s.slope_deg, X * 0.5) if s.is_italic else eps)

    # θ (theta)
    th_r = calligraphic_oval_ring(CENTER_X, H * 0.5, 188.0, H * 0.5 + ov, s.bowl_v * 0.92, s.stem_h, stress_deg=s.stress_deg)
    theta = union_all([th_r, hbar(144.0, 456.0, H * 0.5, s.stem_h * 0.90)])
    reg(0x03B8, "theta", slant_italic(theta, s.slope_deg, H * 0.5) if s.is_italic else theta)
    reg(0x0398, "Theta", theta)

    # σ (sigma), τ (tau), φ (phi), ω (omega), ρ (rho)
    sig_o = calligraphic_oval_ring(278.0, X * 0.48, 172.0, X * 0.48 + ov, s.bowl_v * 0.90, s.stem_h * 0.92, stress_deg=s.stress_deg)
    sigma = union_all([sig_o, rect(278.0, X - s.stem_h * 0.92, 504.0, X)])
    reg(0x03C3, "sigma", slant_italic(sigma, s.slope_deg, X * 0.5) if s.is_italic else sigma)

    tau_s: CubicSeg = ((300.0, X - 10.0), (300.0, 96.0), (300.0, -4.0), (398.0, 32.0))
    tau = union_all([rect(118.0, X - s.stem_h, 482.0, X), modulated_stroke([tau_s], w_v=s.stem_v * 0.94, w_h=s.stem_h, cap_end="round")])
    reg(0x03C4, "tau", slant_italic(tau, s.slope_deg, X * 0.5) if s.is_italic else tau)

    phi = union_all([
        calligraphic_oval_ring(CENTER_X, X * 0.5, 198.0, X * 0.5 + ov, s.bowl_v * 0.90, s.stem_h * 0.92, stress_deg=s.stress_deg),
        vstem(CENTER_X, DESCENDER, ASCENDER - 40.0, s.stem_v * 0.86),
    ])
    reg(0x03C6, "phi", slant_italic(phi, s.slope_deg, X * 0.5) if s.is_italic else phi)
    Phi = union_all([
        calligraphic_oval_ring(CENTER_X, H * 0.5, 214.0, H * 0.34, s.bowl_v * 0.92, s.stem_h * 0.92),
        vstem(CENTER_X, 0.0, H, s.stem_v * 0.92),
        hbar(206.0, 394.0, H - s.serif_slab * 0.5, s.serif_slab),
        hbar(206.0, 394.0, s.serif_slab * 0.5, s.serif_slab),
    ])
    reg(0x03A6, "Phi", Phi)

    om_l = calligraphic_oval_ring(214.0, X * 0.5, 118.0, X * 0.5 + ov, s.bowl_v * 0.84, s.stem_h * 0.88)
    om_r = calligraphic_oval_ring(386.0, X * 0.5, 118.0, X * 0.5 + ov, s.bowl_v * 0.84, s.stem_h * 0.88)
    omega = diff_path(union_all([om_l, om_r]), rect(138.0, X * 0.58, 462.0, X + 50.0))
    reg(0x03C9, "omega", slant_italic(omega, s.slope_deg, X * 0.5) if s.is_italic else omega)

    rho = union_all([
        calligraphic_oval_ring(316.0, X * 0.5, 178.0, X * 0.5 + ov, s.bowl_v * 0.92, s.stem_h * 0.92, stress_deg=s.stress_deg),
        vstem(162.0, DESCENDER, X * 0.52, s.stem_v * 0.94),
    ])
    reg(0x03C1, "rho", slant_italic(rho, s.slope_deg, X * 0.5) if s.is_italic else rho)

    # Δ (Delta), Λ (Lambda), Π (Pi), Σ (Sigma), Ω (Omega)
    Delta = diff_path(
        union_all([
            diagonal_limb(CENTER_X - 6.0, H + 6.0, 96.0, 0.0, s.diag_thin),
            diagonal_limb(CENTER_X + 6.0, H + 6.0, 504.0, 0.0, s.diag_thick),
            rect(96.0, 0.0, 504.0, s.stem_h * 1.04),
        ]),
        rect(-50.0, H + 2.0, 650.0, H + 100.0),
    )
    reg(0x0394, "Delta", Delta)
    reg(0x2206, "increment", Delta)

    Lambda_g = diff_path(
        union_all([
            diagonal_limb(CENTER_X - 6.0, H + 6.0, 108.0, 0.0, s.diag_thin),
            diagonal_limb(CENTER_X + 6.0, H + 6.0, 492.0, 0.0, s.diag_thick),
        ]),
        rect(-50.0, H + 2.0, 650.0, H + 100.0),
    )
    reg(0x039B, "Lambda", Lambda_g)

    Pi_g = union_all([
        vstem(156.0, 0.0, H, s.stem_v),
        vstem(444.0, 0.0, H, s.stem_v),
        rect(96.0, H - s.stem_h, 504.0, H),
        rect(100.0, 0.0, 212.0, s.serif_slab),
        rect(388.0, 0.0, 500.0, s.serif_slab),
    ])
    reg(0x03A0, "Pi", Pi_g)
    reg(0x220F, "product", Pi_g)

    Sigma_g = union_all([
        rect(108.0, H - s.stem_h, 492.0, H),
        rect(108.0, 0.0, 496.0, s.stem_h * 1.04),
        diagonal_bar_butt(124.0, H - s.stem_h * 0.5, 328.0, H * 0.5, s.diag_thick * 0.92),
        diagonal_bar_butt(328.0, H * 0.5, 124.0, s.stem_h * 0.5, s.diag_thin * 0.96),
        vstem(472.0, H - 118.0, H, s.serif_slab),
        vstem(476.0, 0.0, 124.0, s.serif_slab),
    ])
    reg(0x03A3, "Sigma", Sigma_g)
    reg(0x2211, "summation", Sigma_g)

    om_ring = calligraphic_oval_ring(CENTER_X, H * 0.55, 206.0, H * 0.45 + ov, s.bowl_v * 0.96, s.stem_h, stress_deg=0.0)
    om_open = diff_path(om_ring, rect(188.0, 0.0, 412.0, 176.0))
    Omega_g = union_all([
        om_open,
        rect(84.0, 0.0, 232.0, s.stem_h * 1.02),
        rect(368.0, 0.0, 516.0, s.stem_h * 1.02),
        vstem(208.0, 0.0, 148.0, s.stem_h * 0.92),
        vstem(392.0, 0.0, 148.0, s.stem_h * 0.92),
    ])
    reg(0x03A9, "Omega", Omega_g)
    reg(0x2126, "ohm", Omega_g)


# ============================================================================
# 3. MATHEMATICAL & LOGICAL OPERATORS
# ============================================================================


def _add_math_operators(s: StyleParams, reg) -> None:
    ym = MATH_AXIS
    cw = s.code_stroke * 0.94

    # ¬ (logicalnot U+00AC)
    reg(0x00AC, "logicalnot", union_all([
        hbar(96.0, 496.0, ym + 46.0, cw),
        vstem(496.0 - cw * 0.5, ym - 126.0, ym + 46.0 + cw * 0.5, cw),
    ]))

    # − (true math minus U+2212), ⋅ (dot operator U+22C5), ∗ (asterisk math U+2217)
    reg(0x2212, "uni2212", hbar(106.0, 494.0, ym, cw))
    reg(0x2213, "uni2213", union_all([
        hbar(114.0, 486.0, ym + 144.0, cw),
        hbar(114.0, 486.0, ym - 76.0, cw),
        vstem(CENTER_X, ym - 240.0, ym + 88.0, cw),
    ]))
    reg(0x22C5, "dotmath", book_dot(CENTER_X, ym, s.dot_radius * 0.96))

    # ≠ (notequal U+2260), ≡ (equivalence U+2261), ≈ (approxequal U+2248)
    eq = union_all([hbar(100.0, 500.0, ym + 92.0, cw), hbar(100.0, 500.0, ym - 92.0, cw)])
    reg(0x2260, "notequal", union_all([eq, diagonal_limb(416.0, ym + 242.0, 184.0, ym - 242.0, cw * 0.94)]))
    reg(0x2261, "equivalence", union_all([
        hbar(100.0, 500.0, ym + 132.0, cw * 0.92),
        hbar(100.0, 500.0, ym, cw * 0.92),
        hbar(100.0, 500.0, ym - 132.0, cw * 0.92),
    ]))

    def wave(yc: float) -> pathops.Path:
        seg: CubicSeg = ((98.0, yc - 36.0), (218.0, yc + 98.0), (382.0, yc - 98.0), (502.0, yc + 36.0))
        return modulated_stroke([seg], w_v=cw * 0.94, w_h=cw * 0.90, stress_deg=14.0, cap_start="round", cap_end="round")

    reg(0x2248, "approxequal", union_all([wave(ym + 78.0), wave(ym - 78.0)]))

    # ≤ (lessequal U+2264) & ≥ (greaterequal U+2265)
    le_chev = union_all([
        diagonal_bar_butt(474.0, ym + 216.0, 126.0, ym + 56.0, cw, round_caps=True),
        diagonal_bar_butt(126.0, ym + 56.0, 474.0, ym - 104.0, cw, round_caps=True),
        hbar(118.0, 482.0, ym - 196.0, cw),
    ])
    reg(0x2264, "lessequal", le_chev)
    reg(0x2265, "greaterequal", scale_about(le_chev, -1.0, 1.0, CENTER_X, ym))

    # ∞ (infinity U+221E)
    inf_l = calligraphic_oval_ring(196.0, ym, 126.0, 134.0, cw * 0.86, cw * 0.82, stress_deg=12.0)
    inf_r = calligraphic_oval_ring(404.0, ym, 126.0, 134.0, cw * 0.86, cw * 0.82, stress_deg=-12.0)
    reg(0x221E, "infinity", union_all([inf_l, inf_r]))

    # √ (radical U+221A)
    reg(0x221A, "radical", union_all([
        hbar(76.0, 152.0, 260.0, cw * 0.88),
        diagonal_bar_butt(140.0, 264.0, 262.0, -56.0, cw * 0.96, round_caps=True),
        diagonal_bar_butt(262.0, -56.0, 488.0, PAREN_TOP - 16.0, cw * 0.88, round_caps=True),
        hbar(480.0, 564.0, PAREN_TOP - 16.0 - cw * 0.44, cw * 0.88),
    ]))

    # ∫ (integral U+222B)
    int_segs: list[CubicSeg] = [
        ((156.0, PAREN_BOT + 46.0), (222.0, PAREN_BOT - 12.0), (300.0, PAREN_BOT + 44.0), (300.0, 120.0)),
        ((300.0, 120.0), (300.0, 320.0), (300.0, 440.0), (300.0, PAREN_TOP - 140.0)),
        ((300.0, PAREN_TOP - 140.0), (300.0, PAREN_TOP + 12.0), (384.0, PAREN_TOP + 12.0), (444.0, PAREN_TOP - 46.0)),
    ]
    reg(0x222B, "integral", union_all([
        modulated_stroke(int_segs, w_v=s.stem_v * 0.94, w_h=s.stem_h * 0.92, stress_deg=10.0),
        book_dot(162.0, PAREN_BOT + 54.0, s.dot_radius * 0.84),
        book_dot(438.0, PAREN_TOP - 54.0, s.dot_radius * 0.84),
    ]))

    # ∂ (partialdiff U+2202)
    pd_b = calligraphic_oval_ring(296.0, 214.0, 184.0, 224.0, s.bowl_v * 0.90, s.stem_h * 0.92, stress_deg=s.stress_deg)
    pd_t: CubicSeg = ((474.0, 224.0), (484.0, 560.0), (366.0, ASCENDER + 8.0), (176.0, ASCENDER - 74.0))
    reg(0x2202, "partialdiff", union_all([
        pd_b,
        modulated_stroke([pd_t], w_v=s.bowl_v * 0.90, w_h=s.stem_h * 0.92, cap_end="lobe"),
    ]))

    # ∇ (nabla / gradient U+2207)
    from .glyphs_upper import _cap_A

    nabla = scale_about(
        diff_path(
            union_all([
                diagonal_limb(CENTER_X - 6.0, CAP_HEIGHT + 6.0, 96.0, 0.0, s.diag_thin),
                diagonal_limb(CENTER_X + 6.0, CAP_HEIGHT + 6.0, 504.0, 0.0, s.diag_thick),
                rect(96.0, 0.0, 504.0, s.stem_h * 1.04),
            ]),
            rect(-50.0, CAP_HEIGHT + 2.0, 650.0, CAP_HEIGHT + 100.0),
        ),
        1.0,
        -1.0,
        CENTER_X,
        CAP_HEIGHT * 0.5,
    )
    reg(0x2207, "gradient", nabla)

    # ∀ (universal U+2200) & ∃ (existential U+2203)
    forall = union_all([
        diagonal_limb(112.0, CAP_HEIGHT, CENTER_X - 4.0, -4.0, cw),
        diagonal_limb(488.0, CAP_HEIGHT, CENTER_X + 4.0, -4.0, cw),
        hbar(182.0, 418.0, CAP_HEIGHT * 0.62, cw * 0.92),
    ])
    reg(0x2200, "universal", forall)
    reg(0x2203, "existential", union_all([
        vstem(464.0, 0.0, CAP_HEIGHT, cw),
        rect(132.0, CAP_HEIGHT - cw, 464.0, CAP_HEIGHT),
        hbar(166.0, 464.0, CAP_HEIGHT * 0.50, cw * 0.94),
        rect(132.0, 0.0, 464.0, cw),
    ]))

    # ∅ (emptyset U+2205)
    emp_o = calligraphic_oval_ring(CENTER_X, ym + 44.0, 192.0, 214.0, cw * 0.94, cw * 0.90, stress_deg=0.0)
    reg(0x2205, "emptyset", union_all([
        emp_o,
        diagonal_bar_butt(114.0, ym - 208.0, 486.0, ym + 296.0, cw * 0.92, round_caps=True),
    ]))

    # ∧ ∨ ∩ ∪ ∈ ∉ ⊂ ⊃ ⊆ ⊇
    land = union_all([
        diagonal_bar_butt(124.0, ym - 184.0, CENTER_X, ym + 196.0, cw, round_caps=True),
        diagonal_bar_butt(CENTER_X, ym + 196.0, 476.0, ym - 184.0, cw, round_caps=True),
    ])
    reg(0x2227, "logicaland", land)
    reg(0x2228, "logicalor", scale_about(land, 1.0, -1.0, CENTER_X, ym))

    cup_arch: list[CubicSeg] = [
        ((134.0, ym + 196.0), (134.0, ym - 46.0), (134.0, ym - 186.0), (300.0, ym - 186.0)),
        ((300.0, ym - 186.0), (466.0, ym - 186.0), (466.0, ym - 46.0), (466.0, ym + 196.0)),
    ]
    cup = modulated_stroke(cup_arch, w_v=cw, w_h=cw * 0.94, cap_start="round", cap_end="round")
    reg(0x222A, "union", cup)
    reg(0x2229, "intersection", scale_about(cup, 1.0, -1.0, CENTER_X, ym))

    sub = rotate_about(cup, -90.0, CENTER_X, ym)
    sup = rotate_about(cup, 90.0, CENTER_X, ym)
    reg(0x2282, "propersubset", sub)
    reg(0x2283, "propersuperset", sup)
    reg(0x2286, "reflexsubset", union_all([translate(scale_about(sub, 1.0, 0.82, CENTER_X, ym), 0.0, 56.0), hbar(122.0, 478.0, ym - 188.0, cw * 0.92)]))
    reg(0x2287, "reflexsuperset", union_all([translate(scale_about(sup, 1.0, 0.82, CENTER_X, ym), 0.0, 56.0), hbar(122.0, 478.0, ym - 188.0, cw * 0.92)]))

    elem = union_all([sub, hbar(136.0, 468.0, ym, cw * 0.92)])
    reg(0x2208, "element", elem)
    reg(0x2209, "notelement", union_all([elem, diagonal_bar_butt(212.0, ym - 244.0, 396.0, ym + 244.0, cw * 0.88, round_caps=True)]))

    # ⊕ ⊗ ⊥ ∠ ⌈ ⌉ ⌊ ⌋ ⟨ ⟩
    c_ring = calligraphic_oval_ring(CENTER_X, ym, 206.0, 206.0, cw * 0.86, cw * 0.86, stress_deg=0.0)
    reg(0x2295, "circleplus", union_all([c_ring, hbar(104.0, 496.0, ym, cw * 0.84), vstem(CENTER_X, ym - 196.0, ym + 196.0, cw * 0.84)]))
    reg(0x2297, "circlemultiply", union_all([
        c_ring,
        diagonal_bar_butt(CENTER_X - 138.0, ym - 138.0, CENTER_X + 138.0, ym + 138.0, cw * 0.84),
        diagonal_bar_butt(CENTER_X - 138.0, ym + 138.0, CENTER_X + 138.0, ym - 138.0, cw * 0.84),
    ]))
    reg(0x22A5, "perpendicular", union_all([hbar(104.0, 496.0, ym - 178.0, cw), vstem(CENTER_X, ym - 178.0, ym + 206.0, cw)]))
    reg(0x2220, "angle", union_all([hbar(112.0, 492.0, ym - 168.0, cw), diagonal_bar_butt(124.0, ym - 164.0, 464.0, ym + 194.0, cw, round_caps=True)]))

    yt, yb = PAREN_TOP, PAREN_BOT
    ym_p = 0.5 * (yt + yb)
    sw = s.stem_v * 0.90
    sh = s.stem_h * 0.96
    lceil = union_all([vstem(222.0, yb, yt, sw), rect(222.0 - sw * 0.5, yt - sh, 434.0, yt)])
    lfloor = union_all([vstem(222.0, yb, yt, sw), rect(222.0 - sw * 0.5, yb, 434.0, yb + sh)])
    reg(0x2308, "uni2308", lceil)
    reg(0x2309, "uni2309", scale_about(lceil, -1.0, 1.0, CENTER_X, ym_p))
    reg(0x230A, "uni230A", lfloor)
    reg(0x230B, "uni230B", scale_about(lfloor, -1.0, 1.0, CENTER_X, ym_p))

    lang = union_all([
        diagonal_bar_butt(408.0, yt - 16.0, 184.0, ym_p, cw * 0.94, round_caps=True),
        diagonal_bar_butt(184.0, ym_p, 408.0, yb + 16.0, cw * 0.94, round_caps=True),
    ])
    reg(0x27E8, "uni27E8", lang)
    reg(0x27E9, "uni27E9", scale_about(lang, -1.0, 1.0, CENTER_X, ym_p))


# ============================================================================
# 4. ARROWS & TECHNICAL / KEYBOARD SYMBOLS
# ============================================================================


def _arrow_right(s: StyleParams, double: bool = False) -> pathops.Path:
    ym = MATH_AXIS
    cw = s.code_stroke * 0.90
    head = union_all([
        diagonal_bar_butt(326.0, ym + 166.0, 514.0, ym, cw, round_caps=True),
        diagonal_bar_butt(514.0, ym, 326.0, ym - 166.0, cw, round_caps=True),
    ])
    if not double:
        return union_all([hbar(72.0, 488.0, ym, cw), head])
    return union_all([
        hbar(72.0, 438.0, ym + 68.0, cw * 0.84),
        hbar(72.0, 438.0, ym - 68.0, cw * 0.84),
        head,
    ])


def _add_arrows_and_tech(s: StyleParams, reg) -> None:
    ym = MATH_AXIS
    cw = s.code_stroke * 0.90
    ar = _arrow_right(s, False)
    al = scale_about(ar, -1.0, 1.0, CENTER_X, ym)
    au = rotate_about(ar, 90.0, CENTER_X, ym)
    ad = rotate_about(ar, -90.0, CENTER_X, ym)

    reg(0x2192, "arrowright", ar)
    reg(0x2190, "arrowleft", al)
    reg(0x2191, "arrowup", au)
    reg(0x2193, "arrowdown", ad)
    reg(0x2196, "uni2196", rotate_about(ar, 135.0, CENTER_X, ym))
    reg(0x2197, "uni2197", rotate_about(ar, 45.0, CENTER_X, ym))
    reg(0x2198, "uni2198", rotate_about(ar, -45.0, CENTER_X, ym))
    reg(0x2199, "uni2199", rotate_about(ar, -135.0, CENTER_X, ym))

    lr = union_all([
        hbar(104.0, 496.0, ym, cw * 0.92),
        diagonal_bar_butt(228.0, ym + 132.0, 84.0, ym, cw * 0.90, round_caps=True),
        diagonal_bar_butt(84.0, ym, 228.0, ym - 132.0, cw * 0.90, round_caps=True),
        diagonal_bar_butt(372.0, ym + 132.0, 516.0, ym, cw * 0.90, round_caps=True),
        diagonal_bar_butt(516.0, ym, 372.0, ym - 132.0, cw * 0.90, round_caps=True),
    ])
    reg(0x2194, "arrowboth", lr)
    reg(0x2195, "arrowupdn", rotate_about(lr, 90.0, CENTER_X, ym))

    dar = _arrow_right(s, True)
    reg(0x21D2, "arrowdblright", dar)
    reg(0x21D0, "arrowdblleft", scale_about(dar, -1.0, 1.0, CENTER_X, ym))
    reg(0x21D1, "arrowdblup", rotate_about(dar, 90.0, CENTER_X, ym))
    reg(0x21D3, "arrowdbldown", rotate_about(dar, -90.0, CENTER_X, ym))
    reg(0x21D4, "arrowdblboth", union_all([
        hbar(148.0, 452.0, ym + 62.0, cw * 0.80),
        hbar(148.0, 452.0, ym - 62.0, cw * 0.80),
        diagonal_bar_butt(226.0, ym + 144.0, 76.0, ym, cw * 0.88, round_caps=True),
        diagonal_bar_butt(76.0, ym, 226.0, ym - 144.0, cw * 0.88, round_caps=True),
        diagonal_bar_butt(374.0, ym + 144.0, 524.0, ym, cw * 0.88, round_caps=True),
        diagonal_bar_butt(524.0, ym, 374.0, ym - 144.0, cw * 0.88, round_caps=True),
    ]))

    # ↦ (mapsto U+21A6) & ↵ / ⏎ (carriage return U+21B5 / U+23CE)
    reg(0x21A6, "uni21A6", union_all([ar, vstem(78.0, ym - 156.0, ym + 156.0, cw)]))
    ret = union_all([
        vstem(476.0, ym, ym + 266.0, cw * 0.92),
        hbar(124.0, 476.0 + cw * 0.46, ym, cw * 0.92),
        diagonal_bar_butt(254.0, ym + 132.0, 96.0, ym, cw * 0.92, round_caps=True),
        diagonal_bar_butt(96.0, ym, 254.0, ym - 132.0, cw * 0.92, round_caps=True),
    ])
    reg(0x21B5, "carriagereturn", ret)
    reg(0x23CE, "uni23CE", ret)

    # ␣ (open box space U+2423)
    reg(0x2423, "uni2423", union_all([
        hbar(76.0, 524.0, -76.0, cw * 0.88),
        vstem(76.0 + cw * 0.44, -76.0, 88.0, cw * 0.88),
        vstem(524.0 - cw * 0.44, -76.0, 88.0, cw * 0.88),
    ]))


# ============================================================================
# 5. TERMINAL BOX-DRAWING, BLOCKS & UI / STATUS SHAPES
# ============================================================================


def _box_arms(
    left: int = 0,
    right: int = 0,
    up: int = 0,
    down: int = 0,
    lw: float = 54.0,
    hw: float = 104.0,
) -> pathops.Path:
    """Construct exact edge-to-edge box-drawing connector: 0=none, 1=light, 2=heavy, 3=double."""
    cx, cy = CENTER_X, CELL_MID_Y
    parts: list[pathops.Path] = []
    dg = 66.0  # Double-line centerline offset
    dw = lw * 0.78

    def h_seg(x0: float, x1: float, mode: int) -> None:
        if mode == 1:
            parts.append(hbar(x0, x1, cy, lw))
        elif mode == 2:
            parts.append(hbar(x0, x1, cy, hw))
        elif mode == 3:
            parts.append(hbar(x0, x1, cy + dg, dw))
            parts.append(hbar(x0, x1, cy - dg, dw))

    def v_seg(y0: float, y1: float, mode: int) -> None:
        if mode == 1:
            parts.append(vstem(cx, y0, y1, lw))
        elif mode == 2:
            parts.append(vstem(cx, y0, y1, hw))
        elif mode == 3:
            parts.append(vstem(cx - dg, y0, y1, dw))
            parts.append(vstem(cx + dg, y0, y1, dw))

    # Extend arms slightly into center joint so light/heavy corners miter cleanly
    max_half_v = hw * 0.5 if (up == 2 or down == 2) else ((dg + dw * 0.5) if (up == 3 or down == 3) else (lw * 0.5 if (up or down) else 0.0))
    max_half_h = hw * 0.5 if (left == 2 or right == 2) else ((dg + dw * 0.5) if (left == 3 or right == 3) else (lw * 0.5 if (left or right) else 0.0))

    if left:
        h_seg(0.0, cx + (max_half_v if left != 3 else (dg + dw * 0.5 if (up == 3 or down == 3) else 0.0)), left)
    if right:
        h_seg(cx - (max_half_v if right != 3 else (dg + dw * 0.5 if (up == 3 or down == 3) else 0.0)), float(ADVANCE), right)
    if up:
        v_seg(cy - (max_half_h if up != 3 else (dg + dw * 0.5 if (left == 3 or right == 3) else 0.0)), CELL_TOP, up)
    if down:
        v_seg(CELL_BOT, cy + (max_half_h if down != 3 else (dg + dw * 0.5 if (left == 3 or right == 3) else 0.0)), down)

    res = union_all(parts)
    # Punch clean inner corner gap for double-line intersections (╔ ╗ ╚ ╝ ╠ ╣ ╦ ╩ ╬)
    if 3 in (left, right, up, down):
        hole_x0 = cx - dg + dw * 0.5
        hole_x1 = cx + dg - dw * 0.5
        hole_y0 = cy - dg + dw * 0.5
        hole_y1 = cy + dg - dw * 0.5
        cuts: list[pathops.Path] = []
        if left == 3 and right == 3 and up == 3 and down == 3:
            cuts.append(rect(hole_x0, hole_y0, hole_x1, hole_y1))
            cuts.append(rect(0.0, hole_y0, hole_x0, hole_y1))
            cuts.append(rect(hole_x1, hole_y0, 600.0, hole_y1))
            cuts.append(rect(hole_x0, CELL_BOT, hole_x1, hole_y0))
            cuts.append(rect(hole_x0, hole_y1, hole_x1, CELL_TOP))
        elif left == 3 and right == 3 and down == 3 and up == 0:
            cuts.append(rect(hole_x0, CELL_BOT, hole_x1, hole_y1))
        elif left == 3 and right == 3 and up == 3 and down == 0:
            cuts.append(rect(hole_x0, hole_y0, hole_x1, CELL_TOP))
        elif up == 3 and down == 3 and right == 3 and left == 0:
            cuts.append(rect(hole_x0, hole_y0, 600.0, hole_y1))
        elif up == 3 and down == 3 and left == 3 and right == 0:
            cuts.append(rect(0.0, hole_y0, hole_x1, hole_y1))
        elif right == 3 and down == 3 and left == 0 and up == 0:
            cuts.append(rect(hole_x0, CELL_BOT, 600.0, hole_y0))
        elif left == 3 and down == 3 and right == 0 and up == 0:
            cuts.append(rect(0.0, CELL_BOT, hole_x1, hole_y0))
        elif right == 3 and up == 3 and left == 0 and down == 0:
            cuts.append(rect(hole_x0, hole_y1, 600.0, CELL_TOP))
        elif left == 3 and up == 3 and right == 0 and down == 0:
            cuts.append(rect(0.0, hole_y1, hole_x1, CELL_TOP))
        if cuts:
            res = diff_path(res, union_all(cuts))
    return res


def _add_box_blocks_and_shapes(s: StyleParams, reg) -> None:
    lw = max(48.0, s.code_stroke * 0.76)
    hw = max(96.0, s.code_stroke * 1.44)

    box_map: list[tuple[int, int, int, int, int]] = [
        (0x2500, 1, 1, 0, 0),  # ─
        (0x2501, 2, 2, 0, 0),  # ━
        (0x2502, 0, 0, 1, 1),  # │
        (0x2503, 0, 0, 2, 2),  # ┃
        (0x250C, 0, 1, 0, 1),  # ┌
        (0x250F, 0, 2, 0, 2),  # ┏
        (0x2510, 1, 0, 0, 1),  # ┐
        (0x2513, 2, 0, 0, 2),  # ┓
        (0x2514, 0, 1, 1, 0),  # └
        (0x2517, 0, 2, 2, 0),  # ┗
        (0x2518, 1, 0, 1, 0),  # ┘
        (0x251B, 2, 0, 2, 0),  # ┛
        (0x251C, 0, 1, 1, 1),  # ├
        (0x2523, 0, 2, 2, 2),  # ┣
        (0x2524, 1, 0, 1, 1),  # ┤
        (0x252B, 2, 0, 2, 2),  # ┫
        (0x252C, 1, 1, 0, 1),  # ┬
        (0x2533, 2, 2, 0, 2),  # ┳
        (0x2534, 1, 1, 1, 0),  # ┴
        (0x253B, 2, 2, 2, 0),  # ┻
        (0x253C, 1, 1, 1, 1),  # ┼
        (0x254B, 2, 2, 2, 2),  # ╋
        (0x2550, 3, 3, 0, 0),  # ═
        (0x2551, 0, 0, 3, 3),  # ║
        (0x2554, 0, 3, 0, 3),  # ╔
        (0x2557, 3, 0, 0, 3),  # ╗
        (0x255A, 0, 3, 3, 0),  # ╚
        (0x255D, 3, 0, 3, 0),  # ╝
        (0x2560, 0, 3, 3, 3),  # ╠
        (0x2563, 3, 0, 3, 3),  # ╣
        (0x2566, 3, 3, 0, 3),  # ╦
        (0x2569, 3, 3, 3, 0),  # ╩
        (0x256C, 3, 3, 3, 3),  # ╬
        (0x2574, 1, 0, 0, 0),  # ╴
        (0x2575, 0, 0, 1, 0),  # ╵
        (0x2576, 0, 1, 0, 0),  # ╶
        (0x2577, 0, 0, 0, 1),  # ╷
    ]
    for cp, l_m, r_m, u_m, d_m in box_map:
        reg(cp, f"uni{cp:04X}", _box_arms(l_m, r_m, u_m, d_m, lw=lw, hw=hw))

    # Rounded box corners ╭ ╮ ╯ ╰ (U+256D..U+2570) — beloved by Neovim / Modern TUI borders!
    rad = 220.0
    cx, cy = CENTER_X, CELL_MID_Y
    arc_dr = union_all([
        hbar(cx + rad, 600.0, cy, lw),
        vstem(cx, CELL_BOT, cy - rad, lw),
        modulated_stroke(
            [((cx, cy - rad), (cx, cy - rad * 0.44), (cx + rad * 0.44, cy), (cx + rad, cy))],
            w_v=lw,
            w_h=lw,
            stress_deg=0.0,
        ),
    ])
    reg(0x256D, "uni256D", arc_dr)  # ╭
    reg(0x256E, "uni256E", scale_about(arc_dr, -1.0, 1.0, cx, cy))  # ╮
    reg(0x256F, "uni256F", scale_about(arc_dr, -1.0, -1.0, cx, cy))  # ╯
    reg(0x2570, "uni2570", scale_about(arc_dr, 1.0, -1.0, cx, cy))  # ╰

    # Dashed box lines ╌ ╍ ╎ ╏ & diagonals ╱ ╲ ╳
    reg(0x2504, "uni2504", union_all([hbar(20.0, 175.0, cy, lw), hbar(222.0, 378.0, cy, lw), hbar(425.0, 580.0, cy, lw)]))
    reg(0x254C, "uni254C", union_all([hbar(30.0, 265.0, cy, lw), hbar(335.0, 570.0, cy, lw)]))
    reg(0x254E, "uni254E", union_all([vstem(cx, CELL_BOT + 40.0, cy - 40.0, lw), vstem(cx, cy + 40.0, CELL_TOP - 40.0, lw)]))
    d_sl = diagonal_bar_butt(0.0, CELL_BOT, 600.0, CELL_TOP, lw)
    d_bs = diagonal_bar_butt(0.0, CELL_TOP, 600.0, CELL_BOT, lw)
    reg(0x2571, "uni2571", d_sl)
    reg(0x2572, "uni2572", d_bs)
    reg(0x2573, "uni2573", union_all([d_sl, d_bs]))

    # Block elements & TUI sparklines (U+2580..U+2595)
    ch = CELL_TOP - CELL_BOT
    reg(0x2580, "upblock", rect(0.0, cy, 600.0, CELL_TOP))  # ▀
    for k, cp in enumerate(range(0x2581, 0x2589), start=1):  # ▁..█ (1/8..8/8 height)
        gname = "block" if cp == 0x2588 else f"uni{cp:04X}"
        reg(cp, gname, rect(0.0, CELL_BOT, 600.0, CELL_BOT + ch * (k / 8.0)))
    for k, cp in enumerate(range(0x2589, 0x2590), start=1):  # ▉..▏ (7/8..1/8 width)
        frac = (8 - k) / 8.0
        gname = "lfblock" if cp == 0x258C else f"uni{cp:04X}"
        reg(cp, gname, rect(0.0, CELL_BOT, 600.0 * frac, CELL_TOP))
    reg(0x2590, "rtblock", rect(300.0, CELL_BOT, 600.0, CELL_TOP))  # ▐
    reg(0x2594, "uni2594", rect(0.0, CELL_TOP - ch / 8.0, 600.0, CELL_TOP))  # ▔
    reg(0x2595, "uni2595", rect(600.0 * 7.0 / 8.0, CELL_BOT, 600.0, CELL_TOP))  # ▕

    # Shades ░ ▒ ▓ (clean geometric dot-halftones crisp on E-Ink!)
    for cp, r_dot in [(0x2591, 26.0), (0x2592, 42.0), (0x2593, 58.0)]:
        dots: list[pathops.Path] = []
        for row in range(8):
            yy = CELL_BOT + (row + 0.5) * (ch / 8.0)
            for col in range(4):
                xx = ((col + (0.5 if row % 2 == 0 else 0.0)) * 150.0) % 600.0
                if 20.0 <= xx <= 580.0:
                    dots.append(rect(xx - r_dot, yy - r_dot, xx + r_dot, yy + r_dot))
        reg(cp, f"uni{cp:04X}", union_all(dots))

    # Geometric shapes, Git / TUI icons & status checkmarks
    ym = MATH_AXIS + 36.0
    reg(0x25A0, "filledbox", rect(116.0, ym - 184.0, 484.0, ym + 184.0))  # ■
    reg(0x25A1, "H22073", diff_path(rect(108.0, ym - 192.0, 492.0, ym + 192.0), rect(162.0, ym - 138.0, 438.0, ym + 138.0)))  # □
    reg(0x25AA, "H18543", rect(196.0, ym - 104.0, 404.0, ym + 104.0))  # ▪
    reg(0x25AB, "H18551", diff_path(rect(188.0, ym - 112.0, 412.0, ym + 112.0), rect(232.0, ym - 68.0, 368.0, ym + 68.0)))  # ▫

    tri_up = polygon([(CENTER_X, ym + 204.0), (104.0, ym - 156.0), (496.0, ym - 156.0)])
    reg(0x25B2, "triagup", tri_up)  # ▲
    reg(0x25BC, "triagdn", scale_about(tri_up, 1.0, -1.0, CENTER_X, ym))  # ▼
    reg(0x25B6, "uni25B6", rotate_about(tri_up, -90.0, CENTER_X, ym))  # ▶
    reg(0x25C0, "uni25C0", rotate_about(tri_up, 90.0, CENTER_X, ym))  # ◀

    diam = polygon([(CENTER_X, ym + 216.0), (498.0, ym), (CENTER_X, ym - 216.0), (102.0, ym)])
    reg(0x25C6, "uni25C6", diam)  # ◆
    reg(0x25C7, "uni25C7", diff_path(diam, scale_about(diam, 0.66, 0.66, CENTER_X, ym)))  # ◇
    reg(0x25CB, "circle", calligraphic_oval_ring(CENTER_X, ym, 198.0, 198.0, lw, lw, stress_deg=0.0))  # ○
    reg(0x25CF, "uni25CF", superellipse(CENTER_X, ym, 196.0, 196.0))  # ●
    reg(0x25CE, "uni25CE", union_all([
        calligraphic_oval_ring(CENTER_X, ym, 206.0, 206.0, lw * 0.88, lw * 0.88, stress_deg=0.0),
        superellipse(CENTER_X, ym, 86.0, 86.0),
    ]))  # ◎

    # ★ (U+2605) & ☆ (U+2606)
    star_pts: list[tuple[float, float]] = []
    for i in range(10):
        ang = math.radians(90.0 + i * 36.0)
        rad_i = 236.0 if i % 2 == 0 else 96.0
        star_pts.append((CENTER_X + rad_i * math.cos(ang), ym + rad_i * math.sin(ang)))
    star = polygon(star_pts)
    reg(0x2605, "uni2605", star)
    reg(0x2606, "uni2606", diff_path(star, scale_about(star, 0.60, 0.60, CENTER_X, ym)))

    # ✓ ✔ (checkmarks) & ✕ ✖ (crosses) & ⚡ (high voltage)
    chk = union_all([
        diagonal_bar_butt(106.0, ym - 16.0, 242.0, ym - 168.0, s.code_stroke * 0.96, round_caps=True),
        diagonal_bar_butt(242.0, ym - 168.0, 504.0, ym + 206.0, s.code_stroke * 0.96, round_caps=True),
    ])
    reg(0x2713, "uni2713", chk)
    reg(0x2714, "uni2714", union_all([
        diagonal_bar_butt(102.0, ym - 12.0, 242.0, ym - 172.0, s.code_stroke * 1.24, round_caps=True),
        diagonal_bar_butt(242.0, ym - 172.0, 508.0, ym + 210.0, s.code_stroke * 1.24, round_caps=True),
    ]))
    crs = union_all([
        diagonal_bar_butt(124.0, ym - 182.0, 476.0, ym + 182.0, s.code_stroke * 0.96, round_caps=True),
        diagonal_bar_butt(124.0, ym + 182.0, 476.0, ym - 182.0, s.code_stroke * 0.96, round_caps=True),
    ])
    reg(0x2715, "uni2715", crs)
    reg(0x2716, "uni2716", scale_about(crs, 1.06, 1.06, CENTER_X, ym))
    reg(0x2717, "uni2717", crs)
    reg(0x26A1, "uni26A1", polygon([(356.0, CAP_HEIGHT + 24.0), (132.0, 316.0), (294.0, 316.0), (236.0, -56.0), (474.0, 384.0), (312.0, 384.0)]))

    # ⚠ (warning triangle U+26A0)
    warn_outer = polygon([(CENTER_X, CAP_HEIGHT + 16.0), (66.0, -16.0), (534.0, -16.0)])
    warn_inner = polygon([(CENTER_X, CAP_HEIGHT - 96.0), (150.0, 40.0), (450.0, 40.0)])
    warn = union_all([
        diff_path(warn_outer, warn_inner),
        vstem(CENTER_X, 176.0, 436.0, lw * 1.04),
        book_dot(CENTER_X, 102.0, lw * 0.64),
    ])
    reg(0x26A0, "uni26A0", warn)

    # ⌘ (Place of interest / Command U+2318), ⌥ (Option U+2325), ⇧ (Shift U+21E7), ⌫ (Delete U+232B)
    cmd_sq = diff_path(rect(206.0, ym - 94.0, 394.0, ym + 94.0), rect(250.0, ym - 50.0, 350.0, ym + 50.0))
    cmd_loops = [
        calligraphic_oval_ring(168.0, ym + 132.0, 76.0, 76.0, lw * 0.84, lw * 0.84, stress_deg=0.0),
        calligraphic_oval_ring(432.0, ym + 132.0, 76.0, 76.0, lw * 0.84, lw * 0.84, stress_deg=0.0),
        calligraphic_oval_ring(168.0, ym - 132.0, 76.0, 76.0, lw * 0.84, lw * 0.84, stress_deg=0.0),
        calligraphic_oval_ring(432.0, ym - 132.0, 76.0, 76.0, lw * 0.84, lw * 0.84, stress_deg=0.0),
    ]
    reg(0x2318, "uni2318", union_all([cmd_sq, *cmd_loops]))
    reg(0x2325, "uni2325", union_all([
        hbar(84.0, 246.0, ym + 148.0, lw),
        diagonal_bar_butt(232.0, ym + 148.0, 396.0, ym - 148.0, lw, round_caps=True),
        hbar(384.0, 524.0, ym - 148.0, lw),
        hbar(346.0, 524.0, ym + 148.0, lw),
    ]))
    shf_out = polygon([(CENTER_X, ym + 240.0), (96.0, ym + 28.0), (208.0, ym + 28.0), (208.0, ym - 204.0), (392.0, ym - 204.0), (392.0, ym + 28.0), (504.0, ym + 28.0)])
    shf_in = polygon([(CENTER_X, ym + 168.0), (186.0, ym + 72.0), (256.0, ym + 72.0), (256.0, ym - 156.0), (344.0, ym - 156.0), (344.0, ym + 72.0), (414.0, ym + 72.0)])
    reg(0x21E7, "uni21E7", diff_path(shf_out, shf_in))


def _add_super_sub_and_number_sets(
    s: StyleParams,
    upper: dict[str, pathops.Path],
    lower: dict[str, pathops.Path],
    reg,
) -> None:
    from .glyphs_digits_punct import (
        _num_0_ring,
        _num_1,
        _num_2,
        _num_3,
        _num_4,
        _num_5,
        _num_6,
        _num_7,
        _num_8,
        _num_9,
        _p_equal,
        _p_minus,
        _p_paren,
        _p_plus,
    )

    digit_builders = {
        0: _num_0_ring,
        1: _num_1,
        2: _num_2,
        3: _num_3,
        4: _num_4,
        5: _num_5,
        6: _num_6,
        7: _num_7,
        8: _num_8,
        9: _num_9,
    }

    def to_sup(base: pathops.Path) -> pathops.Path:
        # Slightly bolder stroke scale + elevated cap zone for crisp 300 PPI E-Ink superscripts
        p = translate(scale_about(base, 0.60, 0.56, CENTER_X, FIG_HEIGHT), 0.0, CAP_HEIGHT - FIG_HEIGHT + 62.0)
        return slant_italic(p, s.slope_deg, CAP_HEIGHT * 0.6) if s.is_italic else p

    def to_sub(base: pathops.Path) -> pathops.Path:
        p = translate(scale_about(base, 0.60, 0.56, CENTER_X, 0.0), 0.0, -136.0)
        return slant_italic(p, s.slope_deg, 0.0) if s.is_italic else p

    sup_cps = {0: 0x2070, 4: 0x2074, 5: 0x2075, 6: 0x2076, 7: 0x2077, 8: 0x2078, 9: 0x2079}
    for d, cp in sup_cps.items():
        reg(cp, f"uni{cp:04X}", to_sup(digit_builders[d](s)))

    for d in range(10):
        cp = 0x2080 + d
        reg(cp, f"uni{cp:04X}", to_sub(digit_builders[d](s)))

    # Superscript/subscript +, -, =, (, ), n
    reg(0x207A, "uni207A", to_sup(translate(_p_plus(s), 0.0, 80.0)))
    reg(0x207B, "uni207B", to_sup(translate(_p_minus(s), 0.0, 80.0)))
    reg(0x207C, "uni207C", to_sup(translate(_p_equal(s), 0.0, 80.0)))
    reg(0x207D, "uni207D", to_sup(_p_paren(s, False)))
    reg(0x207E, "uni207E", to_sup(_p_paren(s, True)))
    reg(0x207F, "uni207F", translate(scale_about(lower["n"], 0.62, 0.60, CENTER_X, X_HEIGHT), 0.0, CAP_HEIGHT - X_HEIGHT + 44.0))

    reg(0x208A, "uni208A", to_sub(translate(_p_plus(s), 0.0, 40.0)))
    reg(0x208B, "uni208B", to_sub(translate(_p_minus(s), 0.0, 40.0)))
    reg(0x208C, "uni208C", to_sub(translate(_p_equal(s), 0.0, 40.0)))
    reg(0x208D, "uni208D", to_sub(_p_paren(s, False)))
    reg(0x208E, "uni208E", to_sub(_p_paren(s, True)))

    # True hollow Blackboard-bold number sets: ℂ (U+2102), ℕ (U+2115), ℙ (U+2119), ℚ (U+211A), ℝ (U+211D), ℤ (U+2124)
    H = CAP_HEIGHT
    slit = max(22.0, s.stem_v * 0.26)

    def maybe_slant(p: pathops.Path) -> pathops.Path:
        return slant_italic(p, s.slope_deg, pivot_y=H * 0.46) if s.is_italic else p

    # Widen main stroke slightly and carve crisp inner hollow slit so E-Ink shows clear double-struck white core!
    n_wide = union_all([upper["N"], maybe_slant(diagonal_limb(168.0, H, 468.0, 0.0, s.diag_thick * 0.90))])
    n_slit = maybe_slant(diagonal_limb(160.0, H - s.stem_h * 0.55, 460.0, s.stem_h * 0.55, slit))
    reg(0x2115, "uni2115", diff_path(diff_path(n_wide, n_slit), rect(-50.0, H, 650.0, H + 80.0)))

    z_wide = union_all([upper["Z"], maybe_slant(diagonal_limb(450.0, H - s.stem_h * 0.4, 152.0, s.stem_h * 0.4, s.diag_thick * 1.32))])
    z_slit = maybe_slant(diagonal_limb(450.0, H - s.stem_h * 0.95, 152.0, s.stem_h * 0.95, slit))
    reg(0x2124, "uni2124", diff_path(z_wide, z_slit))

    r_wide = union_all([upper["R"], maybe_slant(vstem(174.0, 0.0, H, s.stem_v * 1.36))])
    reg(0x211D, "uni211D", diff_path(r_wide, maybe_slant(vstem(166.0, s.stem_h * 0.9, H - s.stem_h * 0.9, slit))))

    p_wide = union_all([upper["P"], maybe_slant(vstem(182.0, 0.0, H, s.stem_v * 1.36))])
    reg(0x2119, "uni2119", diff_path(p_wide, maybe_slant(vstem(174.0, s.stem_h * 0.9, H - s.stem_h * 0.9, slit))))

    c_wide = union_all([upper["C"], maybe_slant(vstem(148.0, 120.0, H - 120.0, s.stem_v * 0.95))])
    reg(0x2102, "uni2102", diff_path(c_wide, maybe_slant(vstem(144.0, 156.0, H - 156.0, slit))))

    q_wide = union_all([upper["Q"], maybe_slant(vstem(132.0, 130.0, H - 130.0, s.stem_v * 0.95))])
    reg(0x211A, "uni211A", diff_path(q_wide, maybe_slant(vstem(128.0, 166.0, H - 166.0, slit))))

