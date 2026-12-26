"""Render 300 PPI E-Ink specimen sheets via Pango + HarfBuzz + FreeType2 + Fontconfig."""

from __future__ import annotations

import os
from pathlib import Path
import random
import subprocess
import tempfile

from PIL import Image, ImageFilter


def _make_fontconfig_xml(font_dir: Path, cache_dir: Path) -> str:
    return f"""<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
  <dir>{font_dir}</dir>
  <cachedir>{cache_dir}</cachedir>
  <match target="font">
    <edit name="antialias" mode="assign"><bool>true</bool></edit>
    <edit name="hinting" mode="assign"><bool>true</bool></edit>
    <edit name="hintstyle" mode="assign"><const>hintslight</const></edit>
    <edit name="rgba" mode="assign"><const>none</const></edit>
  </match>
</fontconfig>
"""


def _render_pango_markup(
    markup: str,
    out_png: Path,
    font_dir: Path,
    dpi: int = 300,
    bg: str = "#F3EFE6",
    fg: str = "#1B1B19",
    margin: int = 48,
) -> None:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        fc_xml = Path(td) / "fonts.conf"
        fc_xml.write_text(_make_fontconfig_xml(font_dir, Path(td) / "fccache"), encoding="utf-8")
        txt_file = Path(td) / "specimen.pango"
        txt_file.write_text(markup, encoding="utf-8")

        env = dict(os.environ)
        env["FONTCONFIG_FILE"] = str(fc_xml)
        env["PANGOCAIRO_BACKEND"] = "fc"

        subprocess.run(
            [
                "pango-view",
                "-q",
                "--markup",
                f"--dpi={dpi}",
                f"--margin={margin}",
                f"--background={bg}",
                f"--foreground={fg}",
                "--hinting=slight",
                "--antialias=gray",
                f"--output={out_png}",
                str(txt_file),
            ],
            env=env,
            check=True,
        )


def _apply_carta_eink_physics(png_path: Path) -> None:
    """Simulate a 300 PPI Carta 1200 electrophoretic E-Ink panel (16 gray levels + warm matte paper)."""
    img = Image.open(png_path).convert("L")
    w, h = img.size
    # Quantize gently toward 16-level E-Ink waveform grayscale with slight electrophoretic ink spread
    soft = img.filter(ImageFilter.GaussianBlur(radius=0.22))
    rng = random.Random(42)

    out = Image.new("RGB", (w, h))
    src_px = soft.load()
    dst_px = out.load()

    # Warm natural Carta matte substrate (#F2EFE8) -> deep carbon pigment (#1C1C1A)
    bg_r, bg_g, bg_b = 242, 239, 232
    fg_r, fg_g, fg_b = 26, 26, 24

    for y in range(h):
        for x in range(w):
            v = src_px[x, y] / 255.0
            # 16-level E-Ink reflectance quantization + subtle matte capsule micro-texture
            q = round(v * 15.0) / 15.0
            grain = (rng.random() - 0.5) * 0.022
            t = max(0.0, min(1.0, q + grain))
            r = int(round(fg_r + t * (bg_r - fg_r)))
            g = int(round(fg_g + t * (bg_g - fg_g)))
            b = int(round(fg_b + t * (bg_b - fg_b)))
            dst_px[x, y] = (r, g, b)

    out.save(png_path)


