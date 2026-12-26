"""Seamless multi-cell programming ligatures (`calt`) for Deckle Mono.

How Deckle Mono achieves zero-jitter monospace coding ligatures across every editor & terminal:
- Every single glyph in `hmtx` keeps `advanceWidth = 600` UPM (100% `FT_FACE_FLAG_FIXED_WIDTH`!).
- An `N`-character operator sequence (`N = 2` or `3`) substitutes via OpenType `calt`:
  - First `N - 1` slots -> `lig_spacer` (empty outline, `advanceWidth = 600`).
  - Final slot -> `<name>.liga` (`advanceWidth = 600`), whose unified boolean-unioned contour
    spans `[-(N - 1) * 600, 600]` seamlessly across all `N` cells (`1200` or `1800` UPM total)!
- Every rule includes negative lookbehind & lookahead context guards so longer operator runs
  (e.g. `----`, `====`, `<--->`, `////`) never partially fracture into mismatched fragments.
"""

from __future__ import annotations

from dataclasses import dataclass
import pathops

from .geometry import (
    CubicSeg,
    book_dot,
    diagonal_bar_butt,
    diagonal_limb,
    diff_path,
    hbar,
    modulated_stroke,
    polygon,
    rect,
    scale_about,
    slant_italic,
    translate,
    union_all,
    vstem,
)
from .params import ADVANCE, CAP_HEIGHT, FIG_HEIGHT, MATH_AXIS, PAREN_BOT, PAREN_TOP, X_HEIGHT, StyleParams


@dataclass(frozen=True)
class LigatureSpec:
    glyph_name: str
    seq: tuple[str, ...]
    # Characters that block matching when immediately preceding or following `seq`
    guard_prev: tuple[str, ...] = ()
    guard_next: tuple[str, ...] = ()


