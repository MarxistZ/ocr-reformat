---
name: image-pdf-target-extract
description: Extract target content from scanned or image-based PDFs by detecting page ranges, segment boundaries, and visual cues, then split and optionally clean the selected pages. Use for answer-section extraction, appendix extraction, chapter extraction, color-based section detection, and page-image normalization before OCR.
---

# Image PDF Target Extract

Use this skill when the input is a scanned PDF or image-based PDF and the task is to locate and extract only the target content.

This skill is for page-image workflows, not text reformatting.

## Workflow

1. Define the target content precisely.
   - Examples: answers section, appendix, a chapter, blue-ink pages, teacher annotations.
2. Define the boundary signal.
   - Color change, header/footer change, layout change, title page, repeated markers.
3. Run low-cost page scanning first.
4. Emit auditable detection outputs such as page stats and segment manifests.
5. Split the original PDF into target segments.
6. Optionally run conservative cleanup on extracted pages.
7. Export per-segment PDFs and a manifest.

## Core rules

- Detect boundaries before doing expensive page cleanup.
- Keep detection outputs for manual review.
- Prefer conservative cleanup over aggressive enhancement.
- If extraction confidence is low, stop at manifest plus raw split outputs rather than over-correcting pages.

## Load next

- For the extraction pipeline, read [pipeline.md](/home/ray/lixiang_gaokao/skills/image-pdf-target-extract/references/pipeline.md).
- For templates of manifests and prompts, read [templates.md](/home/ray/lixiang_gaokao/skills/image-pdf-target-extract/references/templates.md).