def render_all_specimens(root_dir: Path | None = None) -> list[Path]:
    if root_dir is None:
        root_dir = Path(__file__).resolve().parents[2]
    otf_dir = root_dir / "dist" / "otf"
    ttf_dir = root_dir / "dist" / "ttf"
    spec_dir = root_dir / "specimens"

    # 1. Master Alphabet & Disambiguation Sheet
    alpha_markup = """<span font_desc="Deckle Mono Bold 15">DECKLE MONO — HUMANIST BOOK-SERIF MONOSPACE FOR E-INK (300 PPI)</span>
<span font_desc="Deckle Mono Italic 9.5" foreground="#4A4843">Original parametric cubic-Bézier family · Zero borrowed outlines · Strict 600 UPM fixed pitch</span>

<span font_desc="Deckle Mono 13.5">ABCDEFGHIJKLMNOPQRSTUVWXYZ  ÆŒØÐÞ
abcdefghijklmnopqrstuvwxyz  ßæøðþƒıł
0123456789  <span font_features="zero=1">0123456789</span> (zero/ss01)   g vs <span font_features="ss02=1">g</span> (ss02)</span>

<span font_desc="Deckle Mono Medium 12.5">Medium 500:       The quick brown fox jumped over 13 lazy dogs; [0OQo 1lI|!]</span>
<span font_desc="Deckle Mono Bold 12.5">Bold 700:         The quick brown fox jumped over 13 lazy dogs; -&gt; Result&lt;W&gt;</span>
<span font_desc="Deckle Mono Italic 12.5">Italic 400i:      The quick brown fox jumped over 13 lazy dogs;  f a e g k w x y</span>
<span font_desc="Deckle Mono Medium Italic 12.5">Medium Ital 500i: The quick brown fox jumped over 13 lazy dogs;  /* unlit E-Ink */</span>
<span font_desc="Deckle Mono Bold Italic 12.5">Bold Italic 700i: The quick brown fox jumped over 13 lazy dogs;  /* open-arm 'k' */</span>

<span font_desc="Deckle Mono 11.5">Disambiguation:  0OQo0O   1lI|!1lI   ({[&lt;&gt;]})   '`"‘’“”   .,:;!?‽   @$&amp;%#*~^_
Accented Latin:  ÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝ  àáâãäåçèéêëìíîïñòóôõöùúûüýÿ  ČčŘřŠšŽžŁłŐőŰű</span>"""

    p1 = spec_dir / "specimen_alphabet.png"
    _render_pango_markup(alpha_markup, p1, otf_dir, dpi=220)

    # 2. Ligatures, Printable Symbols, Math, Greek & Seamless TUI Box-Drawing
    sym_markup = """<span font_desc="Deckle Mono Bold 13.5">CONTEXTUAL CODING LIGATURES (calt) &amp; FULL PRINTABLE SYMBOL COVERAGE</span>

<span font_desc="Deckle Mono 12">Arrows &amp; Pipes:   -&gt;  &lt;-  --&gt;  &lt;--  &lt;-&gt;  =&gt;  ==&gt;  &lt;==  &lt;=&gt;  |&gt;  &lt;|  &lt;|&gt;
Comparisons:      ==  ===  !=  !==  &lt;=  &gt;=  &lt;&gt;  ~=  =~  &lt;&lt;  &gt;&gt;  &lt;&lt;=  &gt;&gt;=
Scope &amp; Syntax:   ::  :::  :=  ++  --  ||  ...  ??  #[  //  ///  /*  */
Run Guards:       ====  ----  ////  &lt;---&gt;  (4+ operator runs stay cleanly un-fractured)</span>

<span font_desc="Deckle Mono 11.5">ASCII Printable:  ! " # $ % &amp; ' ( ) * + , - . / : ; &lt; = &gt; ? @ [ \\ ] ^ _ ` { | } ~
Editorial/Curr:   ¡ ¿ § ¶ † ‡ • ‣ … ‰ ※ ′ ″ ‹ › « » © ® ™ ° ¢ £ ¤ ¥ € ₹ ₽ ₿ ¼ ½ ¾ ¹ ² ³
Greek &amp; Science:  α β γ δ ε θ λ µ π ρ σ τ φ ω   Δ Θ Λ Π Σ Φ Ω Ω
Math &amp; Logic:     ∀ ∂ ∃ ∅ ∆ ∇ ∈ ∉ ∏ ∑ − ∓ √ ∞ ∠ ∧ ∨ ¬ ∩ ∪ ∫ ≈ ≠ ≡ ≤ ≥ ⊂ ⊃ ⊆ ⊇ ⊕ ⊗ ⊥ ⋅ ⌈ ⌉ ⌊ ⌋ ⟨ ⟩
Sets &amp; Indices:   ℂ ℕ ℙ ℚ ℝ ℤ   x⁰ + x¹ + x² + x³ + x⁴ + xⁿ   F₂⁶⁴  a₀, a₁, a₂, a₃, a₄
Unicode Arrows:   ← ↑ → ↓ ↔ ↕ ↖ ↗ ↘ ↙ ↵ ⇐ ⇑ ⇒ ⇓ ⇔ ↦ ⏎ ␣ ⌘ ⌥ ⇧ ⚠ ★ ☆ ✓ ✔ ✕ ■ □ ▲ ▶ ▼ ◀ ◆ ◇ ○ ● ◎</span>

<span font_desc="Deckle Mono 11">╭──────────────────────┬───────────────────────────╮  ╔══════════════════╦════════════╗
│ E-Ink TUI Telemetry  │ Sparkline: ▁▂▃▄▅▆▇█▆▄▂▁   │  ║ Buffer: deckle.rs║ UTF-8  ✓   ║
├──────────────────────┼───────────────────────────┤  ╠══════════════════╬════════════╣
│ Contrast  ████████░░ │ Shades:    ░░░▒▒▒▓▓▓███   │  ║ Cols: 80 fixed   ║ 0.00ms ↵   ║
╰──────────────────────┴───────────────────────────╯  ╚══════════════════╩════════════╝</span>"""

    p2 = spec_dir / "specimen_ligatures_symbols.png"
    _render_pango_markup(sym_markup, p2, otf_dir, dpi=220)

    # 3. Simulated 300 PPI Carta 1200 E-Ink Code Reader View (tested against TTF build!)
    code_markup = """<span font_desc="Deckle Mono Bold 10.5" foreground="#33322E">╭─ chapter_iv/reconcile.rs ─────────────────────────────────────── 300 PPI Carta E-Ink ─╮</span>
<span font_desc="Deckle Mono Medium Italic 10.5" foreground="#4C4A44">/// Reconciles algebraic F₂⁶⁴ peelable sketches across an offline sneakernet quire.
/// Set in Medium Italic (500i) — stays crisp above the #77 L*50 Carta dither knee.</span>
<span font_desc="Deckle Mono 10.5"><span font_desc="Deckle Mono Bold 10.5">#[derive(Clone, Debug, PartialEq, Eq)]</span>
<span font_desc="Deckle Mono Bold 10.5">pub struct</span> SketchCell&lt;<span font_desc="Deckle Mono Italic 10.5">'a</span>&gt; {
    <span font_desc="Deckle Mono Bold 10.5">pub</span> count:   i64,
    <span font_desc="Deckle Mono Bold 10.5">pub</span> xor_id:  u64,        <span font_desc="Deckle Mono Italic 10.5" foreground="#52504A">// 0x00FF_1lI| != 0xO0O0</span>
    <span font_desc="Deckle Mono Bold 10.5">pub</span> label:   &amp;<span font_desc="Deckle Mono Italic 10.5">'a</span> str,
}

<span font_desc="Deckle Mono Bold 10.5">pub fn</span> peel_frontier(cells: &amp;[SketchCell&lt;<span font_desc="Deckle Mono Italic 10.5">'_</span>&gt;], limit: usize) -&gt; Option&lt;Vec&lt;u64&gt;&gt; {
    <span font_desc="Deckle Mono Bold 10.5">if</span> cells.is_empty() || limit == 0 {
        <span font_desc="Deckle Mono Bold 10.5">return</span> None;
    }
    <span font_desc="Deckle Mono Bold 10.5">let</span> threshold := (limit &lt;&lt; 1) + 1;
    <span font_desc="Deckle Mono Bold 10.5">let</span> pure: Vec&lt;u64&gt; = cells
        .iter()
        .filter(|c| c.count == 1 || c.count == -1)
        .filter(|c| c.xor_id != 0 &amp;&amp; (c.xor_id as usize) &lt;= threshold)
        .map(|c| c.xor_id)
        .collect();

    <span font_desc="Deckle Mono Bold 10.5">match</span> pure.len() {
        0 =&gt; None,
        n <span font_desc="Deckle Mono Bold 10.5">if</span> n &gt;= 1 =&gt; Some(pure),
        _ =&gt; unreachable!(<span font_desc="Deckle Mono Italic 10.5">"invariant: ∀ n ∈ ℕ, n &gt;= 0"</span>),
    }
}</span>
<span font_desc="Deckle Mono Medium 9.5" foreground="#3A3834">╰─ Medium (500) Status:  λ = 0.68 contrast · x-height 51.8% · 12pt/10pt crisp ── pg. 42 ─╯</span>"""

    p3 = spec_dir / "specimen_eink_code.png"
    _render_pango_markup(code_markup, p3, ttf_dir, dpi=300, bg="#F2EFE8", fg="#1C1C1A", margin=56)
    _apply_carta_eink_physics(p3)

    return [p1, p2, p3]


if __name__ == "__main__":
    for p in render_all_specimens():
        print("Rendered:", p)
