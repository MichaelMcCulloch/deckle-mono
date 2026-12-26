"""Analytical calligraphic cubic-Bézier & boolean contour kernel for Deckle Mono.

All glyph outlines are synthesized from scratch as exact closed 2D cubic Bézier paths
and merged via Skia PathOps boolean algebra into single watertight contours with zero
self-intersections or overlapping components.
"""

from __future__ import annotations

import math
from typing import Callable, Iterable

import pathops


Point = tuple[float, float]
CubicSeg = tuple[Point, Point, Point, Point]

KAPPA_CIRCLE = 0.5522847498307936
KAPPA_BOOK = 0.574  # Slightly fuller superellipse bowl for open E-Ink counters


def new_path() -> pathops.Path:
    return pathops.Path()


def union_all(paths: Iterable[pathops.Path]) -> pathops.Path:
    """Boolean union of multiple closed paths into clean non-overlapping contours."""
    items = [p for p in paths if len(p) > 0]
    if not items:
        return pathops.Path()
    acc = items[0]
    for p in items[1:]:
        acc = pathops.op(acc, p, pathops.PathOp.UNION)
    return pathops.simplify(acc, fix_winding=True)


def diff_path(a: pathops.Path, b: pathops.Path) -> pathops.Path:
    if len(b) == 0:
        return a
    res = pathops.op(a, b, pathops.PathOp.DIFFERENCE)
    return pathops.simplify(res, fix_winding=True)


def intersect_path(a: pathops.Path, b: pathops.Path) -> pathops.Path:
    res = pathops.op(a, b, pathops.PathOp.INTERSECTION)
    return pathops.simplify(res, fix_winding=True)


def transform_path(
    p: pathops.Path,
    xx: float = 1.0,
    xy: float = 0.0,
    yx: float = 0.0,
    yy: float = 1.0,
    dx: float = 0.0,
    dy: float = 0.0,
) -> pathops.Path:
    """Apply 2D affine matrix: x' = xx*x + xy*y + dx, y' = yx*x + yy*y + dy."""
    out = pathops.Path()
    for verb, pts in p:
        tpts = [(xx * x + xy * y + dx, yx * x + yy * y + dy) for (x, y) in pts]
        if verb == pathops.PathVerb.MOVE:
            out.moveTo(*tpts[0])
        elif verb == pathops.PathVerb.LINE:
            out.lineTo(*tpts[0])
        elif verb == pathops.PathVerb.QUAD:
            out.quadTo(*tpts[0], *tpts[1])
        elif verb == pathops.PathVerb.CUBIC:
            out.cubicTo(*tpts[0], *tpts[1], *tpts[2])
        elif verb == pathops.PathVerb.CLOSE:
            out.close()
    return pathops.simplify(out, fix_winding=True)


def translate(p: pathops.Path, dx: float, dy: float) -> pathops.Path:
    return transform_path(p, dx=dx, dy=dy)


def scale_about(p: pathops.Path, sx: float, sy: float, cx: float, cy: float) -> pathops.Path:
    return transform_path(p, xx=sx, yy=sy, dx=cx * (1.0 - sx), dy=cy * (1.0 - sy))


def rotate_about(p: pathops.Path, deg: float, cx: float, cy: float) -> pathops.Path:
    rad = math.radians(deg)
    c, s = math.cos(rad), math.sin(rad)
    return transform_path(
        p,
        xx=c,
        xy=-s,
        yx=s,
        yy=c,
        dx=cx - c * cx + s * cy,
        dy=cy - s * cx - c * cy,
    )


def slant_italic(p: pathops.Path, slope_deg: float, pivot_y: float = 260.0) -> pathops.Path:
    if abs(slope_deg) < 1e-6:
        return p
    k = math.tan(math.radians(slope_deg))
    return transform_path(p, xx=1.0, xy=k, yx=0.0, yy=1.0, dx=-k * pivot_y, dy=0.0)


def rect(x0: float, y0: float, x1: float, y1: float) -> pathops.Path:
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    p = pathops.Path()
    if xb - xa < 1e-4 or yb - ya < 1e-4:
        return p
    p.moveTo(xa, ya)
    p.lineTo(xb, ya)
    p.lineTo(xb, yb)
    p.lineTo(xa, yb)
    p.close()
    return p


