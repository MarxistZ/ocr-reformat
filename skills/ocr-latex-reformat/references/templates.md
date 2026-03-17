# OCR Text Reformat Templates

## Directory template

Recommended structure:

```text
docs/
sources/
work/
dist/
scripts/
```

Per-unit work directory:

```text
work/<collection>/<unit>/
  main.tex
  paper1.tex
  paper2.tex
  RISKS.md
```

## File responsibilities

`main.tex`:

- document class
- shared packages and macros
- title
- directory or table of contents
- `\input{paper1.tex}` to `\input{paperN.tex}`

`paper*.tex`:

- actual body text
- questions
- sections
- images or tables specific to that body file

`RISKS.md`:

- current state
- known unresolved issues
- follow-up actions

## Provided assets

- [main.tex.template](/home/ray/lixiang_gaokao/skills/ocr-latex-reformat/assets/main.tex.template)
- [paper.tex.template](/home/ray/lixiang_gaokao/skills/ocr-latex-reformat/assets/paper.tex.template)
- [RISKS.md.template](/home/ray/lixiang_gaokao/skills/ocr-latex-reformat/assets/RISKS.md.template)
- [agent-prompt.template.md](/home/ray/lixiang_gaokao/skills/ocr-latex-reformat/assets/agent-prompt.template.md)

## Template usage notes

- Start from `main.tex.template` to lock the file role of the entry file.
- Start from `paper.tex.template` to avoid dumping content into `main.tex`.
- Use `RISKS.md.template` whenever the source contains unresolved OCR defects.
- Use `agent-prompt.template.md` when parallel agents need strict read/write boundaries.

