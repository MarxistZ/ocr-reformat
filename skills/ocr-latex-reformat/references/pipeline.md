# OCR Text Reformat Pipeline

## Scope

This skill assumes the source is already text:

- LaTeX
- Markdown
- plain text
- OCR-exported structured text

It does not cover page-image cleanup or scanned PDF extraction.

## Pipeline

### 1. Source intake

Clarify:

- the single source file or source directory
- the output unit
- the final artifact
- which source directories must remain immutable

### 2. Boundary detection

Define explicit split signals before editing.

Common signals:

- year titles
- chapter titles
- appendix starts
- answer-section starts
- repeated "paper 1" resets
- fixed heading patterns

Prefer deterministic regex or title rules over manual splitting.

### 3. Raw normalization

Produce auditable per-unit raw files first.

Examples:

- `collections/gaokao_math_10y/sources/ocr/subcollections/2024.tex`
- `collections/<collection_id>/sources/ocr/subcollections/chapter-03.md`

Do not write cleaned output back into the raw source directory.

### 4. Structure build

For each output unit, create a stable source directory:

```text
collections/<collection>/tex/<unit>/
  main.tex
  paper1.tex
  paper2.tex
  metainfo.yaml
  questions.jsonl
  RISKS.md
```

`main.tex` is the entry file only.

### 5. Content mapping

Move content into `paper*.tex` files by the most stable unit:

- paper
- section
- chapter
- question block

Preserve source order unless the project spec explicitly says otherwise.

### 6. OCR repair

Use three buckets:

- confirmed corrections
- placeholder conversions
- unresolved issues

Do not guess missing content.

### 7. Validation

Validate both:

- structure: required files exist, entry file is clean, paths are consistent
- output: build/export succeeds, final artifact exists

## Migration rules

When adapting this workflow to another educational OCR project, only replace:

- split signals
- unit names
- target template
- build command
- placeholder policy

Keep unchanged:

- raw/tex separation
- main-vs-paper separation
- risk handoff file
- one-pass final build
