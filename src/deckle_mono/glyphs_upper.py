"""Uppercase Latin & extended book-serif capitals (A-Z, AE, OE, Oslash, Eth, Thorn).

Designed with Bookerly-inspired transitional/humanist proportions tuned for 300 PPI E-Ink:
- Bracketed flat serifs for horizontal line-tracking stability.
- Open apertures on C, G, S with sculpted sheared beak terminals.
- Signature editorial K (full upper-arm serif, uncluttered swept lower leg).
- Below-baseline J and lyrical calligraphic Q tail.
"""

from __future__ import annotations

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
    slant_italic,
    terminal_beak,
    union_all,
    vertex_ink_trap,
    vstem,
)
from .params import CAP_HEIGHT, CENTER_X, StyleParams


def build_uppercase(s: StyleParams) -> dict[str, pathops.Path]:
    raw: dict[str, pathops.Path] = {
        "A": _cap_A(s),
        "B": _cap_B(s),
        "C": _cap_C(s),
        "D": _cap_D(s),
        "E": _cap_E(s),
        "F": _cap_F(s),
        "G": _cap_G(s),
        "H": _cap_H(s),
        "I": _cap_I(s),
        "J": _cap_J(s),
        "K": _cap_K(s),
        "L": _cap_L(s),
        "M": _cap_M(s),
        "N": _cap_N(s),
        "O": _cap_O(s),
        "P": _cap_P(s),
        "Q": _cap_Q(s),
        "R": _cap_R(s),
        "S": _cap_S(s),
        "T": _cap_T(s),
        "U": _cap_U(s),
        "V": _cap_V(s),
        "W": _cap_W(s),
        "X": _cap_X(s),
        "Y": _cap_Y(s),
        "Z": _cap_Z(s),
        "AE": _cap_AE(s),
        "OE": _cap_OE(s),
        "Oslash": _cap_Oslash(s),
        "Eth": _cap_Eth(s),
        "Thorn": _cap_Thorn(s),
    }
    if s.is_italic:
        return {k: slant_italic(v, s.slope_deg, pivot_y=CAP_HEIGHT * 0.46) for k, v in raw.items()}
    return raw


