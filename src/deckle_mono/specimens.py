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
Scope &amp; Syntax:   ::  :::  :=  ..  ..=  ...  ++  --  ||  ??  #[  //  ///  /*  */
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
    code_markup = """<span font_desc="Deckle Mono Bold 10.5" foreground="#33322E">╭─ crates/mycelium-wire/src/envelope.rs ────────────────────────── 300 PPI Carta E-Ink ─╮</span>
<span font_desc="Deckle Mono Medium Italic 10.5" foreground="#4C4A44">/// Peek the 4-bit AmneziaWG message tag in O(1) time with a single-byte XOF read.
/// v1.2: calmer inline ALL_CAPS, W ink-traps, .. / ..= ranges, XOR ^, 6/8/9 gutter.</span>
<span font_desc="Deckle Mono 10.5"><span font_desc="Deckle Mono Medium Italic 10.5">#[must_use]</span>
<span font_desc="Deckle Mono Bold 10.5">pub fn</span> seal_amnezia_wire_frame(
    696  net_key: &amp;[u8; 32],
    698  max_junk_prefix: u8,
    699  payload: &amp;[u8],
) -&gt; Result&lt;Vec&lt;u8&gt;, WireError&gt; {
    <span font_desc="Deckle Mono Bold 10.5">let</span> max_payload = MAX_OUTER_UDP_PAYLOAD - AMNEZIA_WIRE_MIN_OVERHEAD;
    <span font_desc="Deckle Mono Bold 10.5">let</span> junk_len = <span font_desc="Deckle Mono Bold 10.5">if</span> clamped == 0 { 0u8 } <span font_desc="Deckle Mono Bold 10.5">else</span> { rng.random_range(0..=clamped) };
    <span font_desc="Deckle Mono Bold 10.5">let</span> salt: [u8; AMNEZIA_WIRE_SALT_BYTES] = pkt[..AMNEZIA_WIRE_SALT_BYTES].try_into()?;
    out.push(packed_hdr ^ hdr_mask[0]);
    rng.fill_bytes(&amp;<span font_desc="Deckle Mono Bold 10.5">mut</span> out[start..]);
    debug_assert!(total_len &lt;= MAX_OUTER_UDP_PAYLOAD);

    <span font_desc="Deckle Mono Bold 10.5">match</span> pure.len() {
        0 =&gt; Err(WireError::FrameTooLarge { len: payload.len(), max: max_payload }),
        n <span font_desc="Deckle Mono Bold 10.5">if</span> n &gt;= 1 =&gt; Ok(out),
        _ =&gt; unreachable!(<span font_desc="Deckle Mono Medium Italic 10.5">"invariant: ∀ n ∈ ℕ, F₂⁶⁴ &gt;= 0"</span>),
    }
}</span>
<span font_desc="Deckle Mono Medium 9.5" foreground="#3A3834">╰─ Deckle Mono v1.2.0 · 40 calt ligatures · 668/670 inline caps · 6896 698 ── pg. 42 ─╯</span>"""

    p3 = spec_dir / "specimen_eink_code.png"
    _render_pango_markup(code_markup, p3, ttf_dir, dpi=300, bg="#F2EFE8", fg="#1C1C1A", margin=56)
    _apply_carta_eink_physics(p3)

    return [p1, p2, p3]


if __name__ == "__main__":
    for p in render_all_specimens():
        print("Rendered:", p)