def polygon(pts: list[Point]) -> pathops.Path:
    p = pathops.Path()
    if len(pts) < 3:
        return p
    p.moveTo(*pts[0])
    for pt in pts[1:]:
        p.lineTo(*pt)
    p.close()
    return p


def vstem(cx: float, y0: float, y1: float, width: float) -> pathops.Path:
    hw = width * 0.5
    return rect(cx - hw, y0, cx + hw, y1)


def hbar(x0: float, x1: float, cy: float, height: float) -> pathops.Path:
    hh = height * 0.5
    return rect(x0, cy - hh, x1, cy + hh)


def superellipse(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    kappa: float = KAPPA_BOOK,
    tilt_deg: float = 0.0,
) -> pathops.Path:
    """4-quadrant cubic Bézier oval with exact horizontal and vertical extrema."""
    p = pathops.Path()
    kx = rx * kappa
    ky = ry * kappa
    p.moveTo(cx + rx, cy)
    p.cubicTo(cx + rx, cy + ky, cx + kx, cy + ry, cx, cy + ry)
    p.cubicTo(cx - kx, cy + ry, cx - rx, cy + ky, cx - rx, cy)
    p.cubicTo(cx - rx, cy - ky, cx - kx, cy - ry, cx, cy - ry)
    p.cubicTo(cx + kx, cy - ry, cx + rx, cy - ky, cx + rx, cy)
    p.close()
    if abs(tilt_deg) > 1e-5:
        return rotate_about(p, tilt_deg, cx, cy)
    return p


def book_dot(cx: float, cy: float, rx: float, ry: float | None = None) -> pathops.Path:
    """Warm slightly-squircular editorial dot for i, j, :, ;, ., !, ?."""
    if ry is None:
        ry = rx * 1.03
    return superellipse(cx, cy, rx, ry, kappa=0.60)


def calligraphic_oval_ring(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    w_v: float,
    w_h: float,
    stress_deg: float = 8.5,
    outer_kappa: float = KAPPA_BOOK,
    inner_kappa: float = 0.565,
) -> pathops.Path:
    """Humanist book-serif oval ring with tilted inner counter axis."""
    outer = superellipse(cx, cy, rx, ry, kappa=outer_kappa, tilt_deg=0.0)
    irx = max(14.0, rx - w_v)
    iry = max(14.0, ry - w_h)
    # Tilting the inner counter produces authentic broad-nib stress without distorting outer bounds
    inner = superellipse(cx, cy, irx, iry, kappa=inner_kappa, tilt_deg=stress_deg)
    return diff_path(outer, inner)


def foot_serif(
    cx: float,
    y_base: float,
    stem_w: float,
    left_ext: float,
    right_ext: float,
    slab_h: float,
    bracket_h: float,
) -> pathops.Path:
    """Flat-bottomed baseline serif with concave cubic Bézier brackets into stem."""
    hw = stem_w * 0.5
    lx = cx - hw - left_ext
    rx = cx + hw + right_ext
    top_y = y_base + slab_h + bracket_h
    shelf_y = y_base + slab_h
    tip_taper = 2.0  # Subtle crisp bevel so tips don't look blocky

    p = pathops.Path()
    p.moveTo(lx, y_base)
    p.lineTo(rx, y_base)
    if right_ext > 1.0:
        p.lineTo(rx - tip_taper, shelf_y)
        p.cubicTo(
            cx + hw + right_ext * 0.30,
            shelf_y,
            cx + hw,
            y_base + slab_h + bracket_h * 0.36,
            cx + hw,
            top_y,
        )
    else:
        p.lineTo(cx + hw, top_y)

    p.lineTo(cx - hw, top_y)

    if left_ext > 1.0:
        p.cubicTo(
            cx - hw,
            y_base + slab_h + bracket_h * 0.36,
            cx - hw - left_ext * 0.30,
            shelf_y,
            lx + tip_taper,
            shelf_y,
        )
    p.close()
    return p


def cap_serif(
    cx: float,
    y_top: float,
    stem_w: float,
    left_ext: float,
    right_ext: float,
    slab_h: float,
    bracket_h: float,
) -> pathops.Path:
    """Flat-topped capital serif with downward concave cubic Bézier brackets."""
    mirrored = foot_serif(cx, 0.0, stem_w, left_ext, right_ext, slab_h, bracket_h)
    return transform_path(mirrored, xx=1.0, yy=-1.0, dy=y_top)


