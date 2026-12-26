# Deckle Mono

**Deckle Mono** is an original, from-scratch humanist book-serif monospace font family engineered specifically for reading and writing code on **300 PPI electrophoretic E-Ink screens** (Carta 1200/1300, Kaleido, Kindle, KOReader, Onyx Boox, Kobo, reMarkable, and Linux/macOS/Windows E-Ink monitors).

Named after the feathered *deckle edge* of handmade book paper, every contour is synthesized mathematically from original parametric cubic-Bézier calligraphic primitives and boolean path algebra—**zero borrowed curves or metrics from any proprietary typeface**, licensed cleanly under **SIL Open Font License 1.1**.

![Simulated 300 PPI Carta 1200 E-Ink Code Specimen](specimens/specimen_eink_code.png)

![Alphabet, Weights, Cursive Italic & Disambiguation](specimens/specimen_alphabet.png)

![Contextual Coding Ligatures & Printable Symbol Coverage](specimens/specimen_ligatures_symbols.png)

---

## Key Design Principles for E-Ink & Code

1. **Electrophoretic E-Ink Optical Engineering (`1000 UPM`, strict `600 UPM` advance):**
   - **Restrained Humanist Contrast (`~0.68` thin/thick ratio):** Warm book-typography modulation without fragile hairlines that fracture or wash out into gray halos under 16-level E-Ink waveform updates.
   - **Tall X-Height (`518 UPM`, `74.9%` of Cap Height) & Open Apertures:** Wide, sheared editorial beak terminals on `c, e, s, a, C, G, S, 2, 3, 5, 6, 9` prevent microcapsule pigment bleed inside enclosed counters at `9pt–12pt`.
   - **Stout, Flat-Bottomed Bracketed Serifs:** Concave cubic-Bézier fillets anchor the horizontal baseline across 80-column lines while sloped pen-crest head serifs give lowercase text genuine printed-book warmth.
   - **E-Ink Rasterizer Hinting:** `.otf` binaries ship PostScript `BlueValues` / `OtherBlues` / `StemSnap` alignment zones; `.ttf` binaries ship sub-unit quadratic splines (`max_err = 0.6 UPM`) with a symmetric grayscale + gridfit `gasp` table (`0x000F`).

2. **True Humanist Cursive Italic (Never a Slanted Oblique):**
   - Single-story cursive `a`, sweeping descender book-hook `f`, bright open-eye cursive `e`, looped cursive `k`, and curved calligraphic entry/exit pot-hooks across `i, j, l, m, n, r, u, v, w, x, y`.

3. **Zero-Ambiguity Code Disambiguation:**
   - `0` (editorial diamond-dotted default; slashed `0` via OpenType `zero` / `ss01`) vs `O` (wider tilted-axis book oval) vs `Q` (lyrical below-baseline tail).
   - `1` (angled flag nose + wide serif base) vs `l` (`746 UPM` tall ascender + sloped wedge head serif) vs `I` (`692 UPM` symmetric cross-serifed capital) vs `|` (`968 UPM` unserifed full-cell bar).

4. **40 Seamless Contextual Programming Ligatures (`calt`, enabled by default):**
   - Multi-cell negative-LSB unified contours (`lig_spacer` + `*.liga`, every glyph strictly `600 UPM` in `hmtx` so `FT_FACE_FLAG_FIXED_WIDTH` and `spacing=100` hold everywhere) with 4+ run context guards:
   - **Arrows & Pipes:** `->` `<-` `-->` `<--` `<->` `=>` `==>` `<==` `<=>` `|>` `<|` `<|>`
   - **Comparisons & Shifts:** `==` `===` `!=` `!==` `<=` `>=` `<>` `~=` `=~` `<<` `>>` `<<=` `>>=`
   - **Scope, Ranges, Operators & Comments:** `::` `:::` `:=` `..` `..=` `...` `++` `--` `||` `??` `#[` `//` `///` `/*` `*/`

