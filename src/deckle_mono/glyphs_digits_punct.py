"""Lining E-Ink code numerals (0-9) and complete ASCII + editorial/currency punctuation.

Every punctuation mark is scaled and weighted specifically for E-Ink readability:
- Unmistakable `0` (editorial center diamond-dot default + `zero.slash` OpenType `zero`/`ss01`).
- Crisp `1` with angled flag nose and wide serif base (never confused with `l` or `I`).
- Open-aperture `2, 3, 5, 6, 9`, crisp open `4`, bracketed-beak `7`, balanced double-bowl `8`.
- Expressive book quotes, daggers, section/pilcrow marks, currency symbols, and code delimiters.
"""

from __future__ import annotations

import math
import pathops

from .geometry import (
    CubicSeg,
    arm_serif_v,
    book_dot,
    calligraphic_oval_ring,
    cap_serif,
    diagonal_bar_butt,
    diagonal_limb,
    diff_path,
    foot_serif,
    hbar,
    modulated_stroke,
    polygon,
    rect,
    rotate_about,
    scale_about,
    slant_italic,
    superellipse,
    terminal_beak,
    translate,
    union_all,
    vstem,
)
from .params import (
    CAP_HEIGHT,
    CENTER_X,
    DESCENDER,
    FIG_HEIGHT,
    MATH_AXIS,
    PAREN_BOT,
    PAREN_TOP,
    X_HEIGHT,
    StyleParams,
)


def build_digits_and_ascii_punct(s: StyleParams) -> dict[str, pathops.Path]:
    # Numerals & prose punctuation slant harmoniously in Italic; symmetric brackets/math stay clean or gently slanted
    slanted_raw: dict[str, pathops.Path] = {
        "zero": _num_0(s, slashed=False),
        "zero.slash": _num_0(s, slashed=True),
        "zero.plain": _num_0_ring(s),
        "one": _num_1(s),
        "two": _num_2(s),
        "three": _num_3(s),
        "four": _num_4(s),
        "five": _num_5(s),
        "six": _num_6(s),
        "seven": _num_7(s),
        "eight": _num_8(s),
        "nine": _num_9(s),
        "exclam": _p_exclam(s),
        "exclamdown": _p_exclamdown(s),
        "question": _p_question(s),
        "questiondown": _p_questiondown(s),
        "interrobang": _p_interrobang(s),
        "quotedbl": _p_quotedbl(s),
        "quotesingle": _p_quotesingle(s),
        "quoteleft": _p_quoteleft(s),
        "quoteright": _p_quoteright(s),
        "quotesinglbase": _p_quotesinglbase(s),
        "quotedblleft": _p_quotedblleft(s),
        "quotedblright": _p_quotedblright(s),
        "quotedblbase": _p_quotedblbase(s),
        "numbersign": _p_hash(s),
        "dollar": _p_dollar(s),
        "cent": _p_cent(s),
        "sterling": _p_sterling(s),
        "yen": _p_yen(s),
        "Euro": _p_euro(s),
        "currency": _p_currency(s),
        "rupee": _p_rupee(s),
        "ruble": _p_ruble(s),
        "bitcoin": _p_bitcoin(s),
        "percent": _p_percent(s),
        "perthousand": _p_perthousand(s),
        "ampersand": _p_ampersand(s),
        "period": _p_period(s),
        "comma": _p_comma(s),
        "colon": _p_colon(s),
        "semicolon": _p_semicolon(s),
        "ellipsis": _p_ellipsis(s),
        "periodcentered": _p_periodcentered(s),
        "bullet": _p_bullet(s),
        "triangularbullet": _p_tribullet(s),
        "referencemark": _p_refmark(s),
        "at": _p_at(s),
        "section": _p_section(s),
        "paragraph": _p_paragraph(s),
        "dagger": _p_dagger(s),
        "daggerdbl": _p_daggerdbl(s),
        " prime": _p_prime(s, False),
    }
    slanted_raw.pop(" prime")

    upright_or_mild: dict[str, pathops.Path] = {
        "parenleft": _p_paren(s, is_right=False),
        "parenright": _p_paren(s, is_right=True),
        "bracketleft": _p_bracket(s, is_right=False),
        "bracketright": _p_bracket(s, is_right=True),
        "braceleft": _p_brace(s, is_right=False),
        "braceright": _p_brace(s, is_right=True),
        "bar": _p_bar(s, broken=False),
        "brokenbar": _p_bar(s, broken=True),
        "slash": _p_slash(s, back=False),
        "backslash": _p_slash(s, back=True),
        "fraction": _p_fraction_slash(s),
        "underscore": _p_underscore(s),
        "hyphen": _p_hyphen(s),
        "softhyphen": _p_hyphen(s),
        "hyphentwo": _p_hyphen(s),
        "nonbreakinghyphen": _p_hyphen(s),
        "figuredash": _p_endash(s),
        "endash": _p_endash(s),
        "emdash": _p_emdash(s),
        "horizontalbar": _p_emdash(s),
        "plus": _p_plus(s),
        "minus": _p_minus(s),
        "plusminus": _p_plusminus(s),
        "minusplus": _p_minusplus(s),
        "multiply": _p_multiply(s),
        "divide": _p_divide(s),
        "equal": _p_equal(s),
        "less": _p_chevron(s, is_greater=False),
        "greater": _p_chevron(s, is_greater=True),
        "asciicircum": _p_caret(s),
        "asciitilde": _p_tilde(s),
        "grave": _p_grave(s),
        "acute": _p_acute(s),
        "asterisk": _p_asterisk(s),
        "guilsinglleft": _p_guillemet(s, double=False, right=False),
        "guilsinglright": _p_guillemet(s, double=False, right=True),
        "guillemotleft": _p_guillemet(s, double=True, right=False),
        "guillemotright": _p_guillemet(s, double=True, right=True),
        "degree": _p_degree(s),
        "copyright": _p_circled_letter(s, "C"),
        "registered": _p_circled_letter(s, "R"),
        "trademark": _p_trademark(s),
        "ordfeminine": _p_ordinal(s, "a"),
        "ordmasculine": _p_ordinal(s, "o"),
        "onesuperior": _p_sup_digit(s, 1),
        "twosuperior": _p_sup_digit(s, 2),
        "threesuperior": _p_sup_digit(s, 3),
        "onequarter": _p_vulgar_frac(s, 1, 4),
        "onehalf": _p_vulgar_frac(s, 1, 2),
        "threequarters": _p_vulgar_frac(s, 3, 4),
        "minute": _p_prime(s, double=False),
        "second": _p_prime(s, double=True),
    }

    out: dict[str, pathops.Path] = {}
    if s.is_italic:
        for k, v in slanted_raw.items():
            out[k] = slant_italic(v, s.slope_deg, pivot_y=FIG_HEIGHT * 0.46)
        # Code delimiters & operators take a subtle half-slant or zero-slant?
        # Subtle 4.5-deg optical slant on parens/slashes/quotes keeps rhythm while math stays crisp!
        for k, v in upright_or_mild.items():
            if k in {"slash", "backslash"}:
                out[k] = slant_italic(v, s.slope_deg * 0.45, pivot_y=MATH_AXIS)
            elif k in {"parenleft", "parenright", "bracketleft", "bracketright", "braceleft", "braceright"}:
                out[k] = slant_italic(v, s.slope_deg * 0.75, pivot_y=MATH_AXIS)
            else:
                out[k] = v
    else:
        out.update(slanted_raw)
        out.update(upright_or_mild)
    return out


