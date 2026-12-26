"""Parametric typographic constants and style masters for Deckle Mono.

Engineered specifically for 300 PPI electrophoretic E-Ink panels (Carta / Kaleido):
- 1000 UPM grid, strict 600 UPM fixed advance width across every glyph.
- Tall x-height (518 UPM) and open apertures to prevent pigment bleed in counters.
- Restrained humanist stroke contrast (~0.68 thin/thick ratio) so horizontal hairlines
  never wash out or fracture under 16-level grayscale / 1-bit E-Ink waveform updates.
"""

from __future__ import annotations

from dataclasses import dataclass


UPM: int = 1000
ADVANCE: int = 600
CENTER_X: float = 300.0

# Vertical metrics (1000 UPM)
BASELINE: float = 0.0
X_HEIGHT: float = 518.0
CAP_HEIGHT: float = 670.0       # Calmer Bringhurst inline book capitals so ALL_CAPS never shout
ASCENDER: float = 746.0
DESCENDER: float = -214.0
FIG_HEIGHT: float = 666.0       # Lining code numerals matched harmoniously to inline capitals
MATH_AXIS: float = 266.0        # Optical center for + - = < > * ~ ->
PAREN_TOP: float = 748.0
PAREN_BOT: float = -196.0
ACCENT_GAP: float = 48.0

# Font-wide line metrics (generous editorial leading for long-form code reading)
TYPO_ASCENDER: int = 795
TYPO_DESCENDER: int = -235
TYPO_LINE_GAP: int = 80         # Natural line height = 1110 UPM (1.11 em)
WIN_ASCENT: int = 860
WIN_DESCENT: int = 260


@dataclass(frozen=True)
class StyleParams:
    """Parametric master specification for one font style in the Deckle Mono family."""

    family_name: str
    style_name: str
    ps_suffix: str
    us_weight_class: int
    is_bold: bool
    is_italic: bool

    # Primary stroke weights
    stem_v: float               # Main vertical stem thickness
    stem_h: float               # Main horizontal / arch thin stroke thickness
    bowl_v: float               # Optical vertical max thickness of round bowls (+4-5%)
    diag_thick: float           # Primary down-right diagonal (A, V, W, X, K, N, M)
    diag_thin: float            # Secondary up-right diagonal

    # Serif geometry (stout, flat-bottomed, softly bracketed for E-Ink stability)
    serif_ext: float            # Horizontal projection past stem edge
    serif_slab: float           # Vertical flat-tip thickness of serif foot/cap
    serif_bracket: float        # Vertical height of concave cubic bracket fillet
    head_ext: float             # Lowercase humanist sloped head-serif extension
    head_drop: float            # Sloped wedge drop on lowercase head-serif

    # Optical & italic parameters
    overshoot: float            # Round curve excursion past flat alignment zones
    slope_deg: float            # Italic calligraphic slant angle (0.0 for Roman)
    stress_deg: float           # Humanist broad-nib axis tilt (~8.5 deg)
    dot_radius: float           # Punctuation / i-dot / 0-dot base radius
    code_stroke: float          # Monoline-modulated stroke for operators & box drawing

    @property
    def full_name(self) -> str:
        if self.style_name == "Regular":
            return self.family_name
        return f"{self.family_name} {self.style_name}"

    @property
    def ps_name(self) -> str:
        clean_family = self.family_name.replace(" ", "")
        return f"{clean_family}-{self.ps_suffix}"


FAMILY_NAME = "Deckle Mono"

STYLES: tuple[StyleParams, ...] = (
    StyleParams(
        family_name=FAMILY_NAME,
        style_name="Regular",
        ps_suffix="Regular",
        us_weight_class=400,
        is_bold=False,
        is_italic=False,
        stem_v=88.0,
        stem_h=60.0,
        bowl_v=93.0,
        diag_thick=84.0,
        diag_thin=64.0,
        serif_ext=54.0,
        serif_slab=42.0,
        serif_bracket=34.0,
        head_ext=52.0,
        head_drop=18.0,
        overshoot=13.0,
        slope_deg=0.0,
        stress_deg=8.5,
        dot_radius=56.0,
        code_stroke=68.0,
    ),
    StyleParams(
        family_name=FAMILY_NAME,
        style_name="Medium",
        ps_suffix="Medium",
        us_weight_class=500,
        is_bold=False,
        is_italic=False,
        stem_v=104.0,
        stem_h=71.0,
        bowl_v=109.0,
        diag_thick=98.0,
        diag_thin=75.0,
        serif_ext=52.0,
        serif_slab=47.0,
        serif_bracket=32.0,
        head_ext=50.0,
        head_drop=18.0,
        overshoot=13.0,
        slope_deg=0.0,
        stress_deg=8.0,
        dot_radius=61.0,
        code_stroke=78.0,
    ),
    StyleParams(
        family_name=FAMILY_NAME,
        style_name="Bold",
        ps_suffix="Bold",
        us_weight_class=700,
        is_bold=True,
        is_italic=False,
        stem_v=128.0,
        stem_h=84.0,
        bowl_v=134.0,
        diag_thick=120.0,
        diag_thin=88.0,
        serif_ext=48.0,
        serif_slab=53.0,
        serif_bracket=28.0,
        head_ext=47.0,
        head_drop=19.0,
        overshoot=14.0,
        slope_deg=0.0,
        stress_deg=7.5,
        dot_radius=68.0,
        code_stroke=94.0,
    ),
    StyleParams(
        family_name=FAMILY_NAME,
        style_name="Italic",
        ps_suffix="Italic",
        us_weight_class=400,
        is_bold=False,
        is_italic=True,
        stem_v=86.0,
        stem_h=58.0,
        bowl_v=90.0,
        diag_thick=82.0,
        diag_thin=62.0,
        serif_ext=50.0,
        serif_slab=41.0,
        serif_bracket=32.0,
        head_ext=48.0,
        head_drop=18.0,
        overshoot=13.0,
        slope_deg=9.5,
        stress_deg=11.0,
        dot_radius=55.0,
        code_stroke=66.0,
    ),
    StyleParams(
        family_name=FAMILY_NAME,
        style_name="Medium Italic",
        ps_suffix="MediumItalic",
        us_weight_class=500,
        is_bold=False,
        is_italic=True,
        stem_v=101.0,
        stem_h=68.0,
        bowl_v=106.0,
        diag_thick=95.0,
        diag_thin=72.0,
        serif_ext=48.0,
        serif_slab=46.0,
        serif_bracket=30.0,
        head_ext=46.0,
        head_drop=18.0,
        overshoot=13.0,
        slope_deg=9.5,
        stress_deg=10.5,
        dot_radius=60.0,
        code_stroke=76.0,
    ),
    StyleParams(
        family_name=FAMILY_NAME,
        style_name="Bold Italic",
        ps_suffix="BoldItalic",
        us_weight_class=700,
        is_bold=True,
        is_italic=True,
        stem_v=124.0,
        stem_h=81.0,
        bowl_v=129.0,
        diag_thick=116.0,
        diag_thin=85.0,
        serif_ext=46.0,
        serif_slab=51.0,
        serif_bracket=27.0,
        head_ext=45.0,
        head_drop=19.0,
        overshoot=14.0,
        slope_deg=9.5,
        stress_deg=10.0,
        dot_radius=67.0,
        code_stroke=91.0,
    ),
)