5. **541 Glyphs / 493 Unicode Codepoints per Style:**
   - 100% Printable ASCII (`U+0020..U+007E`) & 100% Latin-1 Supplement (`U+00A0..U+00FF`)
   - Central European Latin Extended (`Č, Ř, Š, Ž, Ł, Ő, Ű, Œ, æ, ß, ð, þ, ƒ, ı, ...`)
   - Editorial Typography & Currency (`‘ ’ “ ” „ ‚ ‹ › « » – — … † ‡ § ¶ ‰ ※ ‽ $ ¢ £ ¤ ¥ € ₹ ₽ ₿ © ® ™`)
   - Greek, Math, Logic, Superscripts/Subscripts & Number Sets (`α..ω Δ..Ω ∀ ∂ ∃ ∅ ∆ ∇ ∈ ∉ ∏ ∑ √ ∞ ∧ ∨ ¬ ∩ ∪ ∫ ≈ ≠ ≡ ≤ ≥ ⊂ ⊃ ⊆ ⊇ ⊕ ⊗ ⊥ ⌈ ⌉ ⌊ ⌋ ⟨ ⟩ ℂ ℕ ℙ ℚ ℝ ℤ ⁰..⁹ ₀..₉`)
   - Seamless Edge-to-Edge TUI Box-Drawing, Rounded Corners, Sparklines & Shades (`─ │ ┌ ┐ └ ┘ ├ ┤ ┬ ┴ ┼ ╭ ╮ ╯ ╰ ═ ║ ╔ ╗ ╚ ╝ ╠ ╣ ╦ ╩ ╬ ▁..█ ░ ▒ ▓`)

---

## Shipped Binaries (`dist/` — 6 Styles × 2 Formats = 12 Fonts)

| Style | Weight | OTF (PostScript CFF) | TTF (TrueType `glyf`) | Best For |
| :--- | :---: | :--- | :--- | :--- |
| **Regular** | `400` | `dist/otf/DeckleMono-Regular.otf` | `dist/ttf/DeckleMono-Regular.ttf` | Daylight / frontlit 300 PPI E-Ink reading |
| **Medium** | `500` | `dist/otf/DeckleMono-Medium.otf` | `dist/ttf/DeckleMono-Medium.ttf` | Unlit ambient E-Ink / higher pigment density |
| **Bold** | `700` | `dist/otf/DeckleMono-Bold.otf` | `dist/ttf/DeckleMono-Bold.ttf` | Syntax keywords & headings |
| **Italic** | `400i` | `dist/otf/DeckleMono-Italic.otf` | `dist/ttf/DeckleMono-Italic.ttf` | Cursive comments & types paired with Regular |
| **Medium Italic** | `500i` | `dist/otf/DeckleMono-MediumItalic.otf` | `dist/ttf/DeckleMono-MediumItalic.ttf` | Grayed comments (`#55–#77`) paired with Medium |
| **Bold Italic** | `700i` | `dist/otf/DeckleMono-BoldItalic.otf` | `dist/ttf/DeckleMono-BoldItalic.ttf` | Emphasized annotations |

---

## Installation

### Linux Desktop / E-Ink Monitor
```bash
mkdir -p ~/.local/share/fonts/DeckleMono
cp dist/otf/*.otf ~/.local/share/fonts/DeckleMono/
fc-cache -fv ~/.local/share/fonts/DeckleMono
```

### E-Readers (KOReader / Kindle / Kobo / Onyx Boox)
- **KOReader:** Copy `dist/ttf/*.ttf` (or `dist/otf/*.otf`) to `koreader/fonts/deckle-mono/`.
- **Kindle:** Connect via USB and copy `dist/ttf/*.ttf` (or `dist/otf/*.otf`) into the root `fonts/` folder.
- **Onyx Boox / Android E-Ink:** Copy `dist/ttf/*.ttf` into `Storage/fonts/` (or configure inside Neovim / Termux / Obsidian / Moon+ Reader).

### OpenType Feature Toggles (VS Code / Kitty / WezTerm / Alacritty / CSS)
- `calt` (Contextual Coding Ligatures): **ON by default** (`"editor.fontLigatures": true`)
- `zero` or `ss01`: Switch dotted `0` to slashed `0` (`"editor.fontLigatures": "'calt', 'zero'"`)
- `ss02`: Switch Roman double-story `g` to single-story open-tail `g` (`"'calt', 'ss02'"`)

---

## Rebuilding & Verifying From Scratch

```bash
uv run build-deckle-mono
uv run python3 tests/test_opentype_invariants.py
uv run python3 -m deckle_mono.specimens
```