def arm_serif_v(
    x_tip: float,
    y_arm_edge: float,
    arm_h: float,
    ext_out: float,
    slab_w: float,
    bracket_w: float,
    point_up: bool,
    point_left: bool = False,
) -> pathops.Path:
    """Bracketed vertical beak/arm serif at the terminal of E, F, L, T, Z, C, G."""
    # Build canonical right-end arm serif at x_tip pointing up (+y) from arm top y_arm_edge
    # Arm spans [y_arm_edge - arm_h, y_arm_edge] if point_up else [y_arm_edge, y_arm_edge + arm_h]
    d_y = 1.0 if point_up else -1.0
    d_x = -1.0 if point_left else 1.0

    y_inner = y_arm_edge - d_y * arm_h
    y_peak = y_arm_edge + d_y * ext_out
    x_shelf = x_tip - d_x * slab_w
    x_root = x_tip - d_x * (slab_w + bracket_w)

    p = pathops.Path()
    p.moveTo(x_tip, y_inner)
    p.lineTo(x_tip - d_x * 4.0, y_peak)  # Slight classic sheared book-beak lean
    p.lineTo(x_shelf - d_x * 2.0, y_peak)
    p.cubicTo(
        x_shelf,
        y_arm_edge + d_y * (ext_out * 0.30),
        x_tip - d_x * (slab_w + bracket_w * 0.38),
        y_arm_edge,
        x_root,
        y_arm_edge,
    )
    p.lineTo(x_root, y_inner)
    p.close()
    return pathops.simplify(p, fix_winding=True)


def humanist_head_serif(
    cx: float,
    y_top: float,
    stem_w: float,
    ext: float,
    slab_h: float,
    drop_y: float,
    bracket_h: float,
    spur_rise: float = 7.0,
) -> pathops.Path:
    """Classic humanist book-serif sloped top-left wedge serif (b, d, h, i, j, k, l, m, n, p, r)."""
    hw = stem_w * 0.5
    rx = cx + hw
    lx = cx - hw - ext
    tip_top = y_top - drop_y
    tip_bot = tip_top - slab_h
    root_y = tip_bot - bracket_h

    p = pathops.Path()
    p.moveTo(rx, y_top + spur_rise)
    p.lineTo(rx, root_y)
    p.lineTo(cx - hw, root_y)
    p.cubicTo(
        cx - hw,
        tip_bot - bracket_h * 0.34,
        cx - hw - ext * 0.32,
        tip_bot,
        lx + 2.0,
        tip_bot,
    )
    p.lineTo(lx, tip_top)
    # Gentle slightly concave/straight pen-entry crest up to top-right stem peak
    p.cubicTo(
        cx - hw - ext * 0.35,
        tip_top + drop_y * 0.45,
        cx,
        y_top + spur_rise * 0.7,
        rx,
        y_top + spur_rise,
    )
    p.close()
    return pathops.simplify(p, fix_winding=True)


def humanist_exit_spur(
    cx: float,
    y_base: float,
    stem_w: float,
    ext: float,
    slab_h: float,
    bracket_h: float,
) -> pathops.Path:
    """Right-side baseline exit serif for Roman a, d, u (flat anchor + crisp bracket)."""
    return foot_serif(cx, y_base, stem_w, left_ext=0.0, right_ext=ext * 0.92, slab_h=slab_h, bracket_h=bracket_h)


def diagonal_limb(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    stroke_w: float,
) -> pathops.Path:
    """Diagonal bar with exact perpendicular width `stroke_w` and horizontal flush ends at y0, y1."""
    dy = y1 - y0
    dx = x1 - x0
    if abs(dy) < 1e-4:
        return hbar(x0, x1, y0, stroke_w)
    length = math.hypot(dx, dy)
    # Horizontal width needed so perpendicular thickness equals stroke_w:
    # perp_w = horiz_w * |dy| / length  =>  horiz_w = stroke_w * length / |dy|
    hw = 0.5 * stroke_w * length / abs(dy)
    return polygon([(x0 - hw, y0), (x0 + hw, y0), (x1 + hw, y1), (x1 - hw, y1)])