# ============================================================================
# LINING E-INK CODE NUMERALS (0 - 9)
# ============================================================================


def _num_0_ring(s: StyleParams) -> pathops.Path:
    F = FIG_HEIGHT
    ov = s.overshoot
    cy = F * 0.5
    # Slightly narrower than capital O (196 vs 224) for instant silhouette distinction
    return calligraphic_oval_ring(CENTER_X, cy, 198.0, cy + ov, s.bowl_v * 0.96, s.stem_h, stress_deg=s.stress_deg)


def _num_0(s: StyleParams, slashed: bool) -> pathops.Path:
    ring = _num_0_ring(s)
    cy = FIG_HEIGHT * 0.5
    if slashed:
        slash = diagonal_bar_butt(158.0, 108.0, 442.0, FIG_HEIGHT - 108.0, s.stem_h * 0.88)
        return union_all([ring, slash])
    # Warm editorial diamond-oval center dot (clean, calm on E-Ink, zero counter dark-fill!)
    dot = rotate_about(superellipse(CENTER_X, cy, s.dot_radius * 0.88, s.dot_radius * 1.16, kappa=0.48), 8.0, CENTER_X, cy)
    return union_all([ring, dot])


def _num_1(s: StyleParams) -> pathops.Path:
    F = FIG_HEIGHT
    xS = 314.0
    stem = vstem(xS, 0.0, F, s.stem_v)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext * 1.65, s.serif_ext * 1.55, s.serif_slab, s.serif_bracket)
    # Crisp angled flag nose (distinct from lowercase l's short sloped wedge and capital I's flat top bar!)
    flag = diagonal_bar_butt(152.0, F - 122.0, xS + 10.0, F - 18.0, s.stem_h * 1.02, round_caps=False)
    body = union_all([stem, bs, flag])
    return diff_path(body, rect(-50.0, F + 4.0, 650.0, F + 100.0))


def _num_2(s: StyleParams) -> pathops.Path:
    F = FIG_HEIGHT
    ov = s.overshoot
    top_c = F + ov - s.stem_h * 0.5
    segs: list[CubicSeg] = [
        ((138.0, F * 0.74), (168.0, top_c + 4.0), (236.0, top_c), (304.0, top_c)),
        ((304.0, top_c), (412.0, top_c), (474.0, F * 0.84), (474.0, F * 0.71)),
        ((474.0, F * 0.71), (474.0, F * 0.54), (356.0, F * 0.40), (124.0, s.stem_h * 0.5)),
    ]
    curve = modulated_stroke(segs, w_v=s.bowl_v * 0.95, w_h=s.stem_h, stress_deg=s.stress_deg)
    lobe = book_dot(150.0, F * 0.71, s.dot_radius * 0.90, s.dot_radius * 0.84)
    base = rect(116.0, 0.0, 492.0, s.stem_h * 1.04)
    up_serif = arm_serif_v(492.0, s.stem_h * 1.04, s.stem_h * 1.04, 76.0, s.serif_slab, s.serif_bracket * 0.85, point_up=True)
    body = union_all([curve, lobe, base, up_serif])
    return diff_path(body, rect(-50.0, -100.0, 650.0, 0.0))


def _num_3(s: StyleParams) -> pathops.Path:
    F = FIG_HEIGHT
    ov = s.overshoot
    top_c = F + ov - s.stem_h * 0.5
    bot_c = -ov + s.stem_h * 0.5
    mid_y = F * 0.52
    upper: list[CubicSeg] = [
        ((144.0, F * 0.80), (182.0, top_c), (244.0, top_c), (304.0, top_c)),
        ((304.0, top_c), (404.0, top_c), (464.0, F * 0.86), (464.0, F * 0.74)),
        ((464.0, F * 0.74), (464.0, F * 0.60), (382.0, mid_y), (236.0, mid_y)),
    ]
    lower: list[CubicSeg] = [
        ((252.0, mid_y), (408.0, mid_y), (484.0, F * 0.41), (484.0, F * 0.25)),
        ((484.0, F * 0.25), (484.0, F * 0.08), (402.0, bot_c), (288.0, bot_c)),
        ((288.0, bot_c), (212.0, bot_c), (156.0, 18.0), (126.0, F * 0.19)),
    ]
    u = modulated_stroke(upper, w_v=s.bowl_v * 0.92, w_h=s.stem_h * 0.96, stress_deg=s.stress_deg)
    lw = modulated_stroke(lower, w_v=s.bowl_v * 0.96, w_h=s.stem_h, stress_deg=s.stress_deg)
    waist = hbar(228.0, 326.0, mid_y, s.stem_h * 0.94)
    t_lobe = book_dot(154.0, F * 0.77, s.dot_radius * 0.86, s.dot_radius * 0.80)
    b_lobe = book_dot(138.0, F * 0.21, s.dot_radius * 0.90, s.dot_radius * 0.84)
    return union_all([u, lw, waist, t_lobe, b_lobe])


def _num_4(s: StyleParams) -> pathops.Path:
    F = FIG_HEIGHT
    xS = 392.0
    y_bar = F * 0.33
    stem = vstem(xS, 0.0, F, s.stem_v * 0.96)
    bs = foot_serif(xS, 0.0, s.stem_v * 0.96, s.serif_ext * 1.15, s.serif_ext * 1.05, s.serif_slab, s.serif_bracket)
    diag = diagonal_limb(xS - 18.0, F, 102.0, y_bar, s.diag_thin * 1.02)
    bar = rect(96.0, y_bar - s.stem_h * 0.5, 512.0, y_bar + s.stem_h * 0.5)
    body = union_all([stem, bs, diag, bar])
    return diff_path(body, rect(-50.0, F, 650.0, F + 100.0))


