"""Lowercase Latin letterforms: BOTH Roman book-serif AND true Cursive Italic (a-z + extended).

Roman (`is_italic=False`):
- Tall x-height (518 UPM) with generous open counters for 300 PPI E-Ink clarity.
- Humanist sloped wedge head-serifs with +7 UPM pen-entry crest.
- Double-story `a` with warm top beak, double-story editorial `g` (+ single-story `g.alt`),
  and tall `746 UPM` ascenders (`l` rises +54 UPM above `I` for instant code disambiguation).

Cursive Italic (`is_italic=True`):
- True humanist calligraphic italic, never a mechanically sheared oblique!
- Single-story cursive `a`, sweeping descender `f`, flowing pot-hook entry/exit serifs on
  `i, j, l, m, n, r, u, v, w, x, y`, and cursive looped `e` & `k`.
"""

from __future__ import annotations

import pathops

from .geometry import (
    CubicSeg,
    book_dot,
    calligraphic_oval_ring,
    cap_serif,
    cursive_entry_hook,
    cursive_exit_hook,
    diagonal_bar_butt,
    diagonal_limb,
    diff_path,
    foot_serif,
    hbar,
    humanist_exit_spur,
    humanist_head_serif,
    modulated_stroke,
    polygon,
    rect,
    slant_italic,
    terminal_beak,
    union_all,
    vertex_ink_trap,
    vstem,
)
from .params import ASCENDER, CENTER_X, DESCENDER, X_HEIGHT, StyleParams


def build_lowercase(s: StyleParams) -> dict[str, pathops.Path]:
    if s.is_italic:
        return _build_cursive_italic(s)
    return _build_roman_lower(s)


# ============================================================================
# ROMAN BOOK-SERIF LOWERCASE
# ============================================================================


def _build_roman_lower(s: StyleParams) -> dict[str, pathops.Path]:
    return {
        "a": _rom_a(s),
        "b": _rom_b(s),
        "c": _rom_c(s),
        "d": _rom_d(s),
        "e": _rom_e(s),
        "f": _rom_f(s),
        "g": _rom_g_double(s),
        "g.alt": _rom_g_single(s),
        "h": _rom_h(s),
        "i": _rom_i(s),
        "dotlessi": _rom_dotlessi(s),
        "j": _rom_j(s),
        "k": _rom_k(s),
        "l": _rom_l(s),
        "m": _rom_m(s),
        "n": _rom_n(s),
        "o": _rom_o(s),
        "p": _rom_p(s),
        "q": _rom_q(s),
        "r": _rom_r(s),
        "s": _rom_s(s),
        "t": _rom_t(s),
        "u": _rom_u(s),
        "v": _rom_v(s),
        "w": _rom_w(s),
        "x": _rom_x(s),
        "y": _rom_y(s),
        "z": _rom_z(s),
        "germandbls": _rom_germandbls(s),
        "ae": _rom_ae(s),
        "oe": _rom_oe(s),
        "oslash": _rom_oslash(s),
        "eth": _rom_eth(s),
        "thorn": _rom_thorn(s),
    }


def _shoulder_arch(x_left: float, x_right: float, y_join: float, y_top: float, y_turn: float, s: StyleParams) -> pathops.Path:
    """Humanist arch branching thinly out of left vertical stem at y_join up to y_top and down into x_right."""
    peak_x = x_left + 0.54 * (x_right - x_left)
    top_c = y_top - s.stem_h * 0.48
    segs: list[CubicSeg] = [
        ((x_left + 12.0, y_join), (x_left + 38.0, top_c - 6.0), (peak_x - 54.0, top_c), (peak_x, top_c)),
        ((peak_x, top_c), (x_right - 42.0, top_c), (x_right, y_top - 64.0), (x_right, y_turn)),
    ]
    return modulated_stroke(
        segs,
        w_v=s.stem_v,
        w_h=s.stem_h,
        stress_deg=s.stress_deg,
        # Subtle shoulder thinning near stem junction prevents E-Ink dark blotching!
        weight_fn=lambda t: 0.78 + 0.22 * min(1.0, t * 2.4),
    )


