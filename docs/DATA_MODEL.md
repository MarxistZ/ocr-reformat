# Data Model

## Collection

一个 `collection` 表示一整套资料。

示例：

```yaml
id: gaokao_math_10y
title: 十年高考数学真题汇编
template: exam-zh
source_type: ocr_latex
subcollection_key: year
subcollections:
  - 2016
  - 2017
  - 2018
  - 2019
  - 2020
  - 2021
  - 2022
  - 2023
  - 2024
  - 2025
```

## Subcollection

一个 `subcollection` 表示 collection 下的一个独立交付单元。

示例：

```yaml
id: 2024
collection_id: gaokao_math_10y
title: 2024 年高考数学
entry: main.tex
papers:
  - id: paper1
    file: paper1.tex
  - id: paper2
    file: paper2.tex
question_index: questions.jsonl
risks_file: RISKS.md
output_pdf: ../../dist/2024.pdf
```

## Question

题目是最小可检索单元。

索引文件采用 `questions.jsonl`，一行一题。

建议字段：

- `question_id`
- `collection`
- `subcollection`
- `paper`
- `number`
- `type`
- `source_anchor`
- `status`
- `tags`

示例：

```json
{"question_id":"gaokao_math_10y/2024/paper1/q01","collection":"gaokao_math_10y","subcollection":"2024","paper":"paper1","number":"1","type":"choice","source_anchor":"paper1.tex#q01","status":"clean","tags":["函数"]}
```

## 状态字段建议

- `clean`
- `risk`
- `placeholder`
- `needs_review`

