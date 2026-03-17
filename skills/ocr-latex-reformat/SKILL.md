---
name: ocr-latex-reformat
description: Reformat OCRed LaTeX, Markdown, or other text documents for educational materials into a stable template-based project layout. Use for splitting OCR text into units, building main plus paper files, applying minimal OCR repairs, preserving output structure, and producing reusable formatted exam or workbook sources.
---

# OCR LaTeX Reformat

Use this skill when the input is already text, such as OCRed LaTeX, Markdown, or plain text, and the task is to reorganize it into a stable formatted source tree.

This skill is for structural reformatting, not image extraction.

## Workflow

1. Identify the output unit.
   - Typical units: year, paper, chapter, volume, section.
2. Split raw text into per-unit raw files if needed.
3. Build the target directory skeleton before rewriting content.
4. Create `main.tex` as the assembly entry only.
5. Move actual body content into `paper1.tex` to `paperN.tex`.
6. Apply only confirmed OCR fixes.
7. Write unresolved issues into `RISKS.md`.
8. Build/export once near the end.

## Required file roles

- `main.tex`: preamble, shared macros, title, directory, `\input`
- `paper*.tex`: actual question or chapter content
- `RISKS.md`: unresolved OCR issues and handoff notes

Do not put full body content directly into `main.tex`.

## Repair policy

- Confirmed correction: write the corrected text directly.
- Placeholder-only item: replace the broken content with a single explicit placeholder sentence.
- Unresolved issue: keep the minimal safe text and record the issue in `RISKS.md`.

## Load next

- For the step-by-step pipeline, read [pipeline.md](/home/ray/lixiang_gaokao/skills/ocr-latex-reformat/references/pipeline.md).
- For file templates and prompt templates, read [templates.md](/home/ray/lixiang_gaokao/skills/ocr-latex-reformat/references/templates.md).

