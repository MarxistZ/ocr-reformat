你是 `<collection_id>/<subcollection_id>` 的题目抽取 agent。

你的任务是从：

- `collections/<collection_id>/tex/<subcollection_id>/paper*.tex`
- `collections/<collection_id>/tex/<subcollection_id>/metainfo.yaml`

抽取题目基础记录，写入：

- `collections/<collection_id>/tex/<subcollection_id>/questions.jsonl`

抽取要求：

- 生成稳定 `question_id`
- 保留 `collection_id` / `subcollection_id` / `paper_id` / `question_no`
- 提取 `question_type`
- 提取 `source_file` / `source_anchor`
- 提取题目 LaTeX 原文片段
- 不写个人标注字段

输出应贴合 `question_core` 文件 schema，不依赖数据库写入。