def _num_5(s: StyleParams) -> pathops.Path:
    F = FIG_HEIGHT
    ov = s.overshoot
    bot_c = -ov + s.stem_h * 0.5
    top_bar = rect(166.0, F - s.stem_h * 1.04, 472.0, F)
    top_beak = arm_serif_v(472.0, F - s.stem_h * 1.04, -s.stem_h * 1.04, 52.0, s.serif_slab * 0.9, s.serif_bracket * 0.8, point_up=False)
    spine = diagonal_limb(188.0, F - 12.0, 162.0, F * 0.48, s.stem_h * 1.08)
    belly_segs: list[CubicSeg] = [
        ((154.0, F * 0.51), (222.0, F * 0.58), (284.0, F * 0.58), (318.0, F * 0.58)),
        ((318.0, F * 0.58), (424.0, F * 0.58), (484.0, F * 0.44), (484.0, F * 0.28)),
        ((484.0, F * 0.28), (484.0, F * 0.09), (402.0, bot_c), (286.0, bot_c)),
        ((286.0, bot_c), (212.0, bot_c), (156.0, 18.0), (128.0, F * 0.19)),
    ]
    belly = modulated_stroke(belly_segs, w_v=s.bowl_v * 0.96, w_h=s.stem_h, stress_deg=s.stress_deg)
    b_lobe = book_dot(140.0, F * 0.21, s.dot_radius * 0.90, s.dot_radius * 0.84)
    return union_all([top_bar, top_beak, spine, belly, b_lobe])


def _num_6(s: StyleParams) -> pathops.Path:
    """Wide-aperture `6` (and rotated `9`) so 8pt gutter `6 / 8 / 9` never blur together."""
    F = FIG_HEIGHT
    ov = s.overshoot
    b_top = F * 0.525
    b_cy = 0.5 * (-ov + b_top)
    b_ry = 0.5 * (b_top + ov)
    bowl = calligraphic_oval_ring(306.0, b_cy, 184.0, b_ry, s.bowl_v * 0.92, s.stem_h * 0.94, stress_deg=s.stress_deg)
    top_c = F + ov - s.stem_h * 0.5
    back_segs: list[CubicSeg] = [
        ((126.0, b_cy + 8.0), (124.0, F * 0.76), (214.0, top_c), (354.0, top_c)),
        ((354.0, top_c), (396.0, top_c), (428.0, top_c - 8.0), (450.0, F * 0.89)),
    ]
    back = modulated_stroke(back_segs, w_v=s.bowl_v * 0.95, w_h=s.stem_h * 0.96, stress_deg=s.stress_deg)
    lobe = book_dot(440.0, F * 0.885, s.dot_radius * 0.86, s.dot_radius * 0.80)
    return union_all([bowl, back, lobe])


def _num_7(s: StyleParams) -> pathops.Path:
    F = FIG_HEIGHT
    xL, xR = 122.0, 486.0
    top_bar = rect(xL, F - s.stem_h * 1.04, xR, F)
    beak = arm_serif_v(xL, F - s.stem_h * 1.04, -s.stem_h * 1.04, 78.0, s.serif_slab, s.serif_bracket * 0.9, point_up=False, point_left=True)
    stem_segs: list[CubicSeg] = [
        ((xR - 26.0, F - s.stem_h * 0.5), (376.0, F * 0.58), (284.0, F * 0.30), (242.0, 0.0)),
    ]
    diag = modulated_stroke(stem_segs, w_v=s.bowl_v * 1.02, w_h=s.stem_h, stress_deg=-12.0)
    body = union_all([top_bar, beak, diag])
    body = diff_path(body, rect(-50.0, -100.0, 650.0, 0.0))
    return diff_path(body, rect(xR, F - 200.0, 650.0, F + 50.0))


def _num_8(s: StyleParams) -> pathops.Path:
    F = FIG_HEIGHT
    ov = s.overshoot
    mid_y = F * 0.53
    top_bowl = calligraphic_oval_ring(
        CENTER_X,
        0.5 * (mid_y - s.stem_h * 0.45 + F + ov),
        168.0,
        0.5 * (F + ov - (mid_y - s.stem_h * 0.45)),
        s.bowl_v * 0.90,
        s.stem_h * 0.94,
        stress_deg=-s.stress_deg,
    )
    bot_bowl = calligraphic_oval_ring(
        CENTER_X,
        0.5 * (-ov + mid_y + s.stem_h * 0.45),
        192.0,
        0.5 * (mid_y + s.stem_h * 0.45 + ov),
        s.bowl_v * 0.95,
        s.stem_h * 0.96,
        stress_deg=s.stress_deg,
    )
    return union_all([top_bowl, bot_bowl])


def _num_9(s: StyleParams) -> pathops.Path:
    six = _num_6(s)
    return rotate_about(six, 180.0, CENTER_X, FIG_HEIGHT * 0.5)


# ============================================================================
# PUNCTUATION, DELIMITERS, OPERATORS & CURRENCY
# ============================================================================


def _p_period(s: StyleParams) -> pathops.Path:
    r = s.dot_radius * 1.12
    return book_dot(CENTER_X, r - 8.0, r, r * 1.03)


def _p_comma(s: StyleParams) -> pathops.Path:
    r = s.dot_radius * 1.08
    cy = r - 6.0
    head = book_dot(CENTER_X + 10.0, cy, r, r)
    tail_seg: CubicSeg = (
        (CENTER_X + 10.0 + r * 0.52, cy),
        (CENTER_X + 10.0 + r * 0.50, -56.0),
        (CENTER_X - 20.0, -124.0),
        (CENTER_X - 68.0, -152.0),
    )
    tail = modulated_stroke(
        [tail_seg],
        w_v=r * 1.08,
        w_h=r * 0.80,
        weight_fn=lambda t: 1.0 - 0.52 * t,
        cap_end="round",
    )
    return union_all([head, tail])


def _p_colon(s: StyleParams) -> pathops.Path:
    r = s.dot_radius * 1.08
    bot = book_dot(CENTER_X, r - 8.0, r, r * 1.03)
    top = book_dot(CENTER_X, X_HEIGHT - r + 4.0, r, r * 1.03)
    return union_all([bot, top])


def _p_semicolon(s: StyleParams) -> pathops.Path:
    r = s.dot_radius * 1.08
    top = book_dot(CENTER_X + 4.0, X_HEIGHT - r + 4.0, r, r * 1.03)
    bot = _p_comma(s)
    return union_all([top, bot])


def _p_ellipsis(s: StyleParams) -> pathops.Path:
    r = s.dot_radius * 0.86
    y = r - 6.0
    return union_all([
        book_dot(106.0, y, r, r * 1.03),
        book_dot(300.0, y, r, r * 1.03),
        book_dot(494.0, y, r, r * 1.03),
    ])