def build_coding_ligatures(s: StyleParams) -> tuple[dict[str, pathops.Path], list[LigatureSpec]]:
    """Build `lig_spacer` + all 36+ multi-cell `.liga` glyphs and ordered `calt` specs."""
    glyphs: dict[str, pathops.Path] = {
        "lig_spacer": pathops.Path(),
    }
    specs: list[LigatureSpec] = []

    def add(name: str, seq: tuple[str, ...], path_in_span: pathops.Path, guard_prev: tuple[str, ...] = (), guard_next: tuple[str, ...] = ()) -> None:
        # `path_in_span` is drawn intuitively in `[0, N * 600]`, then shifted left by `-(N - 1) * 600`
        # so when placed in the final cell after `(N - 1)` `lig_spacer` cells it occupies `[0, N * 600]`!
        n = len(seq)
        shifted = translate(path_in_span, -float((n - 1) * ADVANCE), 0.0)
        glyphs[name] = shifted
        specs.append(LigatureSpec(glyph_name=name, seq=seq, guard_prev=guard_prev, guard_next=guard_next))

    ym = MATH_AXIS
    cw = s.code_stroke * 0.94

    def chev_right(x_tip: float, dy: float = 196.0, dx: float = 216.0, w: float = cw) -> pathops.Path:
        return union_all([
            diagonal_bar_butt(x_tip - dx, ym + dy, x_tip, ym, w, round_caps=True),
            diagonal_bar_butt(x_tip, ym, x_tip - dx, ym - dy, w, round_caps=True),
        ])

    def chev_left(x_tip: float, dy: float = 196.0, dx: float = 216.0, w: float = cw) -> pathops.Path:
        return union_all([
            diagonal_bar_butt(x_tip + dx, ym + dy, x_tip, ym, w, round_caps=True),
            diagonal_bar_butt(x_tip, ym, x_tip + dx, ym - dy, w, round_caps=True),
        ])

    # ========================================================================
    # 3-CHARACTER LIGATURES (Span: [0, 1800], evaluated FIRST in GSUB calt)
    # ========================================================================

    # === (triple identity equals)
    eq3 = union_all([
        hbar(110.0, 1690.0, ym + 132.0, cw * 0.90),
        hbar(110.0, 1690.0, ym, cw * 0.90),
        hbar(110.0, 1690.0, ym - 132.0, cw * 0.90),
    ])
    add("equal_equal_equal.liga", ("equal", "equal", "equal"), eq3, ("equal", "exclam", "less", "greater"), ("equal", "greater"))

    # !== (strict inequality)
    neq3 = union_all([
        hbar(110.0, 1690.0, ym + 132.0, cw * 0.90),
        hbar(110.0, 1690.0, ym, cw * 0.90),
        hbar(110.0, 1690.0, ym - 132.0, cw * 0.90),
        diagonal_limb(1080.0, ym + 296.0, 720.0, ym - 296.0, cw * 0.96),
    ])
    add("exclam_equal_equal.liga", ("exclam", "equal", "equal"), neq3, ("exclam",), ("equal",))

    # --> (long right arrow) & <-- (long left arrow) & <-> (bidirectional arrow)
    add(
        "hyphen_hyphen_greater.liga",
        ("hyphen", "hyphen", "greater"),
        union_all([hbar(108.0, 1648.0, ym, cw), chev_right(1686.0)]),
        ("hyphen", "less"),
        ("greater",),
    )
    add(
        "less_hyphen_hyphen.liga",
        ("less", "hyphen", "hyphen"),
        union_all([hbar(152.0, 1692.0, ym, cw), chev_left(114.0)]),
        ("less",),
        ("hyphen", "greater"),
    )
    add(
        "less_hyphen_greater.liga",
        ("less", "hyphen", "greater"),
        union_all([hbar(152.0, 1648.0, ym, cw), chev_left(114.0), chev_right(1686.0)]),
        ("less",),
        ("greater",),
    )

    # ==> (long double arrow) & <== (long left double arrow) & <=> (double iff / spaceship)
    add(
        "equal_equal_greater.liga",
        ("equal", "equal", "greater"),
        union_all([
            hbar(108.0, 1564.0, ym + 76.0, cw * 0.86),
            hbar(108.0, 1564.0, ym - 76.0, cw * 0.86),
            chev_right(1688.0, dy=208.0, dx=228.0),
        ]),
        ("equal", "less"),
        ("greater",),
    )
    add(
        "less_equal_equal.liga",
        ("less", "equal", "equal"),
        union_all([
            hbar(236.0, 1692.0, ym + 76.0, cw * 0.86),
            hbar(236.0, 1692.0, ym - 76.0, cw * 0.86),
            chev_left(112.0, dy=208.0, dx=228.0),
        ]),
        ("less",),
        ("equal", "greater"),
    )
    add(
        "less_equal_greater.liga",
        ("less", "equal", "greater"),
        union_all([
            hbar(236.0, 1564.0, ym + 76.0, cw * 0.86),
            hbar(236.0, 1564.0, ym - 76.0, cw * 0.86),
            chev_left(112.0, dy=208.0, dx=228.0),
            chev_right(1688.0, dy=208.0, dx=228.0),
        ]),
        ("less",),
        ("greater",),
    )

    # ... (harmonious editorial 3-cell spread ellipsis) & ..= (Rust inclusive range 0..=max)
    r_dot = s.dot_radius * 1.10
    yd = r_dot - 8.0
    add(
        "period_period_period.liga",
        ("period", "period", "period"),
        union_all([book_dot(360.0, yd, r_dot), book_dot(900.0, yd, r_dot), book_dot(1440.0, yd, r_dot)]),
        ("period",),
        ("period",),
    )
    add(
        "period_period_equal.liga",
        ("period", "period", "equal"),
        union_all([
            book_dot(390.0, yd, r_dot * 0.98),
            book_dot(740.0, yd, r_dot * 0.98),
            hbar(960.0, 1656.0, ym + 92.0, cw * 0.94),
            hbar(960.0, 1656.0, ym - 92.0, cw * 0.94),
        ]),
        ("period",),
        ("equal", "greater"),
    )

    # ::: (triple scope colon)
    add(
        "colon_colon_colon.liga",
        ("colon", "colon", "colon"),
        union_all([
            book_dot(390.0, yd, r_dot * 0.96),
            book_dot(390.0, X_HEIGHT - r_dot + 4.0, r_dot * 0.96),
            book_dot(900.0, yd, r_dot * 0.96),
            book_dot(900.0, X_HEIGHT - r_dot + 4.0, r_dot * 0.96),
            book_dot(1410.0, yd, r_dot * 0.96),
            book_dot(1410.0, X_HEIGHT - r_dot + 4.0, r_dot * 0.96),
        ]),
        ("colon",),
        ("colon",),
    )

    # <|> (alternative / functor pipe diamond)
    add(
        "less_bar_greater.liga",
        ("less", "bar", "greater"),
        union_all([
            chev_left(140.0, dy=204.0, dx=220.0),
            vstem(900.0, PAREN_BOT + 24.0, PAREN_TOP - 24.0, cw * 0.94),
            chev_right(1660.0, dy=204.0, dx=220.0),
        ]),
    )

    # /// (doc-comment triple slash)
    yt_s, yb_s = PAREN_TOP - 16.0, PAREN_BOT + 36.0
    sl3 = union_all([
        diagonal_limb(690.0, yt_s, 354.0, yb_s, cw * 0.92),
        diagonal_limb(1068.0, yt_s, 732.0, yb_s, cw * 0.92),
        diagonal_limb(1446.0, yt_s, 1110.0, yb_s, cw * 0.92),
    ])
    if s.is_italic:
        sl3 = slant_italic(sl3, s.slope_deg * 0.35, ym)
    add("slash_slash_slash.liga", ("slash", "slash", "slash"), sl3, ("slash", "asterisk"), ("slash", "asterisk"))

    # <<= and >>= (shift-assign)
    add(
        "less_less_equal.liga",
        ("less", "less", "equal"),
        union_all([
            chev_left(124.0, dy=184.0, dx=200.0),
            chev_left(454.0, dy=184.0, dx=200.0),
            hbar(850.0, 1680.0, ym + 92.0, cw * 0.94),
            hbar(850.0, 1680.0, ym - 92.0, cw * 0.94),
        ]),
        ("less",),
        ("equal",),
    )
    add(
        "greater_greater_equal.liga",
        ("greater", "greater", "equal"),
        union_all([
            chev_right(480.0, dy=184.0, dx=200.0),
            chev_right(810.0, dy=184.0, dx=200.0),
            hbar(960.0, 1688.0, ym + 92.0, cw * 0.94),
            hbar(960.0, 1688.0, ym - 92.0, cw * 0.94),
        ]),
        ("greater",),
        ("equal",),
    )

    # ========================================================================
    # 2-CHARACTER LIGATURES (Span: [0, 1200])
    # ========================================================================

    # -> (right arrow) & <- (left arrow) — tucked outer breathing room + fuller sculpted chevron head
    add(
        "hyphen_greater.liga",
        ("hyphen", "greater"),
        union_all([hbar(168.0, 992.0, ym, cw), chev_right(1036.0, dy=208.0, dx=246.0)]),
        ("hyphen", "less"),
        ("greater",),
    )
    add(
        "less_hyphen.liga",
        ("less", "hyphen"),
        union_all([hbar(208.0, 1032.0, ym, cw), chev_left(164.0, dy=208.0, dx=246.0)]),
        ("less",),
        ("hyphen", "greater"),
    )

    # => (fat double arrow)
    add(
        "equal_greater.liga",
        ("equal", "greater"),
        union_all([
            hbar(160.0, 916.0, ym + 76.0, cw * 0.86),
            hbar(160.0, 916.0, ym - 76.0, cw * 0.86),
            chev_right(1042.0, dy=212.0, dx=244.0),
        ]),
        ("equal", "exclam", "less", "period"),
        ("greater",),
    )

    # <= (less-or-equal: chevron over angled/flat book bar!) & >= (greater-or-equal)
    le2 = union_all([
        diagonal_bar_butt(1040.0, ym + 240.0, 156.0, ym + 48.0, cw, round_caps=True),
        diagonal_bar_butt(156.0, ym + 48.0, 1040.0, ym - 120.0, cw, round_caps=True),
        diagonal_bar_butt(156.0, ym - 92.0, 1040.0, ym - 260.0, cw, round_caps=True),
    ])
    ge2 = scale_about(le2, -1.0, 1.0, 600.0, ym)
    add("less_equal.liga", ("less", "equal"), le2, ("less",), ("equal", "greater"))
    add("greater_equal.liga", ("greater", "equal"), ge2, ("greater", "hyphen", "equal"), ("equal",))

    # == (wide connected double equals) & != (wide not-equal) & .. (Rust/Kotlin/Swift range dots)
    eq2 = union_all([
        hbar(136.0, 1064.0, ym + 92.0, cw * 0.94),
        hbar(136.0, 1064.0, ym - 92.0, cw * 0.94),
    ])
    add("equal_equal.liga", ("equal", "equal"), eq2, ("equal", "exclam", "less", "greater", "colon", "period"), ("equal", "greater"))

    add(
        "period_period.liga",
        ("period", "period"),
        union_all([book_dot(422.0, yd, r_dot), book_dot(778.0, yd, r_dot)]),
        ("period",),
        ("period", "equal"),
    )

    neq2 = union_all([
        eq2,
        diagonal_limb(744.0, ym + 276.0, 456.0, ym - 276.0, cw * 0.96),
    ])
    add("exclam_equal.liga", ("exclam", "equal"), neq2, ("exclam",), ("equal",))

    # <> (diamond inequality / generic brackets)
    add(
        "less_greater.liga",
        ("less", "greater"),
        union_all([chev_left(148.0, dy=196.0, dx=226.0), chev_right(1052.0, dy=196.0, dx=226.0)]),
        ("less",),
        ("greater",),
    )

    # :: (scope resolution — snugly paired book colons centered at x=600!)
    add(
        "colon_colon.liga",
        ("colon", "colon"),
        union_all([
            book_dot(414.0, yd, r_dot * 0.98),
            book_dot(414.0, X_HEIGHT - r_dot + 4.0, r_dot * 0.98),
            book_dot(786.0, yd, r_dot * 0.98),
            book_dot(786.0, X_HEIGHT - r_dot + 4.0, r_dot * 0.98),
        ]),
        ("colon",),
        ("colon", "equal"),
    )

    # := (walrus / Go / Pascal assignment)
    add(
        "colon_equal.liga",
        ("colon", "equal"),
        union_all([
            book_dot(224.0, ym + 114.0, r_dot * 0.94),
            book_dot(224.0, ym - 114.0, r_dot * 0.94),
            hbar(416.0, 1086.0, ym + 92.0, cw * 0.94),
            hbar(416.0, 1086.0, ym - 92.0, cw * 0.94),
        ]),
        ("colon",),
        ("equal",),
    )

    # ++ (connected double increment) & -- (connected 2-cell coding dash)
    add(
        "plus_plus.liga",
        ("plus", "plus"),
        union_all([
            hbar(114.0, 1086.0, ym, cw * 0.94),
            vstem(356.0, ym - 196.0, ym + 196.0, cw * 0.94),
            vstem(844.0, ym - 196.0, ym + 196.0, cw * 0.94),
        ]),
        ("plus",),
        ("plus",),
    )
    add(
        "hyphen_hyphen.liga",
        ("hyphen", "hyphen"),
        hbar(108.0, 1092.0, ym, cw * 0.96),
        ("hyphen", "less"),
        ("hyphen", "greater"),
    )

    # << and >> (full-span nested chevrons across [156..1044] — crisp for both `a << 1` and `Vec<Option<T>>`!)
    add(
        "less_less.liga",
        ("less", "less"),
        union_all([chev_left(156.0, dy=188.0, dx=324.0), chev_left(588.0, dy=188.0, dx=324.0)]),
        ("less",),
        ("less", "equal"),
    )
    add(
        "greater_greater.liga",
        ("greater", "greater"),
        union_all([chev_right(612.0, dy=188.0, dx=324.0), chev_right(1044.0, dy=188.0, dx=324.0)]),
        ("greater",),
        ("greater", "equal"),
    )

    # || (parallel logic OR bars)
    add(
        "bar_bar.liga",
        ("bar", "bar"),
        union_all([
            vstem(432.0, PAREN_BOT - 12.0, PAREN_TOP + 12.0, cw * 0.94),
            vstem(768.0, PAREN_BOT - 12.0, PAREN_TOP + 12.0, cw * 0.94),
        ]),
        ("bar",),
        ("bar",),
    )

    # |> (pipe-forward hollow triangle!) & <| (pipe-backward hollow triangle!)
    tri_fwd = union_all([
        vstem(216.0, ym - 224.0, ym + 224.0, cw * 0.94),
        diagonal_bar_butt(216.0, ym + 214.0, 1036.0, ym, cw * 0.94, round_caps=True),
        diagonal_bar_butt(1036.0, ym, 216.0, ym - 214.0, cw * 0.94, round_caps=True),
    ])
    add("bar_greater.liga", ("bar", "greater"), tri_fwd, ("less", "bar"), ("greater",))
    add("less_bar.liga", ("less", "bar"), scale_about(tri_fwd, -1.0, 1.0, 600.0, ym), ("less",), ("greater", "bar"))

    # ~= and =~ (tilde-equals / regex / Lua not-equal)
    wave_seg: CubicSeg = ((118.0, ym + 62.0), (410.0, ym + 236.0), (790.0, ym - 56.0), (1082.0, ym + 118.0))
    wave_eq = union_all([
        modulated_stroke([wave_seg], w_v=cw * 0.96, w_h=cw * 0.90, stress_deg=12.0, cap_start="round", cap_end="round"),
        hbar(118.0, 1082.0, ym - 118.0, cw * 0.94),
    ])
    add("asciitilde_equal.liga", ("asciitilde", "equal"), wave_eq, (), ("equal",))
    add("equal_asciitilde.liga", ("equal", "asciitilde"), wave_eq, ("equal",), ())

    # // (clean snugly paired comment slashes), /* and */
    sl2 = union_all([
        diagonal_limb(636.0, yt_s, 300.0, yb_s, cw * 0.94),
        diagonal_limb(960.0, yt_s, 624.0, yb_s, cw * 0.94),
    ])
    if s.is_italic:
        sl2 = slant_italic(sl2, s.slope_deg * 0.35, ym)
    add("slash_slash.liga", ("slash", "slash"), sl2, ("slash", "asterisk", "colon"), ("slash",))

    from .glyphs_digits_punct import _p_asterisk, _p_bracket, _p_hash, _p_question

    ast = _p_asterisk(s)
    sl1 = diagonal_limb(526.0, yt_s, 190.0, yb_s, cw * 0.94)
    add("slash_asterisk.liga", ("slash", "asterisk"), union_all([sl1, translate(ast, 560.0, 0.0)]), ("slash",), ())
    add(
        "asterisk_slash.liga",
        ("asterisk", "slash"),
        union_all([translate(ast, 40.0, 0.0), translate(sl1, 520.0, 0.0)]),
        (),
        ("slash",),
    )

    # ?? (nullish coalescing) & #[ (Rust attribute opener — slant-matched in Italic!)
    q = _p_question(s)
    hsh = _p_hash(s)
    brk = _p_bracket(s, False)
    if s.is_italic:
        q = slant_italic(q, s.slope_deg, FIG_HEIGHT * 0.46)
        hsh = slant_italic(hsh, s.slope_deg, FIG_HEIGHT * 0.46)
        brk = slant_italic(brk, s.slope_deg * 0.75, ym)
    add("question_question.liga", ("question", "question"), union_all([translate(q, 86.0, 0.0), translate(q, 514.0, 0.0)]), ("question",), ("question",))
    add(
        "numbersign_bracketleft.liga",
        ("numbersign", "bracketleft"),
        union_all([translate(hsh, 26.0, 0.0), translate(brk, 594.0, 0.0)]),
    )

    return glyphs, specs


