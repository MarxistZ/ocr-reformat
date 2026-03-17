# Image PDF Extraction Templates

## Output structure

Recommended structure:

```text
work/
  detection/
    page_stats.csv
    segments.json
results/
  segments_raw/
  pages_fixed/
  pdf_fixed/
  manifest.json
logs/
```

## Provided assets

- [segments.json.template](/home/ray/lixiang_gaokao/skills/image-pdf-target-extract/assets/segments.json.template)
- [manifest.json.template](/home/ray/lixiang_gaokao/skills/image-pdf-target-extract/assets/manifest.json.template)
- [agent-prompt.template.md](/home/ray/lixiang_gaokao/skills/image-pdf-target-extract/assets/agent-prompt.template.md)

## Template usage notes

- Use `segments.json.template` when you need a predictable segment summary shape.
- Use `manifest.json.template` when the pipeline outputs raw and cleaned artifacts.
- Use `agent-prompt.template.md` when an agent should only extract and not perform downstream OCR or text formatting.