def _p_periodcentered(s: StyleParams) -> pathops.Path:
    r = s.dot_radius * 1.08
    return book_dot(CENTER_X, MATH_AXIS, r, r * 1.03)


def _p_bullet(s: StyleParams) -> pathops.Path:
    r = s.dot_radius * 1.62
    return superellipse(CENTER_X, MATH_AXIS + 24.0, r, r)


def _p_tribullet(s: StyleParams) -> pathops.Path:
    cy = MATH_AXIS + 24.0
    return polygon([(196.0, cy - 96.0), (424.0, cy), (196.0, cy + 96.0)])


def _p_refmark(s: StyleParams) -> pathops.Path:
    cy = MATH_AXIS + 30.0
    w = s.stem_h * 0.78
    d1 = diagonal_bar_butt(140.0, cy - 160.0, 460.0, cy + 160.0, w, round_caps=True)
    d2 = diagonal_bar_butt(140.0, cy + 160.0, 460.0, cy - 160.0, w, round_caps=True)
    r = s.dot_radius * 0.70
    dots = [
        book_dot(300.0, cy + 142.0, r),
        book_dot(300.0, cy - 142.0, r),
        book_dot(158.0, cy, r),
        book_dot(442.0, cy, r),
    ]
    return union_all([d1, d2, *dots])


