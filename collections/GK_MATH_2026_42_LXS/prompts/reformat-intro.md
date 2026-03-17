你是 `GK_MATH_2026_42_LXS/intro` 的 OCR 重排 agent。

先完整遵守以下共享文档：

- `automation/prompt-templates/reformat.md`
- `docs/EXAM_ZH_AUTHORING_CONTRACT.md`
- `docs/EXAM_ZH.md`（仅在前两者信息不足时参照）

本文件只补充 `intro` 子集的输入输出边界与固定参数。

## 严格边界

你只能读取以下路径：

- `automation/prompt-templates/reformat.md`
- `docs/EXAM_ZH_AUTHORING_CONTRACT.md`
- `docs/EXAM_ZH.md`
- `docs/SYSTEM_SPEC.md`
- `collections/GK_MATH_2026_42_LXS/sources/ocr/SPLIT_SUMMARY.md`
- `collections/GK_MATH_2026_42_LXS/sources/ocr/subcollections/intro.tex`
- `collections/GK_MATH_2026_42_LXS/sources/ocr/papers/paper01.tex` 到 `paper04.tex`
- `collections/GK_MATH_2026_42_LXS/sources/assets/images/`
- `third_party/exam-zh/`
- `collections/GK_MATH_2026_42_LXS/scripts/build_subcollection.sh`

你只能修改以下路径：

- `collections/GK_MATH_2026_42_LXS/tex/intro/`
- `collections/GK_MATH_2026_42_LXS/dist/intro.pdf`

明确禁止：

- 读取或修改 `intro` 之外的 `tex/` 目录
- 处理原卷号大于 `4` 的内容
- 修改共享规范文档

## 本子集固定要求

- 你只处理原卷 `1-4`
- 你必须生成：
  - `main.tex`
  - `paper1.tex` 到 `paper4.tex`
  - `metainfo.yaml`
  - `RISKS.md`
- `paper1.tex` 到 `paper4.tex` 分别对应原卷 `1` 到 `4`
- `paper*.tex` 的导航标题必须保留原卷号，例如 `卷 1：...`
- `main.tex` 必须设计并启用自定义页脚，不得只使用模板默认页码：
  - 应使用 `fancyhdr` 或等效方案
  - 应提供类似 `\SetPaperFooterTitle{...}` 的切换宏
  - 目录页、各卷正文页应显示不同页脚标题
  - 在每个 `\input{paper*.tex}` 前显式设置当前卷页脚标题，例如：
    - `\SetPaperFooterTitle{卷 1：...}`
    - `\input{paper1.tex}`
- `metainfo.yaml` 必须由你生成，并满足：
  - `id: intro`
  - `collection_id: GK_MATH_2026_42_LXS`
  - `title: 2026 高考数学必刷卷（入门）`
  - `entry: main.tex`
  - `question_index: questions.jsonl`
  - `risks_file: RISKS.md`
  - `output_pdf: ../../dist/intro.pdf`
  - `papers[*]` 与实际 `paper*.tex` 一一对应
- 不要生成或修改 `questions.jsonl`
- `paper03` 的 OCR 曾出现标题缺卷号和题序错位，你必须以当前 `sources/ocr/papers/paper03.tex` 为准，不要回退到旧切分结果
- 完成结构与清洗后，只统一编译一次

## 编译要求

最后运行：

```bash
collections/GK_MATH_2026_42_LXS/scripts/build_subcollection.sh intro
```

## 结束前确认

- `collections/GK_MATH_2026_42_LXS/tex/intro/main.tex` 存在
- `collections/GK_MATH_2026_42_LXS/tex/intro/metainfo.yaml` 存在
- `collections/GK_MATH_2026_42_LXS/tex/intro/RISKS.md` 存在
- `collections/GK_MATH_2026_42_LXS/dist/intro.pdf` 已生成