def generate_fea_code(specs: list[LigatureSpec]) -> str:
    """Generate Adobe FEA OpenType feature definition (`calt`, `zero`, `ss01`, `ss02`)."""
    lines: list[str] = [
        "languagesystem DFLT dflt;",
        "languagesystem latn dflt;",
        "",
        "feature zero {",
        "    sub zero by zero.slash;",
        "} zero;",
        "",
        "feature ss01 {",
        "    featureNames {",
        '        name "Slashed Zero";',
        "    };",
        "    sub zero by zero.slash;",
        "} ss01;",
        "",
        "feature ss02 {",
        "    featureNames {",
        '        name "Single-Story Lowercase g";',
        "    };",
        "    sub g by g.alt;",
        "} ss02;",
        "",
        "feature calt {",
    ]

    for idx, sp in enumerate(specs):
        lk = f"lig_{idx}"
        n = len(sp.seq)
        lines.append(f"    lookup {lk} {{")
        # Guard negative rules first (`ignore sub ...`)
        for gp in sp.guard_prev:
            first_marked = f"{sp.seq[0]}'"
            rest = " ".join(sp.seq[1:])
            lines.append(f"        ignore sub {gp} {first_marked} {rest};")
        for gn in sp.guard_next:
            first_marked = f"{sp.seq[0]}'"
            rest = " ".join(sp.seq[1:])
            lines.append(f"        ignore sub {first_marked} {rest} {gn};")
        # Also prevent matching after an already-emitted lig_spacer!
        lines.append(f"        ignore sub lig_spacer {sp.seq[0]}' {' '.join(sp.seq[1:])};")

        # Step-by-step contextual substitution keeping 1-to-1 glyph count & 600 UPM advance per slot!
        if n == 3:
            g0, g1, g2 = sp.seq
            lines.append(f"        sub {g0}' {g1} {g2} by lig_spacer;")
            lines.append(f"        sub lig_spacer {g1}' {g2} by lig_spacer;")
            lines.append(f"        sub lig_spacer lig_spacer {g2}' by {sp.glyph_name};")
        elif n == 2:
            g0, g1 = sp.seq
            lines.append(f"        sub {g0}' {g1} by lig_spacer;")
            lines.append(f"        sub lig_spacer {g1}' by {sp.glyph_name};")
        lines.append(f"    }} {lk};")

    lines.append("} calt;")
    lines.append("")
    return "\n".join(lines)
