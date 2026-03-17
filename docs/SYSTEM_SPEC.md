# System Spec

本文件定义当前仓库在重构后的正式工作结构。

## 目标

仓库不再围绕单次脚本执行组织，而是围绕可复用的 `collection -> subcollection -> question` 结构组织。

对当前项目：

- `collection_id`: `gaokao_math_10y`
- `subcollection_key`: `year`
- 模板：`exam-zh`

## 目录规范

```text
collections/
  gaokao_math_10y/
    collection.meta.yaml
    sources/
      original/
      ocr/
        master.tex
        subcollections/
      assets/
        images/
      manifests/
    prompts/
      reformat-2016.md
      ...
      reformat-2024.md
      review.md
    tex/
      2016/
      ...
      2025/
    dist/
    logs/
      agents/
```

## 文件职责

### `sources/`

原始事实层。

- `original/`：原始 PDF
- `ocr/`：OCR 后原文与按子单元切分的原稿
- `assets/`：图片等素材
- `manifests/`：OCR 检查清单、修订清单、来源说明

### `tex/<subcollection>/`

最终可维护源码层。

每个子单元目录必须具备：

- `main.tex`
- `paper1.tex` 到 `paperN.tex`
- `metainfo.yaml`
- `questions.jsonl`
- `RISKS.md`

约束：

- `main.tex` 只做导言、目录、公共宏、`\input`
- 正文必须写在 `paper*.tex`
- `questions.jsonl` 用于题目级索引

### `dist/`

最终交付物，例如 `2016.pdf`。

### `prompts/`

collection 专属 prompt。

- `reformat-<subcollection>.md`
- `review.md`

## 关键路径约定

- 子单元主文件：
  - `collections/gaokao_math_10y/tex/<year>/main.tex`
- 子单元原始 OCR：
  - `collections/gaokao_math_10y/sources/ocr/subcollections/<year>.tex`
- 最终 PDF：
  - `collections/gaokao_math_10y/dist/<year>.pdf`
- 图片资源相对路径：
  - 从 `tex/<year>/main.tex` 出发统一使用 `../../sources/assets/images/`

## 构建约定

统一脚本：

```bash
collections/gaokao_math_10y/scripts/build_subcollection.sh <subcollection> [collection_id]
```

例如：

```bash
collections/gaokao_math_10y/scripts/build_subcollection.sh 2024
```

默认 collection 为 `gaokao_math_10y`。