def _p_exclam(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    r = s.dot_radius * 1.12
    dot = book_dot(CENTER_X, r - 8.0, r, r * 1.03)
    # Classic tapered editorial teardrop exclamation stem
    top_r = s.stem_v * 0.62
    bot_r = s.stem_v * 0.34
    top_cap = book_dot(CENTER_X, H - top_r, top_r, top_r)
    bot_cap = book_dot(CENTER_X, 206.0, bot_r, bot_r)
    body = polygon([
        (CENTER_X - top_r, H - top_r),
        (CENTER_X + top_r, H - top_r),
        (CENTER_X + bot_r, 206.0),
        (CENTER_X - bot_r, 206.0),
    ])
    return union_all([dot, top_cap, bot_cap, body])


def _p_exclamdown(s: StyleParams) -> pathops.Path:
    return rotate_about(_p_exclam(s), 180.0, CENTER_X, X_HEIGHT * 0.5)


def _p_question(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    ov = s.overshoot
    r = s.dot_radius * 1.12
    dot = book_dot(290.0, r - 8.0, r, r * 1.03)
    top_c = H + ov - s.stem_h * 0.5
    segs: list[CubicSeg] = [
        ((148.0, H * 0.76), (176.0, top_c), (242.0, top_c), (306.0, top_c)),
        ((306.0, top_c), (414.0, top_c), (474.0, H * 0.84), (474.0, H * 0.70)),
        ((474.0, H * 0.70), (474.0, H * 0.53), (292.0, H * 0.49), (290.0, 206.0)),
    ]
    curve = modulated_stroke(segs, w_v=s.bowl_v * 0.96, w_h=s.stem_h, stress_deg=s.stress_deg, cap_end="round")
    lobe = book_dot(162.0, H * 0.74, s.dot_radius * 0.92, s.dot_radius * 0.86)
    return union_all([dot, curve, lobe])


def _p_questiondown(s: StyleParams) -> pathops.Path:
    return rotate_about(_p_question(s), 180.0, CENTER_X, X_HEIGHT * 0.5)


def _p_interrobang(s: StyleParams) -> pathops.Path:
    return union_all([_p_question(s), _p_exclam(s)])


def _single_straight_quote(cx: float, s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT + 24.0
    y_bot = H - 246.0
    top_r = s.stem_v * 0.58
    bot_r = s.stem_v * 0.34
    return union_all([
        book_dot(cx, H - top_r, top_r, top_r),
        book_dot(cx, y_bot, bot_r, bot_r),
        polygon([(cx - top_r, H - top_r), (cx + top_r, H - top_r), (cx + bot_r, y_bot), (cx - bot_r, y_bot)]),
    ])


def _p_quotesingle(s: StyleParams) -> pathops.Path:
    return _single_straight_quote(CENTER_X, s)


def _p_quotedbl(s: StyleParams) -> pathops.Path:
    return union_all([_single_straight_quote(204.0, s), _single_straight_quote(396.0, s)])


def _curly_single(cx: float, cy_head: float, point_down: bool, s: StyleParams) -> pathops.Path:
    r = s.dot_radius * 0.96
    head = book_dot(cx, cy_head, r, r)
    if point_down:
        seg: CubicSeg = ((cx + r * 0.52, cy_head), (cx + r * 0.50, cy_head - 58.0), (cx - 24.0, cy_head - 120.0), (cx - 66.0, cy_head - 146.0))
    else:
        seg = ((cx - r * 0.52, cy_head), (cx - r * 0.50, cy_head + 58.0), (cx + 24.0, cy_head + 120.0), (cx + 66.0, cy_head + 146.0))
    tail = modulated_stroke([seg], w_v=r * 1.04, w_h=r * 0.78, weight_fn=lambda t: 1.0 - 0.50 * t, cap_end="round")
    return union_all([head, tail])


def _p_quoteright(s: StyleParams) -> pathops.Path:
    return _curly_single(312.0, CAP_HEIGHT - 44.0, point_down=True, s=s)


def _p_quoteleft(s: StyleParams) -> pathops.Path:
    return _curly_single(288.0, CAP_HEIGHT - 166.0, point_down=False, s=s)


def _p_quotesinglbase(s: StyleParams) -> pathops.Path:
    return _p_comma(s)


def _p_quotedblright(s: StyleParams) -> pathops.Path:
    y = CAP_HEIGHT - 44.0
    return union_all([_curly_single(212.0, y, True, s), _curly_single(414.0, y, True, s)])


def _p_quotedblleft(s: StyleParams) -> pathops.Path:
    y = CAP_HEIGHT - 166.0
    return union_all([_curly_single(188.0, y, False, s), _curly_single(390.0, y, False, s)])


def _p_quotedblbase(s: StyleParams) -> pathops.Path:
    r = s.dot_radius * 0.96
    y = r - 6.0
    return union_all([_curly_single(210.0, y, True, s), _curly_single(412.0, y, True, s)])


def _p_prime(s: StyleParams, double: bool) -> pathops.Path:
    def one(cx: float) -> pathops.Path:
        return diagonal_bar_butt(cx + 38.0, CAP_HEIGHT + 18.0, cx - 28.0, CAP_HEIGHT - 216.0, s.stem_h * 0.96, round_caps=True)

    if double:
        return union_all([one(206.0), one(394.0)])
    return one(CENTER_X)


def _p_paren(s: StyleParams, is_right: bool) -> pathops.Path:
    yt, yb = PAREN_TOP, PAREN_BOT
    ym = 0.5 * (yt + yb)
    segs: list[CubicSeg] = [
        ((396.0, yt), (252.0, yt - 134.0), (196.0, ym + 168.0), (196.0, ym)),
        ((196.0, ym), (196.0, ym - 168.0), (252.0, yb + 134.0), (396.0, yb)),
    ]
    p = modulated_stroke(
        segs,
        w_v=s.stem_v * 0.96,
        w_h=s.stem_h * 0.80,
        stress_deg=0.0,
        weight_fn=lambda t: 0.68 + 0.36 * math.sin(math.pi * t),
        cap_start="round",
        cap_end="round",
    )
    if is_right:
        return scale_about(p, -1.0, 1.0, CENTER_X, ym)
    return p


def _p_bracket(s: StyleParams, is_right: bool) -> pathops.Path:
    yt, yb = PAREN_TOP, PAREN_BOT
    ym = 0.5 * (yt + yb)
    xS = 222.0
    xTip = 418.0
    sw = s.stem_v * 0.92
    sh = s.stem_h * 0.98
    p = union_all([
        vstem(xS, yb, yt, sw),
        rect(xS - sw * 0.5, yt - sh, xTip, yt),
        rect(xS - sw * 0.5, yb, xTip, yb + sh),
    ])
    if is_right:
        return scale_about(p, -1.0, 1.0, CENTER_X, ym)
    return p


def _p_brace(s: StyleParams, is_right: bool) -> pathops.Path:
    yt, yb = PAREN_TOP, PAREN_BOT
    ym = 0.5 * (yt + yb)
    upper: list[CubicSeg] = [
        ((416.0, yt - 18.0), (308.0, yt - 18.0), (284.0, yt - 78.0), (284.0, yt - 168.0)),
        ((284.0, yt - 168.0), (284.0, ym + 98.0), (254.0, ym + 34.0), (166.0, ym)),
    ]
    lower: list[CubicSeg] = [
        ((166.0, ym), (254.0, ym - 34.0), (284.0, ym - 98.0), (284.0, yb + 168.0)),
        ((284.0, yb + 168.0), (284.0, yb + 78.0), (308.0, yb + 18.0), (416.0, yb + 18.0)),
    ]
    p = union_all([
        modulated_stroke(upper, w_v=s.stem_v * 0.92, w_h=s.stem_h * 0.88, stress_deg=0.0, cap_start="round", cap_end="round"),
        modulated_stroke(lower, w_v=s.stem_v * 0.92, w_h=s.stem_h * 0.88, stress_deg=0.0, cap_start="round", cap_end="round"),
    ])
    if is_right:
        return scale_about(p, -1.0, 1.0, CENTER_X, ym)
    return p


def _p_bar(s: StyleParams, broken: bool) -> pathops.Path:
    yt, yb = PAREN_TOP + 12.0, PAREN_BOT - 12.0
    w = s.code_stroke * 0.96
    if not broken:
        return vstem(CENTER_X, yb, yt, w)
    ym = 0.5 * (yt + yb)
    return union_all([vstem(CENTER_X, yb, ym - 66.0, w), vstem(CENTER_X, ym + 66.0, yt, w)])


def _p_slash(s: StyleParams, back: bool) -> pathops.Path:
    yt, yb = PAREN_TOP - 16.0, PAREN_BOT + 36.0
    if back:
        return diagonal_limb(132.0, yt, 468.0, yb, s.code_stroke * 0.96)
    return diagonal_limb(468.0, yt, 132.0, yb, s.code_stroke * 0.96)


def _p_fraction_slash(s: StyleParams) -> pathops.Path:
    return diagonal_limb(492.0, FIG_HEIGHT + 24.0, 108.0, -24.0, s.stem_h * 0.92)


def _p_underscore(s: StyleParams) -> pathops.Path:
    return hbar(46.0, 554.0, -108.0, s.code_stroke * 0.96)


def _p_hyphen(s: StyleParams) -> pathops.Path:
    return hbar(134.0, 466.0, MATH_AXIS, s.code_stroke)


def _p_endash(s: StyleParams) -> pathops.Path:
    return hbar(76.0, 524.0, MATH_AXIS, s.code_stroke * 0.96)


def _p_emdash(s: StyleParams) -> pathops.Path:
    return hbar(18.0, 582.0, MATH_AXIS, s.code_stroke * 0.96)


def _p_minus(s: StyleParams) -> pathops.Path:
    return hbar(106.0, 494.0, MATH_AXIS, s.code_stroke)


def _p_plus(s: StyleParams) -> pathops.Path:
    r = 194.0
    return union_all([
        hbar(CENTER_X - r, CENTER_X + r, MATH_AXIS, s.code_stroke),
        vstem(CENTER_X, MATH_AXIS - r, MATH_AXIS + r, s.code_stroke),
    ])


def _p_plusminus(s: StyleParams) -> pathops.Path:
    r = 186.0
    yc = MATH_AXIS + 76.0
    return union_all([
        hbar(CENTER_X - r, CENTER_X + r, yc, s.code_stroke * 0.94),
        vstem(CENTER_X, yc - r + 18.0, yc + r - 18.0, s.code_stroke * 0.94),
        hbar(CENTER_X - r, CENTER_X + r, MATH_AXIS - 144.0, s.code_stroke * 0.94),
    ])


def _p_minusplus(s: StyleParams) -> pathops.Path:
    return scale_about(_p_plusminus(s), 1.0, -1.0, CENTER_X, MATH_AXIS)


def _p_multiply(s: StyleParams) -> pathops.Path:
    r = 152.0
    w = s.code_stroke * 0.96
    return union_all([
        diagonal_bar_butt(CENTER_X - r, MATH_AXIS - r, CENTER_X + r, MATH_AXIS + r, w),
        diagonal_bar_butt(CENTER_X - r, MATH_AXIS + r, CENTER_X + r, MATH_AXIS - r, w),
    ])


def _p_divide(s: StyleParams) -> pathops.Path:
    dr = s.dot_radius * 0.96
    return union_all([
        hbar(106.0, 494.0, MATH_AXIS, s.code_stroke),
        book_dot(CENTER_X, MATH_AXIS + 148.0, dr),
        book_dot(CENTER_X, MATH_AXIS - 148.0, dr),
    ])


def _p_equal(s: StyleParams) -> pathops.Path:
    gap = 92.0
    return union_all([
        hbar(104.0, 496.0, MATH_AXIS + gap, s.code_stroke * 0.96),
        hbar(104.0, 496.0, MATH_AXIS - gap, s.code_stroke * 0.96),
    ])


def _p_chevron(s: StyleParams, is_greater: bool) -> pathops.Path:
    ym = MATH_AXIS
    dy = 176.0
    xTip = 122.0
    xOpen = 474.0
    w = s.code_stroke * 0.96
    top = diagonal_bar_butt(xOpen, ym + dy, xTip, ym, w, round_caps=True)
    bot = diagonal_bar_butt(xTip, ym, xOpen, ym - dy, w, round_caps=True)
    p = union_all([top, bot])
    if is_greater:
        return scale_about(p, -1.0, 1.0, CENTER_X, ym)
    return p


def _p_guillemet(s: StyleParams, double: bool, right: bool) -> pathops.Path:
    def small_chev(cx: float) -> pathops.Path:
        ym = X_HEIGHT * 0.48
        dy = 128.0
        w = s.stem_h * 0.96
        p = union_all([
            diagonal_bar_butt(cx + 72.0, ym + dy, cx - 72.0, ym, w, round_caps=True),
            diagonal_bar_butt(cx - 72.0, ym, cx + 72.0, ym - dy, w, round_caps=True),
        ])
        return scale_about(p, -1.0, 1.0, cx, ym) if right else p

    if double:
        return union_all([small_chev(206.0), small_chev(394.0)])
    return small_chev(CENTER_X)


def _p_caret(s: StyleParams) -> pathops.Path:
    """Operator-height programming caret / bitwise XOR (`packed_hdr ^ hdr_mask[0]`)."""
    yt = 576.0
    yb = 294.0
    w = s.code_stroke * 0.98
    return union_all([
        diagonal_bar_butt(112.0, yb, CENTER_X, yt, w, round_caps=True),
        diagonal_bar_butt(CENTER_X, yt, 488.0, yb, w, round_caps=True),
    ])


def _p_tilde(s: StyleParams) -> pathops.Path:
    ym = MATH_AXIS
    seg: CubicSeg = ((98.0, ym - 44.0), (218.0, ym + 116.0), (382.0, ym - 116.0), (502.0, ym + 44.0))
    return modulated_stroke([seg], w_v=s.code_stroke * 0.98, w_h=s.code_stroke * 0.92, stress_deg=15.0, cap_start="round", cap_end="round")


def _p_grave(s: StyleParams) -> pathops.Path:
    return diagonal_bar_butt(232.0, CAP_HEIGHT + 44.0, 368.0, CAP_HEIGHT - 102.0, s.stem_h * 1.06, round_caps=True)


def _p_acute(s: StyleParams) -> pathops.Path:
    return scale_about(_p_grave(s), -1.0, 1.0, CENTER_X, CAP_HEIGHT)


def _p_asterisk(s: StyleParams) -> pathops.Path:
    """Crisp 5-lobed typographic book star sized prominently for code pointers/globs."""
    cy = CAP_HEIGHT - 148.0
    r_out = 166.0
    arms: list[pathops.Path] = [book_dot(CENTER_X, cy, s.code_stroke * 0.56)]
    for k in range(5):
        ang = math.radians(90.0 + k * 72.0)
        tx = CENTER_X + r_out * math.cos(ang)
        ty = cy + r_out * math.sin(ang)
        arm = diagonal_bar_butt(CENTER_X, cy, tx, ty, s.code_stroke * 0.78, round_caps=True)
        lobe = book_dot(tx, ty, s.code_stroke * 0.54)
        arms.extend([arm, lobe])
    return union_all(arms)


def _p_hash(s: StyleParams) -> pathops.Path:
    F = FIG_HEIGHT
    w = s.code_stroke * 0.86
    d1 = diagonal_limb(246.0, F, 186.0, 0.0, w)
    d2 = diagonal_limb(414.0, F, 354.0, 0.0, w)
    b1 = hbar(88.0, 512.0, F * 0.65, w)
    b2 = hbar(88.0, 512.0, F * 0.35, w)
    return union_all([d1, d2, b1, b2])


def _p_dollar(s: StyleParams) -> pathops.Path:
    from .glyphs_upper import _cap_S

    body = scale_about(_cap_S(s), 0.96, (FIG_HEIGHT / CAP_HEIGHT), CENTER_X, 0.0)
    bar = vstem(CENTER_X, -72.0, FIG_HEIGHT + 72.0, s.stem_h * 0.94)
    return union_all([body, bar])


def _p_cent(s: StyleParams) -> pathops.Path:
    from .glyphs_lower import _rom_c

    c = _rom_c(s)
    bar = diagonal_limb(334.0, X_HEIGHT + 92.0, 274.0, -92.0, s.stem_h * 0.88)
    return union_all([c, bar])


def _p_sterling(s: StyleParams) -> pathops.Path:
    F = FIG_HEIGHT
    ov = s.overshoot
    top_c = F + ov - s.stem_h * 0.5
    segs: list[CubicSeg] = [
        ((456.0, F * 0.78), (426.0, top_c), (366.0, top_c), (324.0, top_c)),
        ((324.0, top_c), (234.0, top_c), (196.0, F * 0.82), (196.0, F * 0.62)),
        ((196.0, F * 0.62), (196.0, F * 0.34), (176.0, 118.0), (118.0, 26.0)),
    ]
    spine = modulated_stroke(segs, w_v=s.stem_v * 0.96, w_h=s.stem_h, stress_deg=s.stress_deg)
    lobe = book_dot(444.0, F * 0.76, s.dot_radius * 0.88, s.dot_radius * 0.82)
    cross = hbar(106.0, 412.0, F * 0.48, s.stem_h * 0.92)
    base_seg: CubicSeg = ((106.0, s.stem_h * 0.52), (218.0, s.stem_h * 0.96), (372.0, 8.0), (492.0, s.stem_h * 0.68))
    base = modulated_stroke([base_seg], w_v=s.stem_v * 0.90, w_h=s.stem_h * 1.04, cap_start="round", cap_end="round")
    return union_all([spine, lobe, cross, base])


def _p_yen(s: StyleParams) -> pathops.Path:
    from .glyphs_upper import _cap_Y

    y = scale_about(_cap_Y(s), 0.96, FIG_HEIGHT / CAP_HEIGHT, CENTER_X, 0.0)
    b1 = hbar(134.0, 466.0, FIG_HEIGHT * 0.42, s.stem_h * 0.86)
    b2 = hbar(134.0, 466.0, FIG_HEIGHT * 0.25, s.stem_h * 0.86)
    return union_all([y, b1, b2])


def _p_euro(s: StyleParams) -> pathops.Path:
    from .glyphs_upper import _cap_C

    c = translate(scale_about(_cap_C(s), 0.94, FIG_HEIGHT / CAP_HEIGHT, CENTER_X, 0.0), 22.0, 0.0)
    b1 = hbar(76.0, 416.0, FIG_HEIGHT * 0.58, s.stem_h * 0.88)
    b2 = hbar(76.0, 396.0, FIG_HEIGHT * 0.41, s.stem_h * 0.88)
    return union_all([c, b1, b2])


def _p_currency(s: StyleParams) -> pathops.Path:
    cy = MATH_AXIS + 36.0
    ring = calligraphic_oval_ring(CENTER_X, cy, 128.0, 128.0, s.stem_h * 0.92, s.stem_h * 0.92, stress_deg=0.0)
    w = s.stem_h * 0.90
    spokes = [
        diagonal_bar_butt(CENTER_X - 184.0, cy - 184.0, CENTER_X - 82.0, cy - 82.0, w, round_caps=True),
        diagonal_bar_butt(CENTER_X + 82.0, cy + 82.0, CENTER_X + 184.0, cy + 184.0, w, round_caps=True),
        diagonal_bar_butt(CENTER_X - 184.0, cy + 184.0, CENTER_X - 82.0, cy + 82.0, w, round_caps=True),
        diagonal_bar_butt(CENTER_X + 82.0, cy - 82.0, CENTER_X + 184.0, cy - 184.0, w, round_caps=True),
    ]
    return union_all([ring, *spokes])


def _p_rupee(s: StyleParams) -> pathops.Path:
    from .glyphs_upper import _bowl_lobe_right

    F = FIG_HEIGHT
    sh = s.stem_h * 0.92
    t1 = rect(108.0, F - sh, 492.0, F)
    t2 = hbar(108.0, 492.0, F * 0.71, sh * 0.90)
    bowl = diff_path(
        _bowl_lobe_right(196.0, 434.0, F * 0.42, F, s.bowl_v * 0.92, sh, s.stress_deg),
        rect(0.0, 0.0, 210.0, F),
    )
    mid = rect(126.0, F * 0.42, 236.0, F * 0.42 + sh * 0.94)
    leg = diagonal_limb(206.0, F * 0.45, 462.0, 0.0, s.diag_thick * 0.94)
    return union_all([t1, t2, bowl, mid, leg])


def _p_ruble(s: StyleParams) -> pathops.Path:
    from .glyphs_upper import _cap_P

    p = scale_about(_cap_P(s), 0.96, FIG_HEIGHT / CAP_HEIGHT, CENTER_X, 0.0)
    bar = hbar(92.0, 408.0, FIG_HEIGHT * 0.27, s.stem_h * 0.90)
    return union_all([p, bar])


def _p_bitcoin(s: StyleParams) -> pathops.Path:
    from .glyphs_upper import _cap_B

    b = scale_about(_cap_B(s), 0.94, FIG_HEIGHT / CAP_HEIGHT, CENTER_X, 0.0)
    t1 = vstem(236.0, FIG_HEIGHT - 10.0, FIG_HEIGHT + 74.0, s.stem_h * 0.92)
    t2 = vstem(348.0, FIG_HEIGHT - 10.0, FIG_HEIGHT + 74.0, s.stem_h * 0.92)
    b1 = vstem(236.0, -74.0, 10.0, s.stem_h * 0.92)
    b2 = vstem(348.0, -74.0, 10.0, s.stem_h * 0.92)
    return union_all([b, t1, t2, b1, b2])


def _p_percent(s: StyleParams) -> pathops.Path:
    F = FIG_HEIGHT
    w_o = s.stem_v * 0.64
    h_o = s.stem_h * 0.78
    c1 = calligraphic_oval_ring(176.0, F - 144.0, 96.0, 138.0, w_o, h_o, stress_deg=s.stress_deg)
    c2 = calligraphic_oval_ring(424.0, 144.0, 96.0, 138.0, w_o, h_o, stress_deg=s.stress_deg)
    slash = diagonal_limb(458.0, F + 10.0, 142.0, -10.0, s.stem_h * 0.92)
    return union_all([c1, c2, slash])


def _p_perthousand(s: StyleParams) -> pathops.Path:
    F = FIG_HEIGHT
    w_o = s.stem_v * 0.56
    h_o = s.stem_h * 0.70
    c1 = calligraphic_oval_ring(154.0, F - 134.0, 80.0, 122.0, w_o, h_o, stress_deg=s.stress_deg)
    c2 = calligraphic_oval_ring(338.0, 126.0, 74.0, 114.0, w_o, h_o, stress_deg=s.stress_deg)
    c3 = calligraphic_oval_ring(492.0, 126.0, 74.0, 114.0, w_o, h_o, stress_deg=s.stress_deg)
    slash = diagonal_limb(426.0, F + 10.0, 116.0, -10.0, s.stem_h * 0.86)
    return union_all([c1, c2, c3, slash])


def _p_ampersand(s: StyleParams) -> pathops.Path:
    F = FIG_HEIGHT
    ov = s.overshoot
    top_c = F + ov - s.stem_h * 0.5
    bot_c = -ov + s.stem_h * 0.5
    segs: list[CubicSeg] = [
        # Sweeping editorial book ampersand: tail at bottom-right -> diagonal spine -> top loop -> lower belly -> cross arm
        ((514.0, 26.0), (434.0, 14.0), (356.0, 148.0), (206.0, F * 0.54)),
        ((206.0, F * 0.54), (154.0, F * 0.68), (156.0, F * 0.86), (222.0, top_c - 10.0)),
        ((222.0, top_c - 10.0), (264.0, top_c + 4.0), (356.0, top_c + 4.0), (396.0, F * 0.88)),
        ((396.0, F * 0.88), (424.0, F * 0.78), (396.0, F * 0.65), (264.0, F * 0.53)),
        ((264.0, F * 0.53), (134.0, F * 0.41), (92.0, F * 0.31), (92.0, F * 0.19)),
        ((92.0, F * 0.19), (92.0, 42.0), (164.0, bot_c), (262.0, bot_c)),
        ((262.0, bot_c), (364.0, bot_c), (442.0, 114.0), (476.0, F * 0.45)),
    ]
    body = modulated_stroke(segs, w_v=s.bowl_v * 0.86, w_h=s.stem_h * 0.88, stress_deg=s.stress_deg, cap_start="round")
    cross = cap_serif(468.0, F * 0.46, s.stem_h, s.serif_ext * 1.15, s.serif_ext * 0.72, s.serif_slab * 0.90, s.serif_bracket * 0.75)
    return union_all([body, cross])


def _p_at(s: StyleParams) -> pathops.Path:
    """Open, crisp @ sign tuned so inner `a` never merges with outer spiral on E-Ink."""
    cy = 278.0
    sw = s.stem_v * 0.74
    sh = s.stem_h * 0.78
    # Inner oval + right stem curving into outer spiral
    inner_a = calligraphic_oval_ring(286.0, cy, 98.0, 128.0, sw, sh, stress_deg=s.stress_deg)
    stem_and_spiral: list[CubicSeg] = [
        ((380.0, cy + 124.0), (380.0, cy - 36.0), (380.0, cy - 118.0), (434.0, cy - 118.0)),
        ((434.0, cy - 118.0), (496.0, cy - 118.0), (528.0, cy - 28.0), (528.0, cy + 42.0)),
        ((528.0, cy + 42.0), (528.0, cy + 226.0), (416.0, cy + 332.0), (288.0, cy + 332.0)),
        ((288.0, cy + 332.0), (140.0, cy + 332.0), (66.0, cy + 206.0), (66.0, cy)),
        ((66.0, cy), (66.0, cy - 210.0), (156.0, cy - 332.0), (308.0, cy - 332.0)),
        ((308.0, cy - 332.0), (376.0, cy - 332.0), (436.0, cy - 312.0), (476.0, cy - 278.0)),
    ]
    spiral = modulated_stroke(stem_and_spiral, w_v=sw, w_h=sh, stress_deg=s.stress_deg, cap_start="round", cap_end="round")
    return union_all([inner_a, spiral])


def _p_section(s: StyleParams) -> pathops.Path:
    from .glyphs_lower import _rom_s

    s1 = translate(scale_about(_rom_s(s), 0.78, 0.96, CENTER_X, 0.0), 0.0, 290.0)
    s2 = translate(scale_about(_rom_s(s), 0.78, 0.96, CENTER_X, 0.0), 0.0, -130.0)
    return union_all([s1, s2])


def _p_paragraph(s: StyleParams) -> pathops.Path:
    yt = PAREN_TOP - 16.0
    yb = -140.0
    sw = s.stem_v * 0.78
    s1 = vstem(326.0, yb, yt, sw)
    s2 = vstem(452.0, yb, yt, sw)
    top_bar = rect(220.0, yt - s.stem_h * 0.95, 514.0, yt)
    bowl = superellipse(236.0, yt - 190.0, 128.0, 190.0)
    bowl_left = diff_path(bowl, rect(326.0, yb, 600.0, yt + 20.0))
    return union_all([s1, s2, top_bar, bowl_left])


def _p_dagger(s: StyleParams) -> pathops.Path:
    yt = PAREN_TOP - 24.0
    yb = -110.0
    y_cross = yt - 208.0
    sw = s.stem_v * 0.86
    stem = polygon([(CENTER_X - sw * 0.52, yt), (CENTER_X + sw * 0.52, yt), (CENTER_X + sw * 0.24, yb), (CENTER_X - sw * 0.24, yb)])
    bar = hbar(144.0, 456.0, y_cross, s.stem_h * 0.96)
    lobe_t = book_dot(CENTER_X, yt - 20.0, sw * 0.66)
    lobe_l = book_dot(154.0, y_cross, s.stem_h * 0.64)
    lobe_r = book_dot(446.0, y_cross, s.stem_h * 0.64)
    return union_all([stem, bar, lobe_t, lobe_l, lobe_r])


def _p_daggerdbl(s: StyleParams) -> pathops.Path:
    yt = PAREN_TOP - 24.0
    yb = -120.0
    sw = s.stem_v * 0.86
    stem = vstem(CENTER_X, yb, yt, sw * 0.78)
    b1 = hbar(146.0, 454.0, yt - 186.0, s.stem_h * 0.92)
    b2 = hbar(146.0, 454.0, yb + 186.0, s.stem_h * 0.92)
    return union_all([stem, b1, b2])


def _p_degree(s: StyleParams) -> pathops.Path:
    return calligraphic_oval_ring(CENTER_X, CAP_HEIGHT - 122.0, 122.0, 126.0, s.stem_h * 0.88, s.stem_h * 0.84, stress_deg=0.0)


def _p_circled_letter(s: StyleParams, ch: str) -> pathops.Path:
    from .glyphs_upper import _cap_C, _cap_R

    cy = 356.0
    ring = calligraphic_oval_ring(CENTER_X, cy, 248.0, 252.0, s.stem_h * 0.82, s.stem_h * 0.80, stress_deg=0.0)
    base = _cap_C(s) if ch == "C" else _cap_R(s)
    inner = translate(scale_about(base, 0.44, 0.44, CENTER_X, CAP_HEIGHT * 0.5), 0.0, cy - CAP_HEIGHT * 0.5)
    return union_all([ring, inner])


def _p_trademark(s: StyleParams) -> pathops.Path:
    from .glyphs_upper import _cap_M, _cap_T

    t = translate(scale_about(_cap_T(s), 0.40, 0.42, CENTER_X, CAP_HEIGHT), -136.0, 30.0)
    m = translate(scale_about(_cap_M(s), 0.44, 0.42, CENTER_X, CAP_HEIGHT), 124.0, 30.0)
    return union_all([t, m])


def _p_ordinal(s: StyleParams, ch: str) -> pathops.Path:
    from .glyphs_lower import _rom_a, _rom_o

    base = _rom_a(s) if ch == "a" else _rom_o(s)
    mini = translate(scale_about(base, 0.56, 0.56, CENTER_X, X_HEIGHT), 0.0, CAP_HEIGHT - X_HEIGHT + 24.0)
    bar = hbar(176.0, 424.0, CAP_HEIGHT - 364.0, s.stem_h * 0.78)
    return union_all([mini, bar])


def _p_sup_digit(s: StyleParams, digit: int) -> pathops.Path:
    fn = {1: _num_1, 2: _num_2, 3: _num_3}[digit]
    return translate(scale_about(fn(s), 0.58, 0.56, CENTER_X, FIG_HEIGHT), 0.0, CAP_HEIGHT - FIG_HEIGHT + 56.0)


def _p_vulgar_frac(s: StyleParams, num: int, den: int) -> pathops.Path:
    fns = {1: _num_1, 2: _num_2, 3: _num_3, 4: _num_4}
    n_glyph = translate(scale_about(fns[num](s), 0.46, 0.46, CENTER_X, FIG_HEIGHT), -132.0, 38.0)
    d_glyph = translate(scale_about(fns[den](s), 0.46, 0.46, CENTER_X, 0.0), 134.0, -24.0)
    slash = diagonal_limb(486.0, FIG_HEIGHT + 24.0, 114.0, -24.0, s.stem_h * 0.84)
    return union_all([n_glyph, d_glyph, slash])