def diagonal_bar_butt(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    stroke_w: float,
    round_caps: bool = False,
) -> pathops.Path:
    """Diagonal bar with perpendicular butt caps (or rounded caps)."""
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    if length < 1e-4:
        return book_dot(x0, y0, stroke_w * 0.5)
    nx = -dy / length * (stroke_w * 0.5)
    ny = dx / length * (stroke_w * 0.5)
    bar = polygon([(x0 + nx, y0 + ny), (x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny)])
    if round_caps:
        c0 = book_dot(x0, y0, stroke_w * 0.5, stroke_w * 0.5)
        c1 = book_dot(x1, y1, stroke_w * 0.5, stroke_w * 0.5)
        return union_all([bar, c0, c1])
    return bar


def _eval_cubic(seg: CubicSeg, t: float) -> Point:
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = seg
    mt = 1.0 - t
    b0 = mt * mt * mt
    b1 = 3.0 * mt * mt * t
    b2 = 3.0 * mt * t * t
    b3 = t * t * t
    return (b0 * x0 + b1 * x1 + b2 * x2 + b3 * x3, b0 * y0 + b1 * y1 + b2 * y2 + b3 * y3)


def _eval_cubic_deriv(seg: CubicSeg, t: float) -> Point:
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = seg
    mt = 1.0 - t
    d0 = 3.0 * mt * mt
    d1 = 6.0 * mt * t
    d2 = 3.0 * t * t
    return (
        d0 * (x1 - x0) + d1 * (x2 - x1) + d2 * (x3 - x2),
        d0 * (y1 - y0) + d1 * (y2 - y1) + d2 * (y3 - y2),
    )


def _fit_hermite_cubic(p0: Point, u0: Point, pm: Point, p1: Point, u1: Point) -> CubicSeg:
    """Fit a cubic Bézier interpolating endpoints p0, p1 with unit tangents u0, u1 and midpoint pm."""
    chord = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    default_a = chord / 3.0
    if chord < 1e-4:
        return (p0, p0, p1, p1)

    # Solve 3/8 * (a0 * u0 - a1 * u1) = pm - 0.5 * (p0 + p1)
    rx = (pm[0] - 0.5 * (p0[0] + p1[0])) * (8.0 / 3.0)
    ry = (pm[1] - 0.5 * (p0[1] + p1[1])) * (8.0 / 3.0)
    det = -u0[0] * u1[1] + u0[1] * u1[0]  # det([u0, -u1])

    if abs(det) > 1e-3:
        a0 = (-rx * u1[1] + ry * u1[0]) / det
        a1 = (u0[0] * ry - u0[1] * rx) / det
        if 0.05 * chord <= a0 <= 0.85 * chord and 0.05 * chord <= a1 <= 0.85 * chord:
            c0 = (p0[0] + a0 * u0[0], p0[1] + a0 * u0[1])
            c1 = (p1[0] - a1 * u1[0], p1[1] - a1 * u1[1])
            return (p0, c0, c1, p1)

    c0 = (p0[0] + default_a * u0[0], p0[1] + default_a * u0[1])
    c1 = (p1[0] - default_a * u1[0], p1[1] - default_a * u1[1])
    return (p0, c0, c1, p1)