def _cap_A(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    apex_y = H + 8.0
    xL, xR = 114.0, 486.0
    left_leg = diagonal_limb(CENTER_X - 8.0, apex_y, xL, 0.0, s.diag_thin)
    right_leg = diagonal_limb(CENTER_X + 8.0, apex_y, xR, 0.0, s.diag_thick)
    bar = hbar(176.0, 424.0, H * 0.36, s.stem_h * 0.94)
    fL = foot_serif(xL, 0.0, s.diag_thin, s.serif_ext * 0.85, s.serif_ext * 0.72, s.serif_slab, s.serif_bracket)
    fR = foot_serif(xR, 0.0, s.diag_thick, s.serif_ext * 0.72, s.serif_ext * 0.85, s.serif_slab, s.serif_bracket)
    body = union_all([left_leg, right_leg, bar, fL, fR])
    body = diff_path(body, rect(-50.0, H + 4.0, 650.0, H + 120.0))
    # Subtle E-Ink inner apex ink-trap
    trap = vertex_ink_trap(CENTER_X - 2.0, H - 38.0, H - 190.0, tip_hw=3.5, mouth_hw=18.0)
    return diff_path(body, trap)


def _bowl_lobe_right(x_left: float, x_right: float, y_bot: float, y_top: float, w_v: float, w_h: float, stress: float) -> pathops.Path:
    """D-shaped right-facing calligraphic bowl attached to vertical stem at x_left."""
    cy = 0.5 * (y_bot + y_top)
    ry = 0.5 * (y_top - y_bot)
    rx = x_right - x_left
    ring = calligraphic_oval_ring(x_left, cy, rx, ry, w_v, w_h, stress_deg=stress)
    right_half = diff_path(ring, rect(-200.0, y_bot - 50.0, x_left, y_top + 50.0))
    top_link = rect(x_left - 20.0, y_top - w_h, x_left + 12.0, y_top)
    bot_link = rect(x_left - 20.0, y_bot, x_left + 12.0, y_bot + w_h)
    return union_all([right_half, top_link, bot_link])


def _cap_B(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xS = 152.0
    mid_y = H * 0.525
    stem = vstem(xS, 0.0, H, s.stem_v)
    top_s = cap_serif(xS, H, s.stem_v, s.serif_ext, 0.0, s.serif_slab, s.serif_bracket)
    bot_s = foot_serif(xS, 0.0, s.stem_v, s.serif_ext, 0.0, s.serif_slab, s.serif_bracket)
    upper = _bowl_lobe_right(xS + 32.0, 474.0, mid_y - s.stem_h * 0.48, H, s.bowl_v * 0.94, s.stem_h * 0.95, s.stress_deg)
    lower = _bowl_lobe_right(xS + 36.0, 500.0, 0.0, mid_y + s.stem_h * 0.48, s.bowl_v, s.stem_h, s.stress_deg)
    top_bar = rect(xS, H - s.stem_h * 0.95, xS + 55.0, H)
    mid_bar = rect(xS, mid_y - s.stem_h * 0.48, xS + 55.0, mid_y + s.stem_h * 0.48)
    bot_bar = rect(xS, 0.0, xS + 60.0, s.stem_h)
    return union_all([stem, top_s, bot_s, upper, lower, top_bar, mid_bar, bot_bar])


def _cap_C(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    ov = s.overshoot
    cy = H * 0.5
    rx, ry = 216.0, cy + ov
    cx = 310.0
    ring = calligraphic_oval_ring(cx, cy, rx, ry, s.bowl_v, s.stem_h, stress_deg=s.stress_deg)
    # Open generous right-side aperture for E-Ink clarity
    cut = polygon([(cx + 12.0, cy + 4.0), (650.0, H * 0.77), (650.0, H * 0.21)])
    arc = diff_path(ring, cut)
    # Smoothly integrated transitional upper book-serif beak & warm lower terminal lobe
    beak_top = polygon([
        (cx + rx - 108.0, H - s.stem_h * 0.85),
        (cx + rx - 14.0, H - 18.0),
        (cx + rx - 8.0, H * 0.71),
        (cx + rx - s.serif_slab - 14.0, H * 0.72),
        (cx + rx - s.serif_slab - 36.0, H - s.stem_h * 1.15),
    ])
    lobe_bot = terminal_beak(cx + rx - 30.0, H * 0.21, 38.0, s.stem_h * 0.60, s.stem_h * 0.46)
    return union_all([arc, beak_top, lobe_bot])


def _cap_D(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xS = 148.0
    stem = vstem(xS, 0.0, H, s.stem_v)
    top_s = cap_serif(xS, H, s.stem_v, s.serif_ext, 0.0, s.serif_slab, s.serif_bracket)
    bot_s = foot_serif(xS, 0.0, s.stem_v, s.serif_ext, 0.0, s.serif_slab, s.serif_bracket)
    bowl = _bowl_lobe_right(xS + 44.0, 504.0, 0.0, H, s.bowl_v, s.stem_h, s.stress_deg)
    t_bar = rect(xS, H - s.stem_h, xS + 62.0, H)
    b_bar = rect(xS, 0.0, xS + 62.0, s.stem_h)
    return union_all([stem, top_s, bot_s, bowl, t_bar, b_bar])


def _cap_E(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xS = 156.0
    xTop, xMid, xBot = 486.0, 434.0, 496.0
    stem = vstem(xS, 0.0, H, s.stem_v)
    ts = cap_serif(xS, H, s.stem_v, s.serif_ext, 0.0, s.serif_slab, s.serif_bracket)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext, 0.0, s.serif_slab, s.serif_bracket)
    top_arm = rect(xS, H - s.stem_h, xTop, H)
    mid_arm = hbar(xS, xMid, H * 0.515, s.stem_h * 0.94)
    bot_arm = rect(xS, 0.0, xBot, s.stem_h)
    as_top = arm_serif_v(xTop, H - s.stem_h, -s.stem_h, 74.0, s.serif_slab, s.serif_bracket * 0.9, point_up=False)
    as_bot = arm_serif_v(xBot, s.stem_h, s.stem_h, 80.0, s.serif_slab, s.serif_bracket * 0.9, point_up=True)
    # Classic small symmetric cross-serif on middle arm of E
    mid_s = vstem(xMid - s.serif_slab * 0.45, H * 0.515 - 64.0, H * 0.515 + 64.0, s.serif_slab * 0.9)
    return union_all([stem, ts, bs, top_arm, mid_arm, bot_arm, as_top, as_bot, mid_s])


def _cap_F(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xS = 160.0
    xTop, xMid = 490.0, 436.0
    stem = vstem(xS, 0.0, H, s.stem_v)
    ts = cap_serif(xS, H, s.stem_v, s.serif_ext, 0.0, s.serif_slab, s.serif_bracket)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext, s.serif_ext * 1.15, s.serif_slab, s.serif_bracket)
    top_arm = rect(xS, H - s.stem_h, xTop, H)
    mid_arm = hbar(xS, xMid, H * 0.505, s.stem_h * 0.94)
    as_top = arm_serif_v(xTop, H - s.stem_h, -s.stem_h, 76.0, s.serif_slab, s.serif_bracket * 0.9, point_up=False)
    mid_s = vstem(xMid - s.serif_slab * 0.45, H * 0.505 - 64.0, H * 0.505 + 64.0, s.serif_slab * 0.9)
    return union_all([stem, ts, bs, top_arm, mid_arm, as_top, mid_s])


def _cap_G(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    ov = s.overshoot
    cy = H * 0.5
    cx = 304.0
    rx, ry = 216.0, cy + ov
    ring = calligraphic_oval_ring(cx, cy, rx, ry, s.bowl_v, s.stem_h, stress_deg=s.stress_deg)
    cut = polygon([(cx + 8.0, cy + 16.0), (650.0, H * 0.77), (650.0, H * 0.40), (cx + 8.0, H * 0.40)])
    arc = diff_path(ring, cut)
    beak_top = polygon([
        (cx + rx - 108.0, H - s.stem_h * 0.85),
        (cx + rx - 14.0, H - 18.0),
        (cx + rx - 8.0, H * 0.71),
        (cx + rx - s.serif_slab - 14.0, H * 0.72),
        (cx + rx - s.serif_slab - 36.0, H - s.stem_h * 1.15),
    ])
    throat_x = cx + rx - s.stem_v * 0.5 - 6.0
    bar_y = H * 0.43
    spur_stem = vstem(throat_x, H * 0.08, bar_y, s.stem_v * 0.94)
    cross = cap_serif(throat_x, bar_y, s.stem_v * 0.94, s.serif_ext * 1.15, s.serif_ext * 0.55, s.serif_slab, s.serif_bracket * 0.8)
    return union_all([arc, beak_top, spur_stem, cross])


def _cap_H(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xL, xR = 144.0, 456.0
    sL = vstem(xL, 0.0, H, s.stem_v)
    sR = vstem(xR, 0.0, H, s.stem_v)
    bar = hbar(xL, xR, H * 0.515, s.stem_h)
    parts = [
        sL,
        sR,
        bar,
        cap_serif(xL, H, s.stem_v, s.serif_ext, s.serif_ext * 0.82, s.serif_slab, s.serif_bracket),
        cap_serif(xR, H, s.stem_v, s.serif_ext * 0.82, s.serif_ext, s.serif_slab, s.serif_bracket),
        foot_serif(xL, 0.0, s.stem_v, s.serif_ext, s.serif_ext * 0.82, s.serif_slab, s.serif_bracket),
        foot_serif(xR, 0.0, s.stem_v, s.serif_ext * 0.82, s.serif_ext, s.serif_slab, s.serif_bracket),
    ]
    return union_all(parts)


def _cap_I(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    ext = s.serif_ext * 1.75  # Generous editorial cross-serifs for zero I/l/1 ambiguity
    stem = vstem(CENTER_X, 0.0, H, s.stem_v)
    ts = cap_serif(CENTER_X, H, s.stem_v, ext, ext, s.serif_slab, s.serif_bracket)
    bs = foot_serif(CENTER_X, 0.0, s.stem_v, ext, ext, s.serif_slab, s.serif_bracket)
    return union_all([stem, ts, bs])


def _cap_J(s: StyleParams) -> pathops.Path:
    """Editorial below-baseline capital J with warm teardrop hook."""
    H = CAP_HEIGHT
    xS = 382.0
    y_bot = -88.0
    stem = vstem(xS, 86.0, H, s.stem_v)
    ts = cap_serif(xS, H, s.stem_v, s.serif_ext * 1.35, s.serif_ext * 1.05, s.serif_slab, s.serif_bracket)
    hook_seg: CubicSeg = (
        (xS, 100.0),
        (xS, y_bot + 16.0),
        (292.0, y_bot),
        (178.0, y_bot + 54.0),
    )
    hook = modulated_stroke([hook_seg], w_v=s.stem_v, w_h=s.stem_h, stress_deg=s.stress_deg)
    lobe = book_dot(176.0, y_bot + 66.0, s.dot_radius * 0.94, s.dot_radius * 0.88)
    return union_all([stem, ts, hook, lobe])


def _cap_K(s: StyleParams) -> pathops.Path:
    """Bookerly-inspired editorial K: bracketed upper arm serif, clean swept lower leg."""
    H = CAP_HEIGHT
    xS = 148.0
    xArm = 468.0
    xLeg = 492.0
    stem = vstem(xS, 0.0, H, s.stem_v)
    ts = cap_serif(xS, H, s.stem_v, s.serif_ext, s.serif_ext * 0.85, s.serif_slab, s.serif_bracket)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext, s.serif_ext * 0.85, s.serif_slab, s.serif_bracket)

    arm = diagonal_limb(xArm, H, xS + s.stem_v * 0.35, H * 0.42, s.diag_thin)
    arm_ts = cap_serif(xArm, H, s.diag_thin, s.serif_ext * 0.85, s.serif_ext * 0.85, s.serif_slab, s.serif_bracket)

    # Swept lower leg attaches cleanly along the upper arm with subtle outward foot spur (no inner serif clutter!)
    leg = diagonal_limb(xS + 98.0, H * 0.535, xLeg, 0.0, s.diag_thick)
    leg_foot = foot_serif(xLeg, 0.0, s.diag_thick, 0.0, s.serif_ext * 0.85, s.serif_slab, s.serif_bracket)
    return union_all([stem, ts, bs, arm, arm_ts, leg, leg_foot])


def _cap_L(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xS = 160.0
    xBot = 496.0
    stem = vstem(xS, 0.0, H, s.stem_v)
    ts = cap_serif(xS, H, s.stem_v, s.serif_ext, s.serif_ext * 1.15, s.serif_slab, s.serif_bracket)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext, 0.0, s.serif_slab, s.serif_bracket)
    bot_arm = rect(xS, 0.0, xBot, s.stem_h)
    as_bot = arm_serif_v(xBot, s.stem_h, s.stem_h, 92.0, s.serif_slab, s.serif_bracket, point_up=True)
    return union_all([stem, ts, bs, bot_arm, as_bot])


def _cap_M(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xL, xR = 114.0, 486.0
    thin_v = s.stem_v * 0.78
    thick_v = s.stem_v * 0.88
    sL = vstem(xL, 0.0, H, thin_v)
    sR = vstem(xR, 0.0, H, thick_v)
    y_vertex = 52.0
    dL = diagonal_limb(xL + thin_v * 0.28, H, CENTER_X - 4.0, y_vertex, s.diag_thick * 0.84)
    dR = diagonal_limb(xR - thick_v * 0.28, H, CENTER_X + 4.0, y_vertex, s.diag_thin * 0.84)
    parts = [
        sL,
        sR,
        dL,
        dR,
        cap_serif(xL, H, thin_v, s.serif_ext * 0.80, 0.0, s.serif_slab, s.serif_bracket),
        cap_serif(xR, H, thick_v, 0.0, s.serif_ext * 0.80, s.serif_slab, s.serif_bracket),
        foot_serif(xL, 0.0, thin_v, s.serif_ext * 0.80, s.serif_ext * 0.72, s.serif_slab, s.serif_bracket),
        foot_serif(xR, 0.0, thick_v, s.serif_ext * 0.72, s.serif_ext * 0.80, s.serif_slab, s.serif_bracket),
    ]
    body = union_all(parts)
    body = diff_path(body, rect(-50.0, H, 650.0, H + 120.0))
    body = diff_path(body, rect(CENTER_X - 80.0, -50.0, CENTER_X + 80.0, y_vertex))
    traps = union_all([
        vertex_ink_trap(CENTER_X + 2.0, y_vertex + 34.0, y_vertex + 210.0, tip_hw=3.5, mouth_hw=18.0),
        vertex_ink_trap(xL + thin_v * 0.5 + 4.0, H - 36.0, H - 200.0, tip_hw=3.0, mouth_hw=14.0),
        vertex_ink_trap(xR - thick_v * 0.5 - 4.0, H - 36.0, H - 200.0, tip_hw=3.0, mouth_hw=14.0),
    ])
    return diff_path(body, traps)


def _cap_N(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xL, xR = 142.0, 458.0
    thin_v = s.stem_v * 0.82
    sL = vstem(xL, 0.0, H, thin_v)
    sR = vstem(xR, 0.0, H, thin_v)
    diag = diagonal_limb(xL + 8.0, H, xR - 8.0, 0.0, s.diag_thick * 1.02)
    parts = [
        sL,
        sR,
        diag,
        cap_serif(xL, H, thin_v, s.serif_ext * 0.92, 0.0, s.serif_slab, s.serif_bracket),
        cap_serif(xR, H, thin_v, s.serif_ext * 0.85, s.serif_ext * 0.92, s.serif_slab, s.serif_bracket),
        foot_serif(xL, 0.0, thin_v, s.serif_ext * 0.92, s.serif_ext * 0.85, s.serif_slab, s.serif_bracket),
    ]
    body = union_all(parts)
    body = diff_path(body, rect(-50.0, H, 650.0, H + 120.0))
    body = diff_path(body, rect(-50.0, -120.0, 650.0, 0.0))
    return body


def _cap_O(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    ov = s.overshoot
    cy = H * 0.5
    return calligraphic_oval_ring(CENTER_X, cy, 224.0, cy + ov, s.bowl_v, s.stem_h, stress_deg=s.stress_deg)


def _cap_P(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xS = 156.0
    mid_y = H * 0.455
    stem = vstem(xS, 0.0, H, s.stem_v)
    ts = cap_serif(xS, H, s.stem_v, s.serif_ext, 0.0, s.serif_slab, s.serif_bracket)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext, s.serif_ext * 1.15, s.serif_slab, s.serif_bracket)
    bowl = _bowl_lobe_right(xS + 38.0, 492.0, mid_y, H, s.bowl_v * 0.98, s.stem_h, s.stress_deg)
    t_bar = rect(xS, H - s.stem_h, xS + 58.0, H)
    m_bar = rect(xS, mid_y, xS + 58.0, mid_y + s.stem_h * 0.96)
    return union_all([stem, ts, bs, bowl, t_bar, m_bar])


def _cap_Q(s: StyleParams) -> pathops.Path:
    ring = _cap_O(s)
    # Flowing lyrical book-typography tail sweeping smoothly below the baseline
    tail_seg: CubicSeg = (
        (304.0, 56.0),
        (356.0, -28.0),
        (430.0, -118.0),
        (528.0, -102.0),
    )
    tail = modulated_stroke(
        [tail_seg],
        w_v=s.stem_v * 0.88,
        w_h=s.stem_h * 0.96,
        stress_deg=s.stress_deg,
        weight_fn=lambda t: 1.04 - 0.28 * t,
        cap_end="round",
    )
    return union_all([ring, tail])


def _cap_R(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xS = 148.0
    mid_y = H * 0.48
    stem = vstem(xS, 0.0, H, s.stem_v)
    ts = cap_serif(xS, H, s.stem_v, s.serif_ext, 0.0, s.serif_slab, s.serif_bracket)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext, s.serif_ext * 0.90, s.serif_slab, s.serif_bracket)
    bowl = _bowl_lobe_right(xS + 34.0, 474.0, mid_y, H, s.bowl_v * 0.95, s.stem_h * 0.96, s.stress_deg)
    t_bar = rect(xS, H - s.stem_h * 0.96, xS + 54.0, H)
    m_bar = rect(xS, mid_y, xS + 54.0, mid_y + s.stem_h * 0.95)
    # Gracefully curved editorial R leg with outward foot spur
    leg_seg: CubicSeg = (
        (312.0, mid_y + 24.0),
        (376.0, mid_y - 18.0),
        (424.0, 120.0),
        (482.0, 0.0),
    )
    leg = modulated_stroke([leg_seg], w_v=s.diag_thick, w_h=s.stem_h, stress_deg=s.stress_deg)
    leg = diff_path(leg, rect(-50.0, -120.0, 650.0, 0.0))
    leg_foot = foot_serif(480.0, 0.0, s.diag_thick * 0.92, 0.0, s.serif_ext * 0.85, s.serif_slab, s.serif_bracket)
    return union_all([stem, ts, bs, bowl, t_bar, m_bar, leg, leg_foot])


def _cap_S(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    ov = s.overshoot
    top_y = H + ov - s.stem_h * 0.5
    bot_y = -ov + s.stem_h * 0.5
    mid_y = H * 0.515
    segs: list[CubicSeg] = [
        ((462.0, H * 0.78), (432.0, top_y + 2.0), (346.0, top_y), (294.0, top_y)),
        ((294.0, top_y), (180.0, top_y), (126.0, H * 0.83), (126.0, H * 0.725)),
        ((126.0, H * 0.725), (126.0, H * 0.59), (222.0, mid_y + 26.0), (304.0, mid_y)),
        ((304.0, mid_y), (402.0, mid_y - 30.0), (482.0, H * 0.40), (482.0, H * 0.255)),
        ((482.0, H * 0.255), (482.0, H * 0.09), (406.0, bot_y), (296.0, bot_y)),
        ((296.0, bot_y), (218.0, bot_y), (150.0, bot_y + 22.0), (122.0, H * 0.22)),
    ]
    spine = modulated_stroke(segs, w_v=s.bowl_v * 0.96, w_h=s.stem_h, stress_deg=s.stress_deg + 10.0)
    top_beak = polygon([(392.0, H - s.stem_h * 0.85), (470.0, H - 14.0), (472.0, H * 0.73), (428.0, H * 0.74)])
    bot_beak = polygon([(118.0, 14.0), (196.0, s.stem_h * 0.85), (168.0, H * 0.24), (118.0, H * 0.23)])
    return union_all([spine, top_beak, bot_beak])


def _cap_T(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xL, xR = 92.0, 508.0
    stem = vstem(CENTER_X, 0.0, H, s.stem_v)
    bs = foot_serif(CENTER_X, 0.0, s.stem_v, s.serif_ext * 1.30, s.serif_ext * 1.30, s.serif_slab, s.serif_bracket)
    top_bar = rect(xL, H - s.stem_h, xR, H)
    sL = arm_serif_v(xL, H - s.stem_h, -s.stem_h, 82.0, s.serif_slab, s.serif_bracket * 0.9, point_up=False, point_left=True)
    sR = arm_serif_v(xR, H - s.stem_h, -s.stem_h, 82.0, s.serif_slab, s.serif_bracket * 0.9, point_up=False, point_left=False)
    return union_all([stem, bs, top_bar, sL, sR])


def _cap_U(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    ov = s.overshoot
    xL, xR = 148.0, 456.0
    y_turn = 236.0
    thin_r = s.stem_v * 0.84
    sL = vstem(xL, y_turn, H, s.stem_v)
    sR = vstem(xR, y_turn, H, thin_r)
    bot_y = -ov + s.stem_h * 0.5
    arch_segs: list[CubicSeg] = [
        ((xL, y_turn + 12.0), (xL, 76.0), (206.0, bot_y), (302.0, bot_y)),
        ((302.0, bot_y), (398.0, bot_y), (xR, 76.0), (xR, y_turn + 12.0)),
    ]
    arch = modulated_stroke(arch_segs, w_v=s.stem_v * 0.94, w_h=s.stem_h, stress_deg=s.stress_deg)
    tsL = cap_serif(xL, H, s.stem_v, s.serif_ext * 0.95, s.serif_ext * 0.80, s.serif_slab, s.serif_bracket)
    tsR = cap_serif(xR, H, thin_r, s.serif_ext * 0.80, s.serif_ext * 0.95, s.serif_slab, s.serif_bracket)
    return union_all([sL, sR, arch, tsL, tsR])


def _cap_V(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xL, xR = 114.0, 486.0
    y_bot = -8.0
    dL = diagonal_limb(xL, H, CENTER_X - 6.0, y_bot, s.diag_thick)
    dR = diagonal_limb(xR, H, CENTER_X + 6.0, y_bot, s.diag_thin)
    tsL = cap_serif(xL, H, s.diag_thick, s.serif_ext * 0.82, s.serif_ext * 0.72, s.serif_slab, s.serif_bracket)
    tsR = cap_serif(xR, H, s.diag_thin, s.serif_ext * 0.72, s.serif_ext * 0.82, s.serif_slab, s.serif_bracket)
    body = union_all([dL, dR, tsL, tsR])
    body = diff_path(body, rect(-50.0, -120.0, 650.0, -4.0))
    trap = vertex_ink_trap(CENTER_X + 2.0, 34.0, 210.0, tip_hw=3.5, mouth_hw=19.0)
    return diff_path(body, trap)


def _cap_W(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    outer_scale = 0.76 if s.us_weight_class >= 700 else 0.80
    inner_scale = 0.70 if s.us_weight_class >= 700 else 0.74
    tk_out = s.diag_thick * outer_scale
    tn_out = s.diag_thin * outer_scale
    tk_in = s.diag_thick * inner_scale
    tn_in = s.diag_thin * inner_scale
    x1, x2, x3, x4, x5 = 88.0, 194.0, 300.0, 406.0, 512.0
    y_mid = H * 0.73
    d1 = diagonal_limb(x1, H, x2, -6.0, tk_out)
    d2 = diagonal_limb(x2 + 4.0, -6.0, x3, y_mid, tn_in)
    d3 = diagonal_limb(x3, y_mid, x4 - 4.0, -6.0, tk_in)
    d4 = diagonal_limb(x4, -6.0, x5, H, tn_out)
    tsL = cap_serif(x1, H, tk_out, s.serif_ext * 0.68, s.serif_ext * 0.54, s.serif_slab, s.serif_bracket)
    tsR = cap_serif(x5, H, tn_out, s.serif_ext * 0.54, s.serif_ext * 0.68, s.serif_slab, s.serif_bracket)
    body = union_all([d1, d2, d3, d4, tsL, tsR])
    body = diff_path(body, rect(-50.0, -120.0, 650.0, -3.0))
    body = diff_path(body, rect(x3 - 60.0, y_mid - 2.0, x3 + 60.0, H + 50.0))
    traps = union_all([
        vertex_ink_trap(x2 + 3.0, 30.0, 210.0, tip_hw=3.5, mouth_hw=18.0),
        vertex_ink_trap(x4 + 1.0, 30.0, 210.0, tip_hw=3.5, mouth_hw=18.0),
        vertex_ink_trap(x3 - 2.0, y_mid - 32.0, y_mid - 200.0, tip_hw=3.5, mouth_hw=17.0),
    ])
    return diff_path(body, traps)


def _cap_X(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xL, xR = 132.0, 468.0
    d1 = diagonal_limb(xL, H, xR, 0.0, s.diag_thick)
    d2 = diagonal_limb(xR - 6.0, H, xL + 6.0, 0.0, s.diag_thin)
    parts = [
        d1,
        d2,
        cap_serif(xL, H, s.diag_thick, s.serif_ext * 0.82, s.serif_ext * 0.68, s.serif_slab, s.serif_bracket),
        cap_serif(xR - 6.0, H, s.diag_thin, s.serif_ext * 0.68, s.serif_ext * 0.82, s.serif_slab, s.serif_bracket),
        foot_serif(xL + 6.0, 0.0, s.diag_thin, s.serif_ext * 0.82, s.serif_ext * 0.68, s.serif_slab, s.serif_bracket),
        foot_serif(xR, 0.0, s.diag_thick, s.serif_ext * 0.68, s.serif_ext * 0.82, s.serif_slab, s.serif_bracket),
    ]
    return union_all(parts)


def _cap_Y(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xL, xR = 120.0, 480.0
    y_join = H * 0.43
    stem = vstem(CENTER_X, 0.0, y_join + 24.0, s.stem_v)
    dL = diagonal_limb(xL, H, CENTER_X - 4.0, y_join, s.diag_thick)
    dR = diagonal_limb(xR, H, CENTER_X + 4.0, y_join, s.diag_thin)
    tsL = cap_serif(xL, H, s.diag_thick, s.serif_ext * 0.82, s.serif_ext * 0.68, s.serif_slab, s.serif_bracket)
    tsR = cap_serif(xR, H, s.diag_thin, s.serif_ext * 0.68, s.serif_ext * 0.82, s.serif_slab, s.serif_bracket)
    bs = foot_serif(CENTER_X, 0.0, s.stem_v, s.serif_ext * 1.25, s.serif_ext * 1.25, s.serif_slab, s.serif_bracket)
    return union_all([stem, dL, dR, tsL, tsR, bs])


def _cap_Z(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xL, xR = 114.0, 488.0
    top_bar = rect(xL + 8.0, H - s.stem_h, xR, H)
    bot_bar = rect(xL, 0.0, xR + 6.0, s.stem_h)
    diag = diagonal_limb(xR - s.diag_thick * 0.38, H - s.stem_h * 0.3, xL + s.diag_thick * 0.38, s.stem_h * 0.3, s.diag_thick)
    s_top = arm_serif_v(xL + 8.0, H - s.stem_h, -s.stem_h, 80.0, s.serif_slab, s.serif_bracket * 0.9, point_up=False, point_left=True)
    s_bot = arm_serif_v(xR + 6.0, s.stem_h, s.stem_h, 84.0, s.serif_slab, s.serif_bracket * 0.9, point_up=True, point_left=False)
    body = union_all([top_bar, bot_bar, diag, s_top, s_bot])
    body = diff_path(body, rect(-50.0, H, 650.0, H + 120.0))
    body = diff_path(body, rect(-50.0, -120.0, 650.0, 0.0))
    return body


def _cap_AE(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    sv = s.stem_v * 0.88
    sh = s.stem_h * 0.92
    xMid = 318.0
    xL = 90.0
    xR = 522.0
    stem = vstem(xMid, 0.0, H, sv)
    leg = diagonal_limb(xMid - 10.0, H, xL, 0.0, s.diag_thin * 0.92)
    a_bar = hbar(144.0, xMid, H * 0.36, sh)
    fL = foot_serif(xL, 0.0, s.diag_thin * 0.92, s.serif_ext * 0.72, s.serif_ext * 0.65, s.serif_slab, s.serif_bracket)
    bsM = foot_serif(xMid, 0.0, sv, s.serif_ext * 0.65, 0.0, s.serif_slab, s.serif_bracket)
    top_arm = rect(xMid - 20.0, H - sh, xR, H)
    mid_arm = hbar(xMid, xR - 42.0, H * 0.515, sh)
    bot_arm = rect(xMid, 0.0, xR + 8.0, sh)
    as_top = arm_serif_v(xR, H - sh, -sh, 70.0, s.serif_slab * 0.9, s.serif_bracket * 0.8, point_up=False)
    as_bot = arm_serif_v(xR + 8.0, sh, sh, 74.0, s.serif_slab * 0.9, s.serif_bracket * 0.8, point_up=True)
    body = union_all([stem, leg, a_bar, fL, bsM, top_arm, mid_arm, bot_arm, as_top, as_bot])
    return diff_path(body, rect(-50.0, H, 650.0, H + 120.0))


def _cap_OE(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    ov = s.overshoot
    sv = s.stem_v * 0.88
    sh = s.stem_h * 0.92
    xMid = 324.0
    xR = 526.0
    cy = H * 0.5
    ring = calligraphic_oval_ring(260.0, cy, 184.0, cy + ov, s.bowl_v * 0.90, sh, stress_deg=s.stress_deg)
    left_c = diff_path(ring, rect(xMid, -50.0, 650.0, H + 50.0))
    stem = vstem(xMid, 0.0, H, sv)
    top_arm = rect(260.0, H - sh, xR, H)
    mid_arm = hbar(xMid, xR - 40.0, H * 0.515, sh)
    bot_arm = rect(260.0, 0.0, xR + 6.0, sh)
    as_top = arm_serif_v(xR, H - sh, -sh, 70.0, s.serif_slab * 0.9, s.serif_bracket * 0.8, point_up=False)
    as_bot = arm_serif_v(xR + 6.0, sh, sh, 74.0, s.serif_slab * 0.9, s.serif_bracket * 0.8, point_up=True)
    return union_all([left_c, stem, top_arm, mid_arm, bot_arm, as_top, as_bot])


def _cap_Oslash(s: StyleParams) -> pathops.Path:
    o = _cap_O(s)
    slash = diagonal_bar_butt(118.0, -34.0, 482.0, CAP_HEIGHT + 34.0, s.stem_h * 0.96, round_caps=True)
    return union_all([o, slash])


def _cap_Eth(s: StyleParams) -> pathops.Path:
    d = _cap_D(s)
    bar = hbar(76.0, 272.0, CAP_HEIGHT * 0.515, s.stem_h * 0.92)
    return union_all([d, bar])


def _cap_Thorn(s: StyleParams) -> pathops.Path:
    H = CAP_HEIGHT
    xS = 158.0
    stem = vstem(xS, 0.0, H, s.stem_v)
    ts = cap_serif(xS, H, s.stem_v, s.serif_ext, s.serif_ext * 1.10, s.serif_slab, s.serif_bracket)
    bs = foot_serif(xS, 0.0, s.stem_v, s.serif_ext, s.serif_ext * 1.15, s.serif_slab, s.serif_bracket)
    y_bot, y_top = H * 0.21, H * 0.79
    bowl = _bowl_lobe_right(xS + 34.0, 486.0, y_bot, y_top, s.bowl_v * 0.96, s.stem_h * 0.96, s.stress_deg)
    tb = rect(xS, y_top - s.stem_h * 0.96, xS + 56.0, y_top)
    bb = rect(xS, y_bot, xS + 56.0, y_bot + s.stem_h * 0.96)
    return union_all([stem, ts, bs, bowl, tb, bb])
