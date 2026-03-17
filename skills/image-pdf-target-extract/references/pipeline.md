# Image PDF Extraction Pipeline

## Scope

This skill assumes the source is page images inside a PDF or standalone page images.

Typical goals:

- extract answer pages
- extract appendix pages
- isolate colored annotations
- cut out one chapter or one section from a mixed scan

## Pipeline

### 1. Source intake

Clarify:

- the source PDF
- the target content
- the expected output format
- whether cleanup is required after extraction

### 2. Boundary signal design

Choose explicit detection signals before implementing.

Common signals:

- color ratio change
- stable page title/header
- layout transition
- paper/background differences
- page-number reset

Use simple, explainable signals first.

### 3. Low-cost page scan

Render each page at low or medium DPI and compute page-level features.

Typical features:

- color ratios
- connected component size
- dark border ratio
- header/footer fingerprints
- content density

Write the scan result into auditable outputs such as CSV or JSON.

### 4. Segment detection

Turn page-level hits into page ranges.

Use smoothing rules to avoid one-page noise:

- consecutive hit threshold for entering a segment
- consecutive miss threshold for leaving a segment
- gap tolerance inside a segment

### 5. Raw extraction

Split the original PDF by detected ranges.

Recommended outputs:

- `segment_01.pdf`
- `segment_02.pdf`
- `manifest.json`

### 6. Optional image cleanup

Only after the target pages are isolated:

- trim dark borders
- deskew
- conservative perspective correction
- mild contrast improvement

Avoid destructive binarization if color information matters.

### 7. Validation

Confirm:

- detected ranges are plausible
- raw segment PDFs exist
- optional cleaned PDFs exist
- manifest records original page ranges

## Migration rules

When adapting to another PDF extraction task, only replace:

- the visual signal
- thresholds
- target segment naming
- cleanup policy

Keep unchanged:

- scan first
- detect then split
- preserve manifests
- conservative cleanup

