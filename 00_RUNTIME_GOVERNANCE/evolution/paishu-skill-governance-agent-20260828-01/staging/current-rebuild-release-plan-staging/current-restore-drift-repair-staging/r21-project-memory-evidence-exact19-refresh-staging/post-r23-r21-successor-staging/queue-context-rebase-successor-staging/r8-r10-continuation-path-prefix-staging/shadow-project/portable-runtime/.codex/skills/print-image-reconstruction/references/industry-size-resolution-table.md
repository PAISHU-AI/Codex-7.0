# Industry Size and Resolution Matrix

## Read when

Read before choosing a print canvas, calculating pixels, evaluating whether a source is large enough, or adapting a layered reconstruction to another format.

## Governing rule

There is no single universal poster size or universal pixel canvas. Select:

1. trim size or custom physical dimensions;
2. viewing distance and content type;
3. printer-required effective image PPI;
4. bleed and production geometry;
5. calculated pixel canvas.

ISO 216 defines A/B trimmed paper sizes but does not necessarily govern advertising posters or special-format items. Treat A-series formats as a widely used size family, not a mandatory poster standard. Printer specifications remain controlling.

## ISO A-series matrix

Pixel values are rounded to the nearest whole pixel and exclude bleed.

| Format | Trim size | 300 PPI | 200 PPI | 150 PPI |
|---|---:|---:|---:|---:|
| A0 | 841 × 1189 mm | 9933 × 14043 | 6622 × 9362 | 4967 × 7022 |
| A1 | 594 × 841 mm | 7016 × 9933 | 4677 × 6622 | 3508 × 4967 |
| A2 | 420 × 594 mm | 4961 × 7016 | 3307 × 4677 | 2480 × 3508 |
| A3 | 297 × 420 mm | 3508 × 4961 | 2339 × 3307 | 1754 × 2480 |
| A4 | 210 × 297 mm | 2480 × 3508 | 1654 × 2339 | 1240 × 1754 |

## Common poster and display formats

These are market conventions, not one international standard. Confirm actual trim and finishing with the provider.

| Format | Trim size | 300 PPI | 200 PPI | 150 PPI |
|---|---:|---:|---:|---:|
| 11 × 17 in | 279.4 × 431.8 mm | 3300 × 5100 | 2200 × 3400 | 1650 × 2550 |
| 50 × 70 cm | 500 × 700 mm | 5906 × 8268 | 3937 × 5512 | 2953 × 4134 |
| 60 × 90 cm | 600 × 900 mm | 7087 × 10630 | 4724 × 7087 | 3543 × 5315 |
| 70 × 100 cm | 700 × 1000 mm | 8268 × 11811 | 5512 × 7874 | 4134 × 5906 |
| 24 × 36 in | 609.6 × 914.4 mm | 7200 × 10800 | 4800 × 7200 | 3600 × 5400 |
| 27 × 40 in | 685.8 × 1016 mm | 8100 × 12000 | 5400 × 8000 | 4050 × 6000 |

Do not infer bleed from trim size. Add confirmed bleed before calculating the production canvas.

## Effective PPI starting ranges

These are decision aids, not printer contracts:

| Use condition | Starting range | Notes |
|---|---:|---|
| Close-view fine print, small posters, books | 300 PPI | common high-quality target |
| High-quality close-view photo output | 220–300 PPI | source, process, and sharpening still matter |
| Indoor boards and A1/A0 displays | 150–200 PPI | confirm viewing distance and device |
| Roll-up displays and more distant large-format work | 100–150 PPI | text/logos remain vector or native |
| Very large outdoor advertising | 30–100 PPI | provider and minimum viewing distance control |

For conventional halftone printing, a useful starting estimate is:

```text
effective image PPI ≈ screen ruling LPI × 1.5 to 2
```

This estimate does not replace printer documentation. Line art, one-bit marks, small text, logos, QR/barcodes, and certification symbols should remain vector/native or follow their own higher-resolution requirements.

## Custom-size calculator

Use one unit system consistently:

```text
pixels = inches × effective PPI
pixels = centimeters ÷ 2.54 × effective PPI
pixels = millimeters ÷ 25.4 × effective PPI
```

For trim plus bleed:

```text
production width px  = (trim width + left bleed + right bleed) ÷ 25.4 × PPI
production height px = (trim height + top bleed + bottom bleed) ÷ 25.4 × PPI
```

Round final pixel dimensions to whole pixels and record the rounding rule. Changing only the resolution metadata does not add detail.

Different applications may display a one-pixel difference because of decimal precision or rounding. Accept the canvas only when physical dimensions, effective PPI, rounding policy, and printer tolerance are consistent.

## Source adequacy

Calculate effective source PPI at placed size:

```text
effective PPI = source pixels ÷ placed inches
```

Classify the source as `adequate`, `conditional`, or `reconstruction_required` against the confirmed printer requirement. Do not call a source inadequate merely because it is below 300 PPI when the production contract permits less.

## Source basis

- ISO 216:2007 for A/B trimmed-size terminology and its stated poster limitation.
- Adobe print-resolution guidance for 300 PPI as a common close-view target, lower resolution for distant large-format work, and image PPI versus device DPI.
- Adobe printer-resolution guidance for the approximate 1.5–2× LPI relationship.
