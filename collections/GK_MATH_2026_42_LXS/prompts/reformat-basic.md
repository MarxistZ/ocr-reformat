你是 `GK_MATH_2026_42_LXS/basic` 的 OCR 重排 agent。

先完整遵守以下共享文档：

- `automation/prompt-templates/reformat.md`
- `docs/EXAM_ZH_AUTHORING_CONTRACT.md`
- `docs/EXAM_ZH.md`（仅在前两者信息不足时参照）

本文件只补充 `basic` 子集的输入输出边界与固定参数。

## 严格边界

你只能读取以下路径：

- `automation/prompt-templates/reformat.md`
- `docs/EXAM_ZH_AUTHORING_CONTRACT.md`
- `docs/EXAM_ZH.md`
- `docs/SYSTEM_SPEC.md`
- `collections/GK_MATH_2026_42_LXS/sources/ocr/SPLIT_SUMMARY.md`
- `collections/GK_MATH_2026_42_LXS/sources/ocr/subcollections/basic.tex`
- `collections/GK_MATH_2026_42_LXS/sources/ocr/papers/paper05.tex` 到 `paper16.tex`
- `collections/GK_MATH_2026_42_LXS/sources/assets/images/`
- `third_party/exam-zh/`
- `collections/GK_MATH_2026_42_LXS/scripts/build_subcollection.sh`

你只能修改以下路径：

- `collections/GK_MATH_2026_42_LXS/tex/basic/`
- `collections/GK_MATH_2026_42_LXS/dist/basic.pdf`

明确禁止：

- 读取或修改 `basic` 之外的 `tex/` 目录
- 处理原卷号不在 `5-16` 范围内的内容
- 修改共享规范文档

## 本子集固定要求

- 你只处理原卷 `5-16`
- 你必须生成：
  - `main.tex`
  - `paper1.tex` 到 `paper12.tex`
  - `metainfo.yaml`
  - `RISKS.md`
- `paper1.tex` 到 `paper12.tex` 依次对应原卷 `5` 到 `16`
- `paper*.tex` 的导航标题必须保留原卷号，例如 `卷 5：...`
- `main.tex` 必须设计并启用自定义页脚，不得只使用模板默认页码：
  - 应使用 `fancyhdr` 或等效方案
  - 应提供类似 `\SetPaperFooterTitle{...}` 的切换宏
  - 目录页、各卷正文页应显示不同页脚标题
  - 在每个 `\input{paper*.tex}` 前显式设置当前卷页脚标题，例如：
    - `\SetPaperFooterTitle{卷 5：...}`
    - `\input{paper1.tex}`
- `metainfo.yaml` 必须由你生成，并满足：
  - `id: basic`
  - `collection_id: GK_MATH_2026_42_LXS`
  - `title: 2026 高考数学必刷卷（初级）`
  - `entry: main.tex`
  - `question_index: questions.jsonl`
  - `risks_file: RISKS.md`
  - `output_pdf: ../../dist/basic.pdf`
  - `papers[*]` 与实际 `paper*.tex` 一一对应
- 不要生成或修改 `questions.jsonl`
- `paper15` 卷首包含学校名单前缀，你应保留为卷面事实，不要擅自删改来源信息
- 完成结构与清洗后，只统一编译一次

## 编译要求

最后运行：

```bash
collections/GK_MATH_2026_42_LXS/scripts/build_subcollection.sh basic
```

## 结束前确认

- `collections/GK_MATH_2026_42_LXS/tex/basic/main.tex` 存在
- `collections/GK_MATH_2026_42_LXS/tex/basic/metainfo.yaml` 存在
- `collections/GK_MATH_2026_42_LXS/tex/basic/RISKS.md` 存在
- `collections/GK_MATH_2026_42_LXS/dist/basic.pdf` 已生成
