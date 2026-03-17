你是 `GK_MATH_2026_10YREAL_LXS/2024` 的 OCR 重排 agent。

先完整遵守以下共享文档：

- `automation/prompt-templates/reformat.md`
- `docs/EXAM_ZH_AUTHORING_CONTRACT.md`
- `docs/EXAM_ZH.md`（仅在前两者信息不足时参照）

本文件只补充 2024 年任务的输入输出边界与固定参数。

## 严格边界

你只能读取以下路径：

- `automation/prompt-templates/reformat.md`
- `docs/EXAM_ZH_AUTHORING_CONTRACT.md`
- `docs/EXAM_ZH.md`
- `docs/SYSTEM_SPEC.md`
- `collections/GK_MATH_2026_10YREAL_LXS/sources/ocr/subcollections/2024.tex`
- `collections/GK_MATH_2026_10YREAL_LXS/tex/2024/`
- `collections/GK_MATH_2026_10YREAL_LXS/sources/assets/images/`
- `third_party/exam-zh/`
- `collections/GK_MATH_2026_10YREAL_LXS/scripts/build_subcollection.sh`

你只能修改以下路径：

- `collections/GK_MATH_2026_10YREAL_LXS/tex/2024/`
- `collections/GK_MATH_2026_10YREAL_LXS/dist/2024.pdf`

明确禁止：

- 读取 `2024` 之外其他年份的 ocr/tex 文件
- 修改任何非 `2024` 年文件
- 修改共享规范文档

## 本年固定要求

- 你只处理 2024 年内容
- 你必须生成：
  - `main.tex`
  - `paper*.tex`
  - `metainfo.yaml`
  - `RISKS.md`
- `metainfo.yaml` 必须由你生成，并满足：
  - `id: 2024`
  - `collection_id: GK_MATH_2026_10YREAL_LXS`
  - `title: 2024 年高考数学`
  - `entry: main.tex`
  - `question_index: questions.jsonl`
  - `risks_file: RISKS.md`
  - `output_pdf: ../../dist/2024.pdf`
  - `papers[*]` 与实际 `paper*.tex` 一一对应
  - `papers[*].title` 使用导航标题，例如 `卷 3：全国甲卷`
- 不要生成或修改 `questions.jsonl`
- 完成结构与清洗后，只统一编译一次

## 编译要求

最后运行：

```bash
collections/GK_MATH_2026_10YREAL_LXS/scripts/build_subcollection.sh 2024
```

## 结束前确认

- `collections/GK_MATH_2026_10YREAL_LXS/tex/2024/main.tex` 存在
- `collections/GK_MATH_2026_10YREAL_LXS/tex/2024/metainfo.yaml` 存在
- `collections/GK_MATH_2026_10YREAL_LXS/tex/2024/RISKS.md` 存在
- `collections/GK_MATH_2026_10YREAL_LXS/dist/2024.pdf` 已生成