def modulated_stroke(
    segments: list[CubicSeg],
    w_v: float,
    w_h: float,
    stress_deg: float = 8.5,
    weight_fn: Callable[[float], float] | None = None,
    subdivs_per_seg: int = 4,
    cap_start: str = "butt",
    cap_end: str = "butt",
    shear_start_deg: float | None = None,
    shear_end_deg: float | None = None,
) -> pathops.Path:
    """Synthesize a smooth calligraphic broad-nib stroke ribbon as true cubic Bézier curves.

    Uses the analytical dual support function of an elliptical nib tilted by `stress_deg`,
    fitting exact Hermite cubic Béziers across each sub-arc so curves stay razor-clean.
    """
    if not segments:
        return pathops.Path()

    alpha = math.radians(stress_deg)
    n_seg = len(segments)
    total_steps = n_seg * subdivs_per_seg

    def offset_state(global_step: float, side: float) -> Point:
        # Map global_step in [0, total_steps] -> (seg_idx, local_t)
        clamped = max(0.0, min(float(total_steps), global_step))
        idx = min(n_seg - 1, int(clamped // subdivs_per_seg))
        local_t = (clamped - idx * subdivs_per_seg) / subdivs_per_seg
        local_t = max(0.0, min(1.0, local_t))
        s_norm = clamped / total_steps

        px, py = _eval_cubic(segments[idx], local_t)
        dx, dy = _eval_cubic_deriv(segments[idx], local_t)
        dlen = math.hypot(dx, dy)
        if dlen < 1e-6:
            eps = 1e-3 if local_t < 0.5 else -1e-3
            dx, dy = _eval_cubic_deriv(segments[idx], max(0.0, min(1.0, local_t + eps)))
            dlen = max(1e-6, math.hypot(dx, dy))

        theta = math.atan2(dy, dx)
        # Dual elliptical nib width at tangent angle theta
        rel = theta - alpha
        w = math.hypot(w_v * math.sin(rel), w_h * math.cos(rel))
        if weight_fn is not None:
            w *= weight_fn(s_norm)

        nx = -dy / dlen
        ny = dx / dlen
        return (px + side * 0.5 * w * nx, py + side * 0.5 * w * ny)

    def offset_tangent(global_step: float, side: float) -> Point:
        eps = 1e-3
        a = max(0.0, global_step - eps)
        b = min(float(total_steps), global_step + eps)
        pa = offset_state(a, side)
        pb = offset_state(b, side)
        ux, uy = pb[0] - pa[0], pb[1] - pa[1]
        ulen = max(1e-8, math.hypot(ux, uy))
        return (ux / ulen, uy / ulen)

    left_cubics: list[CubicSeg] = []
    right_cubics: list[CubicSeg] = []

    for i in range(total_steps):
        s0 = float(i)
        sm = i + 0.5
        s1 = float(i + 1)

        lp0 = offset_state(s0, +1.0)
        lpm = offset_state(sm, +1.0)
        lp1 = offset_state(s1, +1.0)
        lu0 = offset_tangent(s0, +1.0)
        lu1 = offset_tangent(s1, +1.0)
        left_cubics.append(_fit_hermite_cubic(lp0, lu0, lpm, lp1, lu1))

        # Right edge runs backwards from s1 -> s0
        rp0 = offset_state(s1, -1.0)
        rpm = offset_state(sm, -1.0)
        rp1 = offset_state(s0, -1.0)
        ru0 = offset_tangent(s1, -1.0)
        ru1 = offset_tangent(s0, -1.0)
        ru0 = (-ru0[0], -ru0[1])
        ru1 = (-ru1[0], -ru1[1])
        right_cubics.append(_fit_hermite_cubic(rp0, ru0, rpm, rp1, ru1))

    right_cubics.reverse()

    p = pathops.Path()
    start_pt = left_cubics[0][0]
    p.moveTo(*start_pt)
    for seg in left_cubics:
        p.cubicTo(seg[1][0], seg[1][1], seg[2][0], seg[2][1], seg[3][0], seg[3][1])

    end_l = left_cubics[-1][3]
    start_r = right_cubics[0][0]
    p.lineTo(*start_r)

    for seg in right_cubics:
        p.cubicTo(seg[1][0], seg[1][1], seg[2][0], seg[2][1], seg[3][0], seg[3][1])
    p.close()

    res = pathops.simplify(p, fix_winding=True)

    extras: list[pathops.Path] = []
    if cap_start == "round":
        c0 = _eval_cubic(segments[0], 0.0)
        r0 = 0.5 * math.hypot(end_l[0] - start_r[0], end_l[1] - start_r[1])
        w0 = math.hypot(
            left_cubics[0][0][0] - right_cubics[-1][3][0],
            left_cubics[0][0][1] - right_cubics[-1][3][1],
        )
        extras.append(book_dot(c0[0], c0[1], w0 * 0.5, w0 * 0.5))
    elif cap_start == "lobe":
        c0 = _eval_cubic(segments[0], 0.0)
        w0 = math.hypot(
            left_cubics[0][0][0] - right_cubics[-1][3][0],
            left_cubics[0][0][1] - right_cubics[-1][3][1],
        )
        extras.append(book_dot(c0[0], c0[1], w0 * 0.60, w0 * 0.56))

    if cap_end == "round":
        c1 = _eval_cubic(segments[-1], 1.0)
        w1 = math.hypot(end_l[0] - start_r[0], end_l[1] - start_r[1])
        extras.append(book_dot(c1[0], c1[1], w1 * 0.5, w1 * 0.5))
    elif cap_end == "lobe":
        c1 = _eval_cubic(segments[-1], 1.0)
        w1 = math.hypot(end_l[0] - start_r[0], end_l[1] - start_r[1])
        extras.append(book_dot(c1[0], c1[1], w1 * 0.60, w1 * 0.56))

    if extras:
        res = union_all([res, *extras])

    # Optional clean terminal shear cut
    if shear_start_deg is not None:
        c0 = _eval_cubic(segments[0], 0.0)
        dx, dy = _eval_cubic_deriv(segments[0], 0.0)
        res = _clip_halfplane(res, c0, math.radians(shear_start_deg), keep_dir=(dx, dy))
    if shear_end_deg is not None:
        c1 = _eval_cubic(segments[-1], 1.0)
        dx, dy = _eval_cubic_deriv(segments[-1], 1.0)
        res = _clip_halfplane(res, c1, math.radians(shear_end_deg), keep_dir=(-dx, -dy))

    return res


def _clip_halfplane(
    path: pathops.Path,
    origin: Point,
    cut_angle_rad: float,
    keep_dir: Point,
) -> pathops.Path:
    """Keep the side of `path` passing through `origin` along `cut_angle_rad` aligned with `keep_dir`."""
    ux, uy = math.cos(cut_angle_rad), math.sin(cut_angle_rad)
    nx, ny = -uy, ux
    if nx * keep_dir[0] + ny * keep_dir[1] < 0:
        nx, ny = -nx, -ny
    R = 2500.0
    a = (origin[0] - R * ux, origin[1] - R * uy)
    b = (origin[0] + R * ux, origin[1] + R * uy)
    c = (b[0] + R * nx, b[1] + R * ny)
    d = (a[0] + R * nx, a[1] + R * ny)
    return intersect_path(path, polygon([a, b, c, d]))


def terminal_beak(
    x: float,
    y: float,
    dir_deg: float,
    rx: float,
    ry: float,
) -> pathops.Path:
    """Warm editorial teardrop/lobe terminal for open apertures (c, f, r, a, s, J, 2, 3, 6, 9)."""
    d = superellipse(x, y, rx, ry, kappa=0.59)
    return rotate_about(d, dir_deg, x, y)


def vertex_ink_trap(
    cx: float,
    y_tip: float,
    y_mouth: float,
    tip_hw: float = 3.5,
    mouth_hw: float = 20.0,
) -> pathops.Path:
    """Analytical E-Ink vertex ink-trap wedge subtracted from acute V / inverted-V joins.

    Prevents electrophoretic carbon microcapsule haloing from bridging narrow diagonal troughs
    (w, W, v, V, M, A) while preserving a solid flat outer apex/base bridge.
    """
    return polygon([
        (cx - tip_hw, y_tip),
        (cx + tip_hw, y_tip),
        (cx + mouth_hw, y_mouth),
        (cx - mouth_hw, y_mouth),
    ])


def cursive_entry_hook(cx: float, y_top: float, stem_w: float, h_w: float, ext: float = 68.0) -> pathops.Path:
    """Flowing humanist italic entry pot-hook leading up into top of a stem."""
    x0 = cx - ext
    y0 = y_top - 78.0
    seg: CubicSeg = (
        (x0, y0),
        (x0 + ext * 0.30, y_top + 10.0),
        (cx - stem_w * 0.18, y_top + 12.0),
        (cx, y_top - 30.0),
    )
    return modulated_stroke([seg], w_v=stem_w * 0.86, w_h=h_w * 0.88, stress_deg=12.0, cap_start="round")


def cursive_exit_hook(cx: float, y_base: float, stem_w: float, h_w: float, ext: float = 74.0) -> pathops.Path:
    """Flowing humanist italic exit pot-hook sweeping up-right from bottom of a stem."""
    x1 = cx + ext
    y1 = y_base + 78.0
    seg: CubicSeg = (
        (cx, y_base + 105.0),
        (cx, y_base - 8.0),
        (cx + ext * 0.48, y_base - 10.0),
        (x1, y1),
    )
    return modulated_stroke([seg], w_v=stem_w * 0.90, w_h=h_w * 0.86, stress_deg=12.0, cap_end="round")


def draw_path_to_pen(path: pathops.Path, pen) -> None:
    """Replay a `pathops.Path` onto a FontTools pen with canonical PostScript winding (CCW outer, CW hole).

    `pathops.simplify(..., fix_winding=True)` deterministically emits CCW (+area) outer contours
    and CW (-area) inner holes in Y-up font coordinates. For TrueType output, wrap `TTGlyphPen`
    with `Cu2QuPen(..., reverse_direction=True)` so TrueType receives CW outer / CCW inner.
    """
    clean = pathops.simplify(path, fix_winding=True)
    contours = _extract_contours(clean)
    if not contours:
        return

    for segs in contours:
        if not segs:
            continue
        start = _r(segs[0][1][0])
        pen.moveTo(start)
        for kind, pts in segs:
            if kind == "line":
                p1 = _r(pts[1])
                if p1 != _r(pts[0]):
                    pen.lineTo(p1)
            elif kind == "cubic":
                pen.curveTo(_r(pts[1]), _r(pts[2]), _r(pts[3]))
            elif kind == "quad":
                # Elevate quadratic to exact cubic so downstream CFF/Cu2Qu sees uniform cubics
                q0, q1, q2 = pts
                c1 = (q0[0] + (2.0 / 3.0) * (q1[0] - q0[0]), q0[1] + (2.0 / 3.0) * (q1[1] - q0[1]))
                c2 = (q2[0] + (2.0 / 3.0) * (q1[0] - q2[0]), q2[1] + (2.0 / 3.0) * (q1[1] - q2[1]))
                pen.curveTo(_r(c1), _r(c2), _r(q2))
        pen.closePath()


def _r(pt: Point) -> tuple[int, int]:
    return (int(round(pt[0])), int(round(pt[1])))


def _extract_contours(path: pathops.Path) -> list[list[tuple[str, tuple[Point, ...]]]]:
    contours: list[list[tuple[str, tuple[Point, ...]]]] = []
    curr: list[tuple[str, tuple[Point, ...]]] = []
    start_pt: Point = (0.0, 0.0)
    cur_pt: Point = (0.0, 0.0)

    for verb, pts in path:
        if verb == pathops.PathVerb.MOVE:
            if curr:
                contours.append(curr)
                curr = []
            start_pt = pts[0]
            cur_pt = pts[0]
        elif verb == pathops.PathVerb.LINE:
            if math.hypot(pts[0][0] - cur_pt[0], pts[0][1] - cur_pt[1]) > 0.25:
                curr.append(("line", (cur_pt, pts[0])))
                cur_pt = pts[0]
        elif verb == pathops.PathVerb.QUAD:
            curr.append(("quad", (cur_pt, pts[0], pts[1])))
            cur_pt = pts[1]
        elif verb == pathops.PathVerb.CUBIC:
            curr.append(("cubic", (cur_pt, pts[0], pts[1], pts[2])))
            cur_pt = pts[2]
        elif verb == pathops.PathVerb.CLOSE:
            if math.hypot(start_pt[0] - cur_pt[0], start_pt[1] - cur_pt[1]) > 0.25:
                curr.append(("line", (cur_pt, start_pt)))
            if curr:
                contours.append(curr)
                curr = []
            cur_pt = start_pt
    if curr:
        contours.append(curr)
    return contours


def _contour_signed_area(segs: list[tuple[str, tuple[Point, ...]]]) -> float:
    pts: list[Point] = []
    for kind, spts in segs:
        if kind == "line":
            pts.append(spts[0])
        elif kind == "quad":
            q0, q1, q2 = spts
            pts.append(q0)
            pts.append((0.25 * q0[0] + 0.5 * q1[0] + 0.25 * q2[0], 0.25 * q0[1] + 0.5 * q1[1] + 0.25 * q2[1]))
        elif kind == "cubic":
            for k in range(4):
                pts.append(_eval_cubic(spts, k / 4.0))  # type: ignore[arg-type]
    if len(pts) < 3:
        return 0.0
    area = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        area += x0 * y1 - x1 * y0
    return 0.5 * area


def _reverse_contour(segs: list[tuple[str, tuple[Point, ...]]]) -> list[tuple[str, tuple[Point, ...]]]:
    out: list[tuple[str, tuple[Point, ...]]] = []
    for kind, pts in reversed(segs):
        out.append((kind, tuple(reversed(pts))))
    return out
