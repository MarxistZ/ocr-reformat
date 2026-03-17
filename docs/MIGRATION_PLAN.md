# Migration Plan

本文件记录本次从旧目录结构迁移到 `collection/tex` 架构的执行结果与后续待办。

## 已完成

1. 旧仓库内容已整体归档到 `old/`
2. 新主干目录已建立：
   - `collections/gaokao_math_10y/`
   - `docs/`
   - `scripts/`
   - `automation/prompt-templates/`
   - `skills/`
   - `third_party/`
3. 原始资料已重映射到：
   - `collections/gaokao_math_10y/sources/`
4. 年份重排稿已迁移到：
   - `collections/gaokao_math_10y/tex/<year>/`
5. 历史交付 PDF 已迁移到：
   - `collections/gaokao_math_10y/dist/`
6. 年份 prompt 已迁移到：
   - `collections/gaokao_math_10y/prompts/`

## 本轮保守处理

- `extract_answer/` 未并入新主干，仅保留在 `old/` 中
- `questions.jsonl` 先建立占位，题目级自动索引后续再补
- `metainfo.yaml` 先自动生成最小元信息，后续可补充题型、卷名、标签

## 后续待办

1. 为每个 `paper*.tex` 建立稳定题目锚点
2. 编写 `scripts/index_questions.py`
3. 从 `paper*.tex` 自动抽题生成 `questions.jsonl`
4. 抽出通用 `automation/prompt-templates/reformat.md`
5. 将 collection prompt 进一步模板化
6. 决定是否把 `extract_answer/` 重建为 `collections/<id>/pipelines/image_extract/`

