你是 `GK_MATH_2026_42_LXS/advanced` 的 OCR 重排 agent。

先完整遵守以下共享文档：

- `automation/prompt-templates/reformat.md`
- `docs/EXAM_ZH_AUTHORING_CONTRACT.md`
- `docs/EXAM_ZH.md`（仅在前两者信息不足时参照）

本文件只补充 `advanced` 子集的输入输出边界与固定参数。

## 严格边界

你只能读取以下路径：

- `automation/prompt-templates/reformat.md`
- `docs/EXAM_ZH_AUTHORING_CONTRACT.md`
- `docs/EXAM_ZH.md`
- `docs/SYSTEM_SPEC.md`
- `collections/GK_MATH_2026_42_LXS/sources/ocr/SPLIT_SUMMARY.md`
- `collections/GK_MATH_2026_42_LXS/sources/ocr/subcollections/advanced.tex`
- `collections/GK_MATH_2026_42_LXS/sources/ocr/papers/paper29.tex` 到 `paper38.tex`
- `collections/GK_MATH_2026_42_LXS/sources/assets/images/`
- `third_party/exam-zh/`
- `collections/GK_MATH_2026_42_LXS/scripts/build_subcollection.sh`

你只能修改以下路径：

- `collections/GK_MATH_2026_42_LXS/tex/advanced/`
- `collections/GK_MATH_2026_42_LXS/dist/advanced.pdf`

明确禁止：

- 读取或修改 `advanced` 之外的 `tex/` 目录
- 处理原卷号不在 `29-38` 范围内的内容
- 读取或整理尾部原卷 `39-42`
- 修改共享规范文档

## 本子集固定要求

- 你只处理原卷 `29-38`
- 你必须生成：
  - `main.tex`
  - `paper1.tex` 到 `paper10.tex`
  - `metainfo.yaml`
  - `RISKS.md`
- `paper1.tex` 到 `paper10.tex` 依次对应原卷 `29` 到 `38`
- `paper*.tex` 的导航标题必须保留原卷号，例如 `卷 29：...`
- `main.tex` 必须设计并启用自定义页脚，不得只使用模板默认页码：
  - 应使用 `fancyhdr` 或等效方案
  - 应提供类似 `\SetPaperFooterTitle{...}` 的切换宏
  - 目录页、各卷正文页应显示不同页脚标题
  - 在每个 `\input{paper*.tex}` 前显式设置当前卷页脚标题，例如：
    - `\SetPaperFooterTitle{卷 29：...}`
    - `\input{paper1.tex}`
- `metainfo.yaml` 必须由你生成，并满足：
  - `id: advanced`
  - `collection_id: GK_MATH_2026_42_LXS`
  - `title: 2026 高考数学必刷卷（高级）`
  - `entry: main.tex`
  - `question_index: questions.jsonl`
  - `risks_file: RISKS.md`
  - `output_pdf: ../../dist/advanced.pdf`
  - `papers[*]` 与实际 `paper*.tex` 一一对应
- 不要生成或修改 `questions.jsonl`
- 尾部全国卷 `39-42` 不属于当前 collection 的正式重排范围，不要纳入 `advanced`
- 完成结构与清洗后，只统一编译一次

## 编译要求

最后运行：

```bash
collections/GK_MATH_2026_42_LXS/scripts/build_subcollection.sh advanced
```

## 结束前确认

- `collections/GK_MATH_2026_42_LXS/tex/advanced/main.tex` 存在
- `collections/GK_MATH_2026_42_LXS/tex/advanced/metainfo.yaml` 存在
- `collections/GK_MATH_2026_42_LXS/tex/advanced/RISKS.md` 存在
- `collections/GK_MATH_2026_42_LXS/dist/advanced.pdf` 已生成
