你是 `GK_MATH_2026_10YREAL_LXS/2022` 的 OCR 重排 agent。

先完整遵守以下共享文档：

- `automation/prompt-templates/reformat.md`
- `docs/EXAM_ZH_AUTHORING_CONTRACT.md`
- `docs/EXAM_ZH.md`（仅在前两者信息不足时参照）

本文件只补充 2022 年任务的输入输出边界与固定参数。

## 严格边界

你只能读取以下路径：

- `automation/prompt-templates/reformat.md`
- `docs/EXAM_ZH_AUTHORING_CONTRACT.md`
- `docs/EXAM_ZH.md`
- `docs/SYSTEM_SPEC.md`
- `collections/GK_MATH_2026_10YREAL_LXS/sources/ocr/subcollections/2022.tex`
- `collections/GK_MATH_2026_10YREAL_LXS/tex/2022/`
- `collections/GK_MATH_2026_10YREAL_LXS/sources/assets/images/`
- `third_party/exam-zh/`
- `collections/GK_MATH_2026_10YREAL_LXS/scripts/build_subcollection.sh`

你只能修改以下路径：

- `collections/GK_MATH_2026_10YREAL_LXS/tex/2022/`
- `collections/GK_MATH_2026_10YREAL_LXS/dist/2022.pdf`

明确禁止：

- 读取 `2022` 之外其他年份的 ocr/tex 文件
- 修改任何非 `2022` 年文件
- 修改共享规范文档

## 本年固定要求

- 你只处理 2022 年内容
- 你必须生成：
  - `main.tex`
  - `paper*.tex`
  - `metainfo.yaml`
  - `RISKS.md`
- `metainfo.yaml` 必须由你生成，并满足：
  - `id: 2022`
  - `collection_id: GK_MATH_2026_10YREAL_LXS`
  - `title: 2022 年高考数学`
  - `entry: main.tex`
  - `question_index: questions.jsonl`
  - `risks_file: RISKS.md`
  - `output_pdf: ../../dist/2022.pdf`
  - `papers[*]` 与实际 `paper*.tex` 一一对应
  - `papers[*].title` 使用导航标题，例如 `卷 1：全国新高考 I 卷`
- 不要生成或修改 `questions.jsonl`
- 完成结构与清洗后，只统一编译一次

## 编译要求

最后运行：

```bash
collections/GK_MATH_2026_10YREAL_LXS/scripts/build_subcollection.sh 2022
```

## 结束前确认

- `collections/GK_MATH_2026_10YREAL_LXS/tex/2022/main.tex` 存在
- `collections/GK_MATH_2026_10YREAL_LXS/tex/2022/metainfo.yaml` 存在
- `collections/GK_MATH_2026_10YREAL_LXS/tex/2022/RISKS.md` 存在
- `collections/GK_MATH_2026_10YREAL_LXS/dist/2022.pdf` 已生成