def _rom_a(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    ov = s.overshoot
    xR = 442.0
    y_arch_turn = 344.0
    stem = vstem(xR, 0.0, y_arch_turn + 10.0, s.stem_v)
    spur = humanist_exit_spur(xR, 0.0, s.stem_v, s.serif_ext * 1.02, s.serif_slab, s.serif_bracket)

    top_c = X + ov - s.stem_h * 0.5
    arch_segs: list[CubicSeg] = [
        ((152.0, X * 0.78), (182.0, top_c + 2.0), (242.0, top_c), (298.0, top_c)),
        ((298.0, top_c), (392.0, top_c), (xR, X - 46.0), (xR, y_arch_turn)),
    ]
    arch = modulated_stroke(arch_segs, w_v=s.stem_v, w_h=s.stem_h, stress_deg=s.stress_deg)
    beak = book_dot(160.0, X * 0.75, s.dot_radius * 0.84, s.dot_radius * 0.76)

    # Smoothly curved lower teardrop belly with generous open eye
    bot_c = -ov + s.stem_h * 0.48
    belly_segs: list[CubicSeg] = [
        ((xR - 12.0, 292.0), (308.0, 286.0), (122.0, 238.0), (122.0, 128.0)),
        ((122.0, 128.0), (122.0, 34.0), (184.0, bot_c), (262.0, bot_c)),
        ((262.0, bot_c), (334.0, bot_c), (394.0, 36.0), (xR - 12.0, 92.0)),
    ]
    belly = modulated_stroke(
        belly_segs,
        w_v=s.bowl_v * 0.92,
        w_h=s.stem_h * 0.90,
        stress_deg=s.stress_deg,
        weight_fn=lambda t: 0.84 + 0.14 * min(1.0, t * 3.0) if t < 0.72 else (0.98 - 0.30 * ((t - 0.72) / 0.28)),
    )
    return union_all([stem, spur, arch, beak, belly])


def _right_lower_bowl(xS: float, s: StyleParams, y_bot: float | None = None, y_top: float | None = None) -> pathops.Path:
    X = X_HEIGHT
    ov = s.overshoot
    yb = -ov if y_bot is None else y_bot
    yt = X + ov if y_top is None else y_top
    cy = 0.5 * (yb + yt)
    ry = 0.5 * (yt - yb)
    cx = 316.0
    rx = 186.0
    ring = calligraphic_oval_ring(cx, cy, rx, ry, s.bowl_v * 0.96, s.stem_h, stress_deg=s.stress_deg)
    return diff_path(ring, rect(-100.0, yb - 40.0, xS - 6.0, yt + 40.0))


def _left_lower_bowl(xS: float, s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    ov = s.overshoot
    yb, yt = -ov, X + ov
    cy = 0.5 * (yb + yt)
    ry = 0.5 * (yt - yb)
    cx = 284.0
    rx = 186.0
    ring = calligraphic_oval_ring(cx, cy, rx, ry, s.bowl_v * 0.96, s.stem_h, stress_deg=s.stress_deg)
    return diff_path(ring, rect(xS + 6.0, yb - 40.0, 700.0, yt + 40.0))


def _rom_b(s: StyleParams) -> pathops.Path:
    xS = 158.0
    stem = vstem(xS, 18.0, ASCENDER, s.stem_v)
    hs = humanist_head_serif(xS, ASCENDER, s.stem_v, s.head_ext, s.serif_slab, s.head_drop, s.serif_bracket)
    # Subtle editorial left spur at baseline
    spur = polygon([(xS - s.stem_v * 0.5, 92.0), (xS - s.stem_v * 0.5 - 12.0, -6.0), (xS + s.stem_v * 0.25, -6.0), (xS + s.stem_v * 0.45, 76.0)])
    bowl = _right_lower_bowl(xS, s)
    return union_all([stem, hs, spur, bowl])


def _rom_c(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    ov = s.overshoot
    cy = X * 0.5
    cx = 310.0
    rx, ry = 192.0, cy + ov
    ring = calligraphic_oval_ring(cx, cy, rx, ry, s.bowl_v, s.stem_h, stress_deg=s.stress_deg)
    cut = polygon([(cx + 12.0, cy), (650.0, X * 0.78), (650.0, X * 0.20)])
    arc = diff_path(ring, cut)
    lobe_top = book_dot(cx + rx - 38.0, X * 0.78, s.dot_radius * 0.88, s.dot_radius * 0.82)
    lobe_bot = terminal_beak(cx + rx - 28.0, X * 0.20, 38.0, s.stem_h * 0.58, s.stem_h * 0.46)
    return union_all([arc, lobe_top, lobe_bot])


def _rom_d(s: StyleParams) -> pathops.Path:
    xS = 442.0
    stem = vstem(xS, 0.0, ASCENDER, s.stem_v)
    hs = humanist_head_serif(xS, ASCENDER, s.stem_v, s.head_ext, s.serif_slab, s.head_drop, s.serif_bracket)
    spur = humanist_exit_spur(xS, 0.0, s.stem_v, s.serif_ext * 1.02, s.serif_slab, s.serif_bracket)
    bowl = _left_lower_bowl(xS, s)
    return union_all([stem, hs, spur, bowl])


def _rom_e(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    ov = s.overshoot
    cy = X * 0.5
    cx = 304.0
    rx, ry = 196.0, cy + ov
    ring = calligraphic_oval_ring(cx, cy, rx, ry, s.bowl_v, s.stem_h, stress_deg=s.stress_deg)
    y_bar = X * 0.535  # Slightly high crossbar keeps lower open aperture bright on E-Ink!
    cut = polygon([(cx + 18.0, y_bar - 8.0), (650.0, y_bar - 8.0), (650.0, X * 0.19), (cx + 18.0, X * 0.36)])
    arc = diff_path(ring, cut)
    bar = rect(cx - rx + s.bowl_v * 0.45, y_bar - s.stem_h * 0.88, cx + rx - 4.0, y_bar)
    # Trim bar precisely inside outer ring right boundary
    outer = calligraphic_oval_ring(cx, cy, rx, ry, rx + 10.0, ry + 10.0)
    bar_clipped = pathops.op(bar, outer, pathops.PathOp.INTERSECTION)
    lobe_bot = terminal_beak(cx + rx - 24.0, X * 0.18, 36.0, s.stem_h * 0.56, s.stem_h * 0.44)
    return union_all([arc, bar_clipped, lobe_bot])


def _rom_f(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    A = ASCENDER
    xS = 264.0
    y_turn = A - 135.0
    stem = vstem(xS, 0.0, y_turn + 12.0, s.stem_v)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext * 1.25, s.serif_ext * 1.55, s.serif_slab, s.serif_bracket)
    bar = hbar(146.0, 434.0, X - s.stem_h * 0.5, s.stem_h * 0.96)
    arch_seg: CubicSeg = (
        (xS, y_turn),
        (xS, A - 6.0),
        (342.0, A + 10.0),
        (456.0, A - 46.0),
    )
    arch = modulated_stroke([arch_seg], w_v=s.stem_v, w_h=s.stem_h, stress_deg=s.stress_deg)
    lobe = book_dot(450.0, A - 56.0, s.dot_radius * 0.92, s.dot_radius * 0.86)
    return union_all([stem, bs, bar, arch, lobe])


def _rom_g_double(s: StyleParams) -> pathops.Path:
    """Classic editorial two-story book `g` proportioned with open E-Ink counters even in Bold."""
    X = X_HEIGHT
    ov = s.overshoot
    D = DESCENDER - 14.0
    b_bot = X * 0.37
    b_top = X + ov
    b_cy = 0.5 * (b_bot + b_top)
    b_ry = 0.5 * (b_top - b_bot)
    bowl = calligraphic_oval_ring(286.0, b_cy, 164.0, b_ry, s.bowl_v * 0.85, s.stem_h * 0.88, stress_deg=s.stress_deg)
    ear_seg: CubicSeg = ((396.0, X - 40.0), (434.0, X + 14.0), (478.0, X + 18.0), (508.0, X + 2.0))
    ear = modulated_stroke([ear_seg], w_v=s.stem_h * 0.84, w_h=s.stem_h * 0.76, cap_end="lobe")

    # Neck + generous open lower loop so Bold never clogs at 10pt on E-Ink
    loop_w_v = s.bowl_v * (0.76 if s.is_bold else 0.82)
    loop_w_h = s.stem_h * (0.78 if s.is_bold else 0.84)
    link_segs: list[CubicSeg] = [
        ((204.0, b_bot + 24.0), (140.0, b_bot - 12.0), (136.0, 102.0), (222.0, 88.0)),
        ((222.0, 88.0), (362.0, 74.0), (490.0, 70.0), (490.0, -58.0)),
        ((490.0, -58.0), (490.0, D + 14.0), (396.0, D), (290.0, D)),
        ((290.0, D), (174.0, D), (108.0, D + 44.0), (108.0, -52.0)),
        ((108.0, -52.0), (108.0, 16.0), (154.0, 62.0), (218.0, 82.0)),
    ]
    loop = modulated_stroke(link_segs, w_v=loop_w_v, w_h=loop_w_h, stress_deg=s.stress_deg)
    return union_all([bowl, ear, loop])


def _rom_g_single(s: StyleParams) -> pathops.Path:
    """Stylistic alternate (`ss02`) open-tail single-story `g`."""
    D = DESCENDER
    xS = 440.0
    stem = vstem(xS, -42.0, X_HEIGHT, s.stem_v)
    spur = polygon([(xS - 10.0, X_HEIGHT), (xS + s.stem_v * 0.5 + 14.0, X_HEIGHT + 6.0), (xS + s.stem_v * 0.5, X_HEIGHT - 64.0)])
    bowl = _left_lower_bowl(xS, s)
    tail_seg: CubicSeg = ((xS, -30.0), (xS, D + 6.0), (336.0, D - 6.0), (162.0, D + 46.0))
    tail = modulated_stroke([tail_seg], w_v=s.stem_v, w_h=s.stem_h, stress_deg=s.stress_deg)
    lobe = book_dot(164.0, D + 58.0, s.dot_radius * 0.88, s.dot_radius * 0.82)
    return union_all([stem, spur, bowl, tail, lobe])


def _rom_h(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    xL, xR = 152.0, 448.0
    y_turn = X - 168.0
    sL = vstem(xL, 0.0, ASCENDER, s.stem_v)
    sR = vstem(xR, 0.0, y_turn + 12.0, s.stem_v)
    arch = _shoulder_arch(xL, xR, X - 122.0, X + s.overshoot, y_turn, s)
    hs = humanist_head_serif(xL, ASCENDER, s.stem_v, s.head_ext, s.serif_slab, s.head_drop, s.serif_bracket)
    fL = foot_serif(xL, 0.0, s.stem_v, s.serif_ext * 0.96, s.serif_ext * 0.76, s.serif_slab, s.serif_bracket)
    fR = foot_serif(xR, 0.0, s.stem_v, s.serif_ext * 0.76, s.serif_ext * 0.96, s.serif_slab, s.serif_bracket)
    return union_all([sL, sR, arch, hs, fL, fR])


def _rom_dotlessi(s: StyleParams) -> pathops.Path:
    xS = 312.0
    stem = vstem(xS, 0.0, X_HEIGHT, s.stem_v)
    hs = humanist_head_serif(xS, X_HEIGHT, s.stem_v, s.head_ext * 1.48, s.serif_slab, s.head_drop, s.serif_bracket)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext * 1.50, s.serif_ext * 1.42, s.serif_slab, s.serif_bracket)
    return union_all([stem, hs, bs])


def _rom_i(s: StyleParams) -> pathops.Path:
    base = _rom_dotlessi(s)
    dot = book_dot(308.0, X_HEIGHT + 150.0, s.dot_radius, s.dot_radius * 1.03)
    return union_all([base, dot])


def _rom_j(s: StyleParams) -> pathops.Path:
    D = DESCENDER
    xS = 352.0
    stem = vstem(xS, -34.0, X_HEIGHT, s.stem_v)
    hs = humanist_head_serif(xS, X_HEIGHT, s.stem_v, s.head_ext * 1.60, s.serif_slab, s.head_drop, s.serif_bracket)
    hook_seg: CubicSeg = ((xS, -22.0), (xS, D + 8.0), (266.0, D - 6.0), (154.0, D + 48.0))
    hook = modulated_stroke([hook_seg], w_v=s.stem_v, w_h=s.stem_h, stress_deg=s.stress_deg)
    lobe = book_dot(154.0, D + 58.0, s.dot_radius * 0.90, s.dot_radius * 0.84)
    dot = book_dot(xS - 4.0, X_HEIGHT + 150.0, s.dot_radius, s.dot_radius * 1.03)
    return union_all([stem, hs, hook, lobe, dot])


def _rom_k(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    xS = 156.0
    xArm = 456.0
    xLeg = 478.0
    stem = vstem(xS, 0.0, ASCENDER, s.stem_v)
    hs = humanist_head_serif(xS, ASCENDER, s.stem_v, s.head_ext, s.serif_slab, s.head_drop, s.serif_bracket)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext * 0.95, s.serif_ext * 0.80, s.serif_slab, s.serif_bracket)

    arm = diagonal_limb(xArm, X, xS + s.stem_v * 0.35, X * 0.42, s.diag_thin * 0.96)
    arm_ts = cap_serif(xArm, X, s.diag_thin * 0.96, s.serif_ext * 0.80, s.serif_ext * 0.80, s.serif_slab, s.serif_bracket * 0.9)
    # Matching Bookerly's clean lower leg rule: outward foot anchor without inner serif clutter
    leg = diagonal_limb(xS + 94.0, X * 0.56, xLeg, 0.0, s.diag_thick * 0.96)
    leg_foot = foot_serif(xLeg, 0.0, s.diag_thick * 0.96, 0.0, s.serif_ext * 0.82, s.serif_slab, s.serif_bracket)
    return union_all([stem, hs, bs, arm, arm_ts, leg, leg_foot])


def _rom_l(s: StyleParams) -> pathops.Path:
    """Tall ascender (746 UPM) + sloped top-left wedge serif + wide baseline anchor."""
    xS = 310.0
    stem = vstem(xS, 0.0, ASCENDER, s.stem_v)
    hs = humanist_head_serif(xS, ASCENDER, s.stem_v, s.head_ext * 1.65, s.serif_slab, s.head_drop, s.serif_bracket)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext * 1.52, s.serif_ext * 1.52, s.serif_slab, s.serif_bracket)
    return union_all([stem, hs, bs])


def _rom_m(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    sv = s.stem_v * 0.85  # Optically balanced 3-stem stroke weight for bright 600 UPM counters
    sh = s.stem_h * 0.92
    x0, x1, x2 = 108.0, 300.0, 492.0
    y_turn = X - 156.0
    s0 = vstem(x0, 0.0, X, sv)
    s1 = vstem(x1, 0.0, y_turn + 12.0, sv)
    s2 = vstem(x2, 0.0, y_turn + 12.0, sv)

    def mini_arch(xa: float, xb: float) -> pathops.Path:
        pk = xa + 0.54 * (xb - xa)
        tc = X + s.overshoot - sh * 0.48
        segs: list[CubicSeg] = [
            ((xa + 8.0, X - 118.0), (xa + 24.0, tc - 4.0), (pk - 34.0, tc), (pk, tc)),
            ((pk, tc), (xb - 28.0, tc), (xb, X - 56.0), (xb, y_turn)),
        ]
        return modulated_stroke(segs, w_v=sv, w_h=sh, stress_deg=s.stress_deg, weight_fn=lambda t: 0.78 + 0.22 * min(1.0, t * 2.4))

    hs = humanist_head_serif(x0, X, sv, s.head_ext * 0.78, s.serif_slab * 0.94, s.head_drop, s.serif_bracket * 0.9)
    ext_out = s.serif_ext * 0.74
    ext_in = s.serif_ext * 0.50
    f0 = foot_serif(x0, 0.0, sv, ext_out, ext_in, s.serif_slab, s.serif_bracket * 0.85)
    f1 = foot_serif(x1, 0.0, sv, ext_in, ext_in, s.serif_slab, s.serif_bracket * 0.85)
    f2 = foot_serif(x2, 0.0, sv, ext_in, ext_out, s.serif_slab, s.serif_bracket * 0.85)
    return union_all([s0, s1, s2, mini_arch(x0, x1), mini_arch(x1, x2), hs, f0, f1, f2])


def _rom_n(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    xL, xR = 152.0, 448.0
    y_turn = X - 168.0
    sL = vstem(xL, 0.0, X, s.stem_v)
    sR = vstem(xR, 0.0, y_turn + 12.0, s.stem_v)
    arch = _shoulder_arch(xL, xR, X - 122.0, X + s.overshoot, y_turn, s)
    hs = humanist_head_serif(xL, X, s.stem_v, s.head_ext, s.serif_slab, s.head_drop, s.serif_bracket)
    fL = foot_serif(xL, 0.0, s.stem_v, s.serif_ext * 0.96, s.serif_ext * 0.76, s.serif_slab, s.serif_bracket)
    fR = foot_serif(xR, 0.0, s.stem_v, s.serif_ext * 0.76, s.serif_ext * 0.96, s.serif_slab, s.serif_bracket)
    return union_all([sL, sR, arch, hs, fL, fR])


def _rom_o(s: StyleParams) -> pathops.Path:
    cy = X_HEIGHT * 0.5
    return calligraphic_oval_ring(CENTER_X, cy, 202.0, cy + s.overshoot, s.bowl_v, s.stem_h, stress_deg=s.stress_deg)


def _rom_p(s: StyleParams) -> pathops.Path:
    xS = 158.0
    stem = vstem(xS, DESCENDER, X_HEIGHT, s.stem_v)
    hs = humanist_head_serif(xS, X_HEIGHT, s.stem_v, s.head_ext, s.serif_slab, s.head_drop, s.serif_bracket)
    bs = foot_serif(xS, DESCENDER, s.stem_v, s.serif_ext, s.serif_ext * 1.15, s.serif_slab, s.serif_bracket)
    bowl = _right_lower_bowl(xS, s)
    return union_all([stem, hs, bs, bowl])


def _rom_q(s: StyleParams) -> pathops.Path:
    xS = 442.0
    stem = vstem(xS, DESCENDER, X_HEIGHT - 16.0, s.stem_v)
    # Classic top-right editorial spur on q
    spur = polygon([(xS - s.stem_v * 0.35, X_HEIGHT - 78.0), (xS - s.stem_v * 0.15, X_HEIGHT + 6.0), (xS + s.stem_v * 0.5 + 10.0, X_HEIGHT + 6.0), (xS + s.stem_v * 0.5, X_HEIGHT - 86.0)])
    bs = foot_serif(xS, DESCENDER, s.stem_v, s.serif_ext * 1.15, s.serif_ext, s.serif_slab, s.serif_bracket)
    bowl = _left_lower_bowl(xS, s)
    return union_all([stem, spur, bs, bowl])


def _rom_r(s: StyleParams) -> pathops.Path:
    """Optically centered monospace book `r` (+16 UPM right stem + extended anchor foot)."""
    X = X_HEIGHT
    xS = 224.0
    stem = vstem(xS, 0.0, X, s.stem_v)
    hs = humanist_head_serif(xS, X, s.stem_v, s.head_ext * 1.18, s.serif_slab, s.head_drop, s.serif_bracket)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext * 1.15, s.serif_ext * 1.70, s.serif_slab, s.serif_bracket)
    arch_seg: CubicSeg = (
        (xS + 10.0, X - 132.0),
        (xS + 44.0, X + 6.0),
        (368.0, X + 14.0),
        (468.0, X - 42.0),
    )
    arch = modulated_stroke(
        [arch_seg],
        w_v=s.stem_v * 0.94,
        w_h=s.stem_h,
        stress_deg=s.stress_deg,
        weight_fn=lambda t: 0.76 + 0.24 * min(1.0, t * 2.2),
    )
    lobe = book_dot(462.0, X - 54.0, s.dot_radius * 0.94, s.dot_radius * 0.90)
    return union_all([stem, hs, bs, arch, lobe])


def _rom_s(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    ov = s.overshoot
    top_y = X + ov - s.stem_h * 0.48
    bot_y = -ov + s.stem_h * 0.48
    mid_y = X * 0.515
    segs: list[CubicSeg] = [
        ((438.0, X * 0.78), (414.0, top_y + 4.0), (344.0, top_y), (296.0, top_y)),
        ((296.0, top_y), (192.0, top_y), (140.0, X * 0.83), (140.0, X * 0.725)),
        ((140.0, X * 0.725), (140.0, X * 0.59), (226.0, mid_y + 22.0), (304.0, mid_y)),
        ((304.0, mid_y), (392.0, mid_y - 24.0), (464.0, X * 0.40), (464.0, X * 0.255)),
        ((464.0, X * 0.255), (464.0, X * 0.08), (396.0, bot_y), (296.0, bot_y)),
        ((296.0, bot_y), (222.0, bot_y), (162.0, bot_y + 18.0), (134.0, X * 0.22)),
    ]
    spine = modulated_stroke(segs, w_v=s.bowl_v * 0.92, w_h=s.stem_h * 0.95, stress_deg=s.stress_deg + 10.0)
    top_beak = polygon([(412.0, X * 0.74), (458.0, X * 0.73), (458.0, X - 2.0), (424.0, X - 2.0)])
    bot_beak = polygon([(128.0, 4.0), (162.0, 4.0), (176.0, X * 0.24), (128.0, X * 0.23)])
    return union_all([spine, top_beak, bot_beak])


def _rom_t(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    ov = s.overshoot
    xS = 266.0
    y_top = min(ASCENDER - 62.0, X + 158.0)
    y_turn = 148.0
    # Humanist tapered asymmetric peak above crossbar
    stem = vstem(xS, y_turn, y_top - 48.0, s.stem_v)
    peak = polygon([
        (xS - s.stem_v * 0.5, X - s.stem_h),
        (xS + s.stem_v * 0.5, X - s.stem_h),
        (xS + s.stem_v * 0.5, y_top),
        (xS - s.stem_v * 0.5, y_top - 52.0),
    ])
    bar = rect(148.0, X - s.stem_h, 434.0, X)
    bot_y = -ov + s.stem_h * 0.5
    hook_seg: CubicSeg = (
        (xS, y_turn + 12.0),
        (xS, 38.0),
        (316.0, bot_y),
        (446.0, 56.0),
    )
    hook = modulated_stroke([hook_seg], w_v=s.stem_v, w_h=s.stem_h, stress_deg=s.stress_deg, cap_end="round")
    return union_all([stem, peak, bar, hook])


def _rom_u(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    ov = s.overshoot
    xL, xR = 154.0, 446.0
    y_turn = 172.0
    sL = vstem(xL, y_turn - 10.0, X, s.stem_v)
    sR = vstem(xR, 0.0, X, s.stem_v)
    bot_c = -ov + s.stem_h * 0.48
    pk = xR - 0.54 * (xR - xL)
    arch_segs: list[CubicSeg] = [
        ((xL, y_turn), (xL, 58.0), (pk - 46.0, bot_c), (pk, bot_c)),
        ((pk, bot_c), (pk + 56.0, bot_c), (xR - 36.0, bot_c + 8.0), (xR - 12.0, 118.0)),
    ]
    arch = modulated_stroke(
        arch_segs,
        w_v=s.stem_v,
        w_h=s.stem_h,
        stress_deg=s.stress_deg,
        weight_fn=lambda t: 1.0 if t < 0.55 else (1.0 - 0.22 * ((t - 0.55) / 0.45)),
    )
    hsL = humanist_head_serif(xL, X, s.stem_v, s.head_ext, s.serif_slab, s.head_drop, s.serif_bracket)
    hsR = humanist_head_serif(xR, X, s.stem_v, s.head_ext * 0.88, s.serif_slab, s.head_drop, s.serif_bracket)
    spur = humanist_exit_spur(xR, 0.0, s.stem_v, s.serif_ext * 1.02, s.serif_slab, s.serif_bracket)
    return union_all([sL, sR, arch, hsL, hsR, spur])


def _rom_v(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    xL, xR = 126.0, 474.0
    dL = diagonal_limb(xL, X, CENTER_X - 5.0, -8.0, s.diag_thick * 0.94)
    dR = diagonal_limb(xR, X, CENTER_X + 5.0, -8.0, s.diag_thin * 0.94)
    tsL = cap_serif(xL, X, s.diag_thick * 0.94, s.serif_ext * 0.78, s.serif_ext * 0.66, s.serif_slab, s.serif_bracket * 0.88)
    tsR = cap_serif(xR, X, s.diag_thin * 0.94, s.serif_ext * 0.66, s.serif_ext * 0.78, s.serif_slab, s.serif_bracket * 0.88)
    body = union_all([dL, dR, tsL, tsR])
    body = diff_path(body, rect(-50.0, -120.0, 650.0, -4.0))
    trap = vertex_ink_trap(CENTER_X + 2.0, 28.0, 185.0, tip_hw=3.5, mouth_hw=18.0)
    return diff_path(body, trap)


def _rom_w(s: StyleParams) -> pathops.Path:
    """E-Ink density-equalized `w` with wider outer span, 72% center peak, and 3 vertex ink-traps."""
    X = X_HEIGHT
    outer_scale = 0.73 if s.us_weight_class >= 700 else (0.76 if s.us_weight_class >= 500 else 0.78)
    inner_scale = 0.65 if s.us_weight_class >= 700 else (0.69 if s.us_weight_class >= 500 else 0.72)
    tk_out = s.diag_thick * outer_scale
    tn_out = s.diag_thin * outer_scale
    tk_in = s.diag_thick * inner_scale
    tn_in = s.diag_thin * inner_scale

    x1, x2, x3, x4, x5 = 90.0, 195.0, 300.0, 405.0, 510.0
    y_mid = X * 0.72
    d1 = diagonal_limb(x1, X, x2, -6.0, tk_out)
    d2 = diagonal_limb(x2 + 4.0, -6.0, x3, y_mid, tn_in)
    d3 = diagonal_limb(x3, y_mid, x4 - 4.0, -6.0, tk_in)
    d4 = diagonal_limb(x4, -6.0, x5, X, tn_out)
    tsL = cap_serif(x1, X, tk_out, s.serif_ext * 0.64, s.serif_ext * 0.48, s.serif_slab, s.serif_bracket * 0.85)
    tsR = cap_serif(x5, X, tn_out, s.serif_ext * 0.48, s.serif_ext * 0.64, s.serif_slab, s.serif_bracket * 0.85)
    body = union_all([d1, d2, d3, d4, tsL, tsR])
    body = diff_path(body, rect(-50.0, -120.0, 650.0, -3.0))
    body = diff_path(body, rect(x3 - 60.0, y_mid - 2.0, x3 + 60.0, X + 50.0))

    trap_mouth = 21.0 if s.us_weight_class >= 700 else 17.5
    traps = union_all([
        vertex_ink_trap(x2 + 3.0, 26.0, 195.0, tip_hw=3.5, mouth_hw=trap_mouth),
        vertex_ink_trap(x4 + 1.0, 26.0, 195.0, tip_hw=3.5, mouth_hw=trap_mouth),
        vertex_ink_trap(x3 - 2.0, y_mid - 26.0, y_mid - 175.0, tip_hw=3.5, mouth_hw=trap_mouth * 0.92),
    ])
    return diff_path(body, traps)


def _rom_x(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    xL, xR = 142.0, 458.0
    d1 = diagonal_limb(xL, X, xR, 0.0, s.diag_thick * 0.95)
    d2 = diagonal_limb(xR - 4.0, X, xL + 4.0, 0.0, s.diag_thin * 0.95)
    parts = [
        d1,
        d2,
        cap_serif(xL, X, s.diag_thick * 0.95, s.serif_ext * 0.78, s.serif_ext * 0.64, s.serif_slab, s.serif_bracket * 0.85),
        cap_serif(xR - 4.0, X, s.diag_thin * 0.95, s.serif_ext * 0.64, s.serif_ext * 0.78, s.serif_slab, s.serif_bracket * 0.85),
        foot_serif(xL + 4.0, 0.0, s.diag_thin * 0.95, s.serif_ext * 0.78, s.serif_ext * 0.64, s.serif_slab, s.serif_bracket * 0.85),
        foot_serif(xR, 0.0, s.diag_thick * 0.95, s.serif_ext * 0.64, s.serif_ext * 0.78, s.serif_slab, s.serif_bracket * 0.85),
    ]
    return union_all(parts)


def _rom_y(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    D = DESCENDER
    xL, xR = 132.0, 470.0
    dL = diagonal_limb(xL, X, 304.0, -6.0, s.diag_thick * 0.95)
    dR = diagonal_limb(xR, X, 308.0, -6.0, s.diag_thin * 0.95)
    tsL = cap_serif(xL, X, s.diag_thick * 0.95, s.serif_ext * 0.78, s.serif_ext * 0.64, s.serif_slab, s.serif_bracket * 0.85)
    tsR = cap_serif(xR, X, s.diag_thin * 0.95, s.serif_ext * 0.64, s.serif_ext * 0.78, s.serif_slab, s.serif_bracket * 0.85)
    tail_seg: CubicSeg = ((306.0, 12.0), (262.0, -104.0), (218.0, D - 4.0), (144.0, D + 26.0))
    tail = modulated_stroke([tail_seg], w_v=s.diag_thin * 0.96, w_h=s.stem_h, stress_deg=s.stress_deg)
    lobe = book_dot(148.0, D + 42.0, s.dot_radius * 0.90, s.dot_radius * 0.84)
    return union_all([dL, dR, tsL, tsR, tail, lobe])


def _rom_z(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    xL, xR = 134.0, 468.0
    sh = s.stem_h * 0.96
    top_bar = rect(xL + 6.0, X - sh, xR, X)
    bot_bar = rect(xL, 0.0, xR + 6.0, sh)
    diag = diagonal_limb(xR - s.diag_thick * 0.36, X - sh * 0.3, xL + s.diag_thick * 0.36, sh * 0.3, s.diag_thick * 0.95)
    from .geometry import arm_serif_v

    s_top = arm_serif_v(xL + 6.0, X - sh, -sh, 50.0, s.serif_slab * 0.90, s.serif_bracket * 0.75, point_up=False, point_left=True)
    s_bot = arm_serif_v(xR + 6.0, sh, sh, 54.0, s.serif_slab * 0.90, s.serif_bracket * 0.75, point_up=True, point_left=False)
    body = union_all([top_bar, bot_bar, diag, s_top, s_bot])
    body = diff_path(body, rect(-50.0, X, 650.0, X + 120.0))
    return diff_path(body, rect(-50.0, -120.0, 650.0, 0.0))


def _rom_germandbls(s: StyleParams) -> pathops.Path:
    A = ASCENDER
    X = X_HEIGHT
    xS = 160.0
    stem = vstem(xS, 0.0, A - 140.0, s.stem_v)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext, s.serif_ext * 0.90, s.serif_slab, s.serif_bracket)
    segs: list[CubicSeg] = [
        ((xS, A - 150.0), (xS, A - 10.0), (242.0, A + 8.0), (324.0, A + 8.0)),
        ((324.0, A + 8.0), (424.0, A + 8.0), (470.0, A - 64.0), (470.0, A - 144.0)),
        ((470.0, A - 144.0), (470.0, X - 40.0), (384.0, X - 100.0), (316.0, X - 116.0)),
        ((316.0, X - 116.0), (434.0, X - 134.0), (492.0, 250.0), (492.0, 146.0)),
        ((492.0, 146.0), (492.0, 34.0), (414.0, -10.0), (314.0, -10.0)),
        ((314.0, -10.0), (274.0, -10.0), (244.0, 6.0), (232.0, 30.0)),
    ]
    curve = modulated_stroke(segs, w_v=s.bowl_v * 0.92, w_h=s.stem_h * 0.94, stress_deg=s.stress_deg, cap_end="lobe")
    return union_all([stem, bs, curve])


def _rom_ae(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    ov = s.overshoot
    sv = s.stem_v * 0.86
    sh = s.stem_h * 0.90
    xMid = 306.0
    # Compact left `a` + right `e` sharing central spine
    stem = vstem(xMid, 16.0, X - 26.0, sv)
    top_c = X + ov - sh * 0.5
    bot_c = -ov + sh * 0.5
    a_arch: list[CubicSeg] = [
        ((108.0, X * 0.78), (138.0, top_c), (192.0, top_c), (228.0, top_c)),
        ((228.0, top_c), (282.0, top_c), (xMid, X - 38.0), (xMid, 330.0)),
    ]
    a_belly: list[CubicSeg] = [
        ((xMid - 8.0, 282.0), (196.0, 282.0), (84.0, 240.0), (84.0, 132.0)),
        ((84.0, 132.0), (84.0, 36.0), (134.0, bot_c), (198.0, bot_c)),
        ((198.0, bot_c), (250.0, bot_c), (284.0, 34.0), (xMid, 82.0)),
    ]
    e_ring = calligraphic_oval_ring(398.0, X * 0.5, 132.0, X * 0.5 + ov, sv, sh, stress_deg=s.stress_deg)
    y_bar = X * 0.535
    cut = polygon([(398.0, y_bar - 8.0), (650.0, y_bar - 8.0), (650.0, X * 0.20), (398.0, X * 0.36)])
    e_arc = diff_path(e_ring, cut)
    bar = rect(xMid, y_bar - sh * 0.88, 526.0, y_bar)
    outer = calligraphic_oval_ring(398.0, X * 0.5, 132.0, X * 0.5 + ov, 140.0, X)
    bar_c = pathops.op(bar, outer, pathops.PathOp.INTERSECTION)
    beak = book_dot(116.0, X * 0.74, s.dot_radius * 0.76, s.dot_radius * 0.70)
    return union_all([
        stem,
        modulated_stroke(a_arch, w_v=sv, w_h=sh, stress_deg=s.stress_deg),
        modulated_stroke(a_belly, w_v=sv, w_h=sh, stress_deg=s.stress_deg),
        e_arc,
        bar_c,
        beak,
    ])


def _rom_oe(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    ov = s.overshoot
    sv = s.stem_v * 0.86
    sh = s.stem_h * 0.90
    o_ring = calligraphic_oval_ring(208.0, X * 0.5, 130.0, X * 0.5 + ov, sv, sh, stress_deg=s.stress_deg)
    e_ring = calligraphic_oval_ring(396.0, X * 0.5, 130.0, X * 0.5 + ov, sv, sh, stress_deg=s.stress_deg)
    y_bar = X * 0.535
    cut = polygon([(396.0, y_bar - 8.0), (650.0, y_bar - 8.0), (650.0, X * 0.20), (396.0, X * 0.36)])
    e_arc = diff_path(e_ring, cut)
    bar = rect(296.0, y_bar - sh * 0.88, 524.0, y_bar)
    outer = calligraphic_oval_ring(396.0, X * 0.5, 130.0, X * 0.5 + ov, 140.0, X)
    bar_c = pathops.op(bar, outer, pathops.PathOp.INTERSECTION)
    return union_all([o_ring, e_arc, bar_c])


def _rom_oslash(s: StyleParams) -> pathops.Path:
    o = _rom_o(s)
    slash = diagonal_bar_butt(118.0, -32.0, 482.0, X_HEIGHT + 32.0, s.stem_h * 0.95, round_caps=True)
    return union_all([o, slash])


def _rom_eth(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    o = _rom_o(s)
    asc_seg: CubicSeg = ((434.0, X * 0.62), (446.0, X + 52.0), (344.0, ASCENDER - 24.0), (212.0, ASCENDER - 8.0))
    asc = modulated_stroke([asc_seg], w_v=s.stem_v * 0.92, w_h=s.stem_h, stress_deg=s.stress_deg, cap_end="round")
    cross = diagonal_bar_butt(228.0, ASCENDER - 122.0, 456.0, ASCENDER - 18.0, s.stem_h * 0.88, round_caps=True)
    return union_all([o, asc, cross])


def _rom_thorn(s: StyleParams) -> pathops.Path:
    xS = 158.0
    stem = vstem(xS, DESCENDER, ASCENDER, s.stem_v)
    hs = humanist_head_serif(xS, ASCENDER, s.stem_v, s.head_ext, s.serif_slab, s.head_drop, s.serif_bracket)
    bs = foot_serif(xS, DESCENDER, s.stem_v, s.serif_ext, s.serif_ext * 1.15, s.serif_slab, s.serif_bracket)
    bowl = _right_lower_bowl(xS, s)
    return union_all([stem, hs, bs, bowl])


# ============================================================================
# TRUE CURSIVE ITALIC LOWERCASE
# ============================================================================


def _build_cursive_italic(s: StyleParams) -> dict[str, pathops.Path]:
    """Synthesize upright cursive anatomy first, then apply harmonious calligraphic slant."""
    raw: dict[str, pathops.Path] = {
        "a": _ital_a(s),
        "b": _ital_b(s),
        "c": _rom_c(s),
        "d": _ital_d(s),
        "e": _ital_e(s),
        "f": _ital_f(s),
        "g": _rom_g_single(s),
        "g.alt": _rom_g_double(s),
        "h": _ital_h(s),
        "i": _ital_i(s),
        "dotlessi": _ital_dotlessi(s),
        "j": _ital_j(s),
        "k": _ital_k(s),
        "l": _ital_l(s),
        "m": _ital_m(s),
        "n": _ital_n(s),
        "o": _rom_o(s),
        "p": _ital_p(s),
        "q": _rom_q(s),
        "r": _ital_r(s),
        "s": _rom_s(s),
        "t": _rom_t(s),
        "u": _ital_u(s),
        "v": _ital_v(s),
        "w": _ital_w(s),
        "x": _ital_x(s),
        "y": _ital_y(s),
        "z": _rom_z(s),
        "germandbls": _rom_germandbls(s),
        "ae": _rom_ae(s),
        "oe": _rom_oe(s),
        "oslash": _rom_oslash(s),
        "eth": _rom_eth(s),
        "thorn": _rom_thorn(s),
    }
    return {k: slant_italic(v, s.slope_deg, pivot_y=X_HEIGHT * 0.50) for k, v in raw.items()}


def _ital_a(s: StyleParams) -> pathops.Path:
    """True single-story cursive `a` with oval bowl and curved exit pot-hook."""
    xS = 426.0
    stem = vstem(xS, 76.0, X_HEIGHT + 4.0, s.stem_v)
    bowl = _left_lower_bowl(xS, s)
    exit_h = cursive_exit_hook(xS, 0.0, s.stem_v, s.stem_h, ext=80.0)
    return union_all([stem, bowl, exit_h])


def _ital_b(s: StyleParams) -> pathops.Path:
    xS = 162.0
    stem = vstem(xS, 24.0, ASCENDER, s.stem_v)
    hs = humanist_head_serif(xS, ASCENDER, s.stem_v, s.head_ext, s.serif_slab, s.head_drop, s.serif_bracket)
    bowl = _right_lower_bowl(xS, s)
    return union_all([stem, hs, bowl])


def _ital_d(s: StyleParams) -> pathops.Path:
    xS = 432.0
    stem = vstem(xS, 76.0, ASCENDER, s.stem_v)
    hs = humanist_head_serif(xS, ASCENDER, s.stem_v, s.head_ext, s.serif_slab, s.head_drop, s.serif_bracket)
    bowl = _left_lower_bowl(xS, s)
    exit_h = cursive_exit_hook(xS, 0.0, s.stem_v, s.stem_h, ext=78.0)
    return union_all([stem, hs, bowl, exit_h])


def _ital_e(s: StyleParams) -> pathops.Path:
    """Flowing single-stroke cursive `e` with bright, open almond eye loop."""
    X = X_HEIGHT
    ov = s.overshoot
    top_c = X + ov - s.stem_h * 0.46
    bot_c = -ov + s.stem_h * 0.46
    segs: list[CubicSeg] = [
        ((140.0, X * 0.45), (308.0, X * 0.45), (464.0, X * 0.54), (464.0, X * 0.76)),
        ((464.0, X * 0.76), (464.0, X * 0.93), (394.0, top_c), (314.0, top_c)),
        ((314.0, top_c), (192.0, top_c), (122.0, X * 0.76), (122.0, X * 0.45)),
        ((122.0, X * 0.45), (122.0, X * 0.14), (198.0, bot_c), (308.0, bot_c)),
        ((308.0, bot_c), (386.0, bot_c), (442.0, 26.0), (478.0, X * 0.22)),
    ]
    return modulated_stroke(
        segs,
        w_v=s.bowl_v * 0.94,
        w_h=s.stem_h * 0.88,
        stress_deg=s.stress_deg + 4.0,
        weight_fn=lambda t: 0.86 if t < 0.22 else 1.0,
        cap_end="round",
    )


def _ital_f(s: StyleParams) -> pathops.Path:
    """Signature Bookerly-style sweeping descender cursive `f`."""
    A = ASCENDER
    D = DESCENDER
    X = X_HEIGHT
    xS = 300.0
    stem = vstem(xS, -42.0, A - 126.0, s.stem_v)
    top_seg: CubicSeg = ((xS, A - 134.0), (xS, A - 6.0), (374.0, A + 10.0), (478.0, A - 42.0))
    bot_seg: CubicSeg = ((xS, -30.0), (xS, D + 8.0), (222.0, D - 6.0), (118.0, D + 42.0))
    top_hook = modulated_stroke([top_seg], w_v=s.stem_v, w_h=s.stem_h, stress_deg=s.stress_deg)
    bot_hook = modulated_stroke([bot_seg], w_v=s.stem_v, w_h=s.stem_h, stress_deg=s.stress_deg)
    top_lobe = book_dot(472.0, A - 54.0, s.dot_radius * 0.90, s.dot_radius * 0.84)
    bot_lobe = book_dot(124.0, D + 54.0, s.dot_radius * 0.90, s.dot_radius * 0.84)
    bar = hbar(170.0, 444.0, X - s.stem_h * 0.5, s.stem_h * 0.92)
    return union_all([stem, top_hook, bot_hook, top_lobe, bot_lobe, bar])


def _ital_h(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    xL, xR = 158.0, 434.0
    y_turn = X - 164.0
    sL = vstem(xL, 0.0, ASCENDER, s.stem_v)
    sR = vstem(xR, 76.0, y_turn + 12.0, s.stem_v)
    arch = _shoulder_arch(xL, xR, X - 136.0, X + s.overshoot, y_turn, s)
    hs = humanist_head_serif(xL, ASCENDER, s.stem_v, s.head_ext, s.serif_slab, s.head_drop, s.serif_bracket)
    fL = foot_serif(xL, 0.0, s.stem_v, s.serif_ext * 0.92, s.serif_ext * 0.55, s.serif_slab, s.serif_bracket)
    exit_h = cursive_exit_hook(xR, 0.0, s.stem_v, s.stem_h, ext=76.0)
    return union_all([sL, sR, arch, hs, fL, exit_h])


def _ital_dotlessi(s: StyleParams) -> pathops.Path:
    xS = 300.0
    stem = vstem(xS, 76.0, X_HEIGHT - 24.0, s.stem_v)
    entry = cursive_entry_hook(xS, X_HEIGHT, s.stem_v, s.stem_h, ext=92.0)
    exit_h = cursive_exit_hook(xS, 0.0, s.stem_v, s.stem_h, ext=92.0)
    return union_all([stem, entry, exit_h])


def _ital_i(s: StyleParams) -> pathops.Path:
    base = _ital_dotlessi(s)
    dot = book_dot(300.0, X_HEIGHT + 150.0, s.dot_radius, s.dot_radius * 1.03)
    return union_all([base, dot])


def _ital_j(s: StyleParams) -> pathops.Path:
    D = DESCENDER
    xS = 344.0
    stem = vstem(xS, -34.0, X_HEIGHT - 24.0, s.stem_v)
    entry = cursive_entry_hook(xS, X_HEIGHT, s.stem_v, s.stem_h, ext=96.0)
    hook_seg: CubicSeg = ((xS, -22.0), (xS, D + 8.0), (258.0, D - 6.0), (146.0, D + 48.0))
    hook = modulated_stroke([hook_seg], w_v=s.stem_v, w_h=s.stem_h, stress_deg=s.stress_deg)
    lobe = book_dot(148.0, D + 58.0, s.dot_radius * 0.90, s.dot_radius * 0.84)
    dot = book_dot(xS, X_HEIGHT + 150.0, s.dot_radius, s.dot_radius * 1.03)
    return union_all([stem, entry, hook, lobe, dot])


def _ital_k(s: StyleParams) -> pathops.Path:
    """Open-crotch curved book-italic `k` (never fills into a closed dark knot in Bold Italic)."""
    X = X_HEIGHT
    xS = 162.0
    stem = vstem(xS, 0.0, ASCENDER, s.stem_v)
    hs = humanist_head_serif(xS, ASCENDER, s.stem_v, s.head_ext, s.serif_slab, s.head_drop, s.serif_bracket)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext * 0.92, s.serif_ext * 0.55, s.serif_slab, s.serif_bracket)

    # Graceful open calligraphic upper arm arching out to a warm teardrop ball terminal
    arm_seg: CubicSeg = (
        (xS + 14.0, X * 0.43),
        (246.0, X * 0.66),
        (348.0, X + 8.0),
        (446.0, X - 36.0),
    )
    arm = modulated_stroke(
        [arm_seg],
        w_v=s.diag_thin * 0.96,
        w_h=s.stem_h * 0.92,
        stress_deg=s.stress_deg,
        weight_fn=lambda t: 0.78 + 0.22 * t,
    )
    lobe = book_dot(442.0, X - 48.0, s.dot_radius * 0.88, s.dot_radius * 0.84)

    # Swept lower leg branching cleanly from the arm into a cursive exit pot-hook
    leg_seg: CubicSeg = (
        (254.0, X * 0.52),
        (338.0, 232.0),
        (368.0, -8.0),
        (486.0, 72.0),
    )
    leg = modulated_stroke([leg_seg], w_v=s.diag_thick * 0.92, w_h=s.stem_h * 0.92, stress_deg=s.stress_deg, cap_end="round")
    return union_all([stem, hs, bs, arm, lobe, leg])


def _ital_l(s: StyleParams) -> pathops.Path:
    xS = 294.0
    stem = vstem(xS, 76.0, ASCENDER, s.stem_v)
    hs = humanist_head_serif(xS, ASCENDER, s.stem_v, s.head_ext * 1.45, s.serif_slab, s.head_drop, s.serif_bracket)
    exit_h = cursive_exit_hook(xS, 0.0, s.stem_v, s.stem_h, ext=106.0)
    return union_all([stem, hs, exit_h])


def _ital_m(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    sv = s.stem_v * 0.85
    sh = s.stem_h * 0.92
    x0, x1, x2 = 114.0, 294.0, 474.0
    y_turn = X - 154.0
    s0 = vstem(x0, 0.0, X - 22.0, sv)
    s1 = vstem(x1, 0.0, y_turn + 12.0, sv)
    s2 = vstem(x2, 74.0, y_turn + 12.0, sv)

    def mini_arch(xa: float, xb: float) -> pathops.Path:
        pk = xa + 0.56 * (xb - xa)
        tc = X + s.overshoot - sh * 0.48
        segs: list[CubicSeg] = [
            ((xa + 8.0, X - 126.0), (xa + 24.0, tc - 4.0), (pk - 32.0, tc), (pk, tc)),
            ((pk, tc), (xb - 26.0, tc), (xb, X - 54.0), (xb, y_turn)),
        ]
        return modulated_stroke(segs, w_v=sv, w_h=sh, stress_deg=s.stress_deg, weight_fn=lambda t: 0.78 + 0.22 * min(1.0, t * 2.4))

    entry = cursive_entry_hook(x0, X, sv, sh, ext=58.0)
    f0 = foot_serif(x0, 0.0, sv, s.serif_ext * 0.65, s.serif_ext * 0.45, s.serif_slab, s.serif_bracket * 0.8)
    f1 = foot_serif(x1, 0.0, sv, s.serif_ext * 0.45, s.serif_ext * 0.45, s.serif_slab, s.serif_bracket * 0.8)
    exit_h = cursive_exit_hook(x2, 0.0, sv, sh, ext=66.0)
    return union_all([s0, s1, s2, mini_arch(x0, x1), mini_arch(x1, x2), entry, f0, f1, exit_h])


def _ital_n(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    xL, xR = 160.0, 434.0
    y_turn = X - 164.0
    sL = vstem(xL, 0.0, X - 22.0, s.stem_v)
    sR = vstem(xR, 76.0, y_turn + 12.0, s.stem_v)
    arch = _shoulder_arch(xL, xR, X - 134.0, X + s.overshoot, y_turn, s)
    entry = cursive_entry_hook(xL, X, s.stem_v, s.stem_h, ext=72.0)
    fL = foot_serif(xL, 0.0, s.stem_v, s.serif_ext * 0.90, s.serif_ext * 0.55, s.serif_slab, s.serif_bracket)
    exit_h = cursive_exit_hook(xR, 0.0, s.stem_v, s.stem_h, ext=76.0)
    return union_all([sL, sR, arch, entry, fL, exit_h])


def _ital_p(s: StyleParams) -> pathops.Path:
    xS = 162.0
    stem = vstem(xS, DESCENDER, X_HEIGHT - 22.0, s.stem_v)
    entry = cursive_entry_hook(xS, X_HEIGHT, s.stem_v, s.stem_h, ext=72.0)
    bs = foot_serif(xS, DESCENDER, s.stem_v, s.serif_ext, s.serif_ext * 1.10, s.serif_slab, s.serif_bracket)
    bowl = _right_lower_bowl(xS, s)
    return union_all([stem, entry, bs, bowl])


def _ital_r(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    xS = 228.0
    stem = vstem(xS, 0.0, X - 22.0, s.stem_v)
    entry = cursive_entry_hook(xS, X, s.stem_v, s.stem_h, ext=80.0)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext * 1.10, s.serif_ext * 1.48, s.serif_slab, s.serif_bracket)
    arch_seg: CubicSeg = ((xS + 10.0, X - 134.0), (xS + 44.0, X + 6.0), (366.0, X + 14.0), (466.0, X - 42.0))
    arch = modulated_stroke([arch_seg], w_v=s.stem_v * 0.94, w_h=s.stem_h, stress_deg=s.stress_deg, weight_fn=lambda t: 0.76 + 0.24 * min(1.0, t * 2.2))
    lobe = book_dot(460.0, X - 54.0, s.dot_radius * 0.92, s.dot_radius * 0.88)
    return union_all([stem, entry, bs, arch, lobe])


def _ital_u(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    ov = s.overshoot
    xL, xR = 160.0, 434.0
    y_turn = 172.0
    sL = vstem(xL, y_turn - 10.0, X - 22.0, s.stem_v)
    sR = vstem(xR, 76.0, X + 4.0, s.stem_v)
    bot_c = -ov + s.stem_h * 0.48
    pk = xR - 0.54 * (xR - xL)
    arch_segs: list[CubicSeg] = [
        ((xL, y_turn), (xL, 58.0), (pk - 46.0, bot_c), (pk, bot_c)),
        ((pk, bot_c), (pk + 56.0, bot_c), (xR - 36.0, bot_c + 8.0), (xR - 12.0, 118.0)),
    ]
    arch = modulated_stroke(arch_segs, w_v=s.stem_v, w_h=s.stem_h, stress_deg=s.stress_deg)
    entry = cursive_entry_hook(xL, X, s.stem_v, s.stem_h, ext=72.0)
    exit_h = cursive_exit_hook(xR, 0.0, s.stem_v, s.stem_h, ext=76.0)
    return union_all([sL, sR, arch, entry, exit_h])


def _ital_v(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    # Soft curved cursive v bowl with entry hook
    entry = cursive_entry_hook(156.0, X, s.stem_v, s.stem_h, ext=66.0)
    segs: list[CubicSeg] = [
        ((156.0, X - 24.0), (156.0, 184.0), (206.0, -4.0), (288.0, -4.0)),
        ((288.0, -4.0), (376.0, -4.0), (464.0, 210.0), (466.0, X - 6.0)),
    ]
    bowl = modulated_stroke(segs, w_v=s.stem_v, w_h=s.stem_h, stress_deg=s.stress_deg, cap_end="round")
    return union_all([entry, bowl])


def _ital_w(s: StyleParams) -> pathops.Path:
    """Open, density-balanced cursive double-bowl `w` with cusp ink-trap relief."""
    X = X_HEIGHT
    w_scale = 0.76 if s.us_weight_class >= 700 else (0.79 if s.us_weight_class >= 500 else 0.82)
    sv = s.stem_v * w_scale
    sh = s.stem_h * 0.86
    entry = cursive_entry_hook(108.0, X, sv, sh, ext=52.0)
    y_cusp = X - 52.0
    segs1: list[CubicSeg] = [
        ((108.0, X - 24.0), (108.0, 162.0), (146.0, -4.0), (206.0, -4.0)),
        ((206.0, -4.0), (268.0, -4.0), (304.0, 164.0), (306.0, y_cusp)),
    ]
    segs2: list[CubicSeg] = [
        ((306.0, y_cusp), (306.0, 158.0), (340.0, -4.0), (402.0, -4.0)),
        ((402.0, -4.0), (466.0, -4.0), (508.0, 196.0), (510.0, X - 6.0)),
    ]
    b1 = modulated_stroke(segs1, w_v=sv, w_h=sh, stress_deg=s.stress_deg, cap_end="round")
    b2 = modulated_stroke(segs2, w_v=sv, w_h=sh, stress_deg=s.stress_deg, cap_end="round")
    body = union_all([entry, b1, b2])
    trap = vertex_ink_trap(306.0, y_cusp - 44.0, y_cusp - 190.0, tip_hw=3.0, mouth_hw=15.0)
    return diff_path(body, trap)


def _ital_x(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    # Flowing calligraphic italic x: main downstroke S-curve + crossing stroke
    main_seg: CubicSeg = ((132.0, X - 62.0), (218.0, X + 28.0), (382.0, -28.0), (468.0, 62.0))
    cross_seg: CubicSeg = ((464.0, X - 24.0), (416.0, X + 14.0), (184.0, -14.0), (136.0, 24.0))
    m = modulated_stroke([main_seg], w_v=s.diag_thick * 0.96, w_h=s.stem_h, stress_deg=s.stress_deg, cap_start="round", cap_end="round")
    c = modulated_stroke([cross_seg], w_v=s.diag_thin * 0.94, w_h=s.stem_h * 0.92, stress_deg=s.stress_deg, cap_start="lobe", cap_end="lobe")
    return union_all([m, c])


def _ital_y(s: StyleParams) -> pathops.Path:
    X = X_HEIGHT
    D = DESCENDER
    entry = cursive_entry_hook(152.0, X, s.stem_v, s.stem_h, ext=66.0)
    u_segs: list[CubicSeg] = [
        ((152.0, X - 24.0), (152.0, 174.0), (198.0, -2.0), (278.0, -2.0)),
        ((278.0, -2.0), (354.0, -2.0), (418.0, 124.0), (436.0, 200.0)),
    ]
    stem_seg: CubicSeg = ((438.0, X), (438.0, 96.0), (438.0, D + 14.0), (242.0, D - 4.0))
    hook_seg: CubicSeg = ((242.0, D - 4.0), (188.0, D - 4.0), (144.0, D + 18.0), (136.0, D + 54.0))
    bowl = modulated_stroke(u_segs, w_v=s.stem_v, w_h=s.stem_h, stress_deg=s.stress_deg)
    tail = modulated_stroke([stem_seg, hook_seg], w_v=s.stem_v, w_h=s.stem_h, stress_deg=s.stress_deg, cap_start="butt", cap_end="lobe")
    return union_all([entry, bowl, tail])
