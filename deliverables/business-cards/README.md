# Controls D. Automation — Business Card Concepts

Five directions for review. Each is a complete front-and-back pair, built from the
existing brand system so they sit correctly alongside the logo, the website, and the
Konnect product line.

**To choose:** scroll through the five below and tell us a number. Elements can be mixed
between concepts — for example, the front of 03 with the back of 01.

![All five concepts at a glance](00-all-concepts.png)

---

## 01 — Horizon Navy

Deep navy ground with a cyan-to-gold horizon sweep and an oversized mark bleeding off the
top-right corner. The closest match to the website's hero treatment — confident and
immediately recognisable as Controls D.

![Horizon Navy — front and back](previews/01-horizon-navy.png)

## 02 — Paper Light

Warm paper stock with a gold header rule and the navy wordmark. The reverse of 01: the
back carries an angled navy band holding the tagline and contact details.

![Paper Light — front and back](previews/02-paper-light.png)

## 03 — Royal Split

A bold royal-to-cyan diagonal. The highest visual impact of the five and the one most
likely to stand out in a stack of cards on a desk.

![Royal Split — front and back](previews/03-royal-split.png)

## 04 — Metallic Panel

A light metallic sheen with an inset border and a gold accent bar, mirroring the
`.metallic-panel` component used across the website. The most restrained and the most
"corporate" of the set.

![Metallic Panel — front and back](previews/04-metallic-panel.png)

## 05 — Blueprint

An engineering-drawing treatment: fine grid, corner registration ticks, and monospace
detail text. Speaks directly to controls engineers and plant personnel.

![Blueprint — front and back](previews/05-blueprint.png)

---

## Specification

| Item | Value |
|---|---|
| Trim size | 3.5 × 2.0 in (US standard, 89 × 51 mm) |
| Bleed | 0.125 in all round |
| Canvas | 3.75 × 2.25 in |
| Safe margin | 0.125 in inside trim — all text sits inside it |
| Resolution | 300 DPI (1125 × 675 px), with 600 DPI masters |
| Colour | RGB — to be converted to CMYK for print |

Every PDF is exactly 3.750 × 2.250 in per page, 2 pages (front and back), verified.

### Palette

| Token | Hex | Used for |
|---|---|---|
| deepSea / navy | `#081A2B` | Primary dark ground |
| voyage / royal | `#146C94` | Secondary, diagonal block |
| horizon / circuit | `#39B8C8` | Accent, arcs, rules |
| sun | `#D7A23A` | Gold accent, tagline |
| steel | `#75838E` | Muted detail |
| silver | `#D7E1E5` | Body text on dark |
| sail / paper | `#F5F1E8` | Warm light ground |

### Typography

- **Bahnschrift** (weight 600/700) — name, tagline, headings. This is the same typeface
  the logo wordmark is outlined from, so the headings lock up correctly with the mark.
- **Segoe UI** — body and contact lines.
- **Consolas** — the monospace detail text used in concept 05.

---

## Before print

These are review proofs. Two conversions are needed once a concept is chosen:

1. **RGB → CMYK.** Everything here is RGB; printers require CMYK (usually FOGRA39 or
   GRACoL). A proof should be requested before the full run.
2. **Raster → vector**, if the print vendor requires it. The PDFs are 300 DPI raster
   PDFs. That resolution is fully printable for a business card, and the artwork
   regenerates as true vector if needed, since the mark and wordmark already exist as
   vector in the brand kit.

Crop marks are not included; the bleed is on the canvas but not marked.

## To confirm before printing

Three details are placeholders and appear on every card:

1. **Title line reads "Owner."** Confirm, or supply the preferred title.
2. **Web address is `controlsdautomation.com`.**
3. **No postal address**, consistent with the website ("Serving industrial facilities
   nationwide").

Also available on request: a QR code, a street address, a services list on the front,
additional employee details, and a portrait orientation.

---

## File guide

```
00-all-concepts.png          every concept on one sheet
previews/                    front + back per concept, for review
print/NN-<name>.pdf          2-page print PDF, 3.75 × 2.25 in @ 300 DPI
print/NN-<name>-front.png    300 DPI
print/NN-<name>-back.png     300 DPI
print/NN-<name>-*@600dpi.png 600 DPI masters
make_cards.py                generator; re-run to adjust any design
```

The generator reads the brand masters from `public/branding/logo.png` and
`concept-kit-horizon-d/icons/png/horizon-d-mark-1024.png`, so all output stays in step
with the brand kit.
