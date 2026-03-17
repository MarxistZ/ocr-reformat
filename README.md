# OCR Reformat

这是一个以 `collection` 为核心的教辅/试卷重排与题库归档仓库。

当前目标不是只生成重排 PDF，而是围绕：

- OCR 后文本重排
- `tex` 结构化维护
- 题目级索引
- 数据库驱动的个人标注系统

建立一套可复用的资料整理流程。

核心文档：

- [系统规范](/home/ray/lixiang_gaokao/docs/SYSTEM_SPEC.md)
- [数据库结构](/home/ray/lixiang_gaokao/docs/DB_SCHEMA.md)
- [exam-zh 写作协议](/home/ray/lixiang_gaokao/docs/EXAM_ZH_AUTHORING_CONTRACT.md)
- [exam-zh 使用手册](/home/ray/lixiang_gaokao/docs/EXAM_ZH.md)
- [当前计划](/home/ray/lixiang_gaokao/plan.md)

当前主数据位于：

- [collections](/home/ray/lixiang_gaokao/collections)

当前已补齐的基础功能：

- `automation/question_indexing.py`
  - 提供可复用的 parser core、`exam-zh` adapter 和顶层 CLI
  - `index` 子命令在严格校验 `metainfo.yaml` 后，从 `paper*.tex` 生成 `questions.jsonl`
  - `sync` 子命令初始化或更新 SQLite，并同步 `collections / subcollections / question_core`

当前职责边界：

- 重排 agent 负责生成 `main.tex`、`paper*.tex`、`metainfo.yaml`、`RISKS.md`
- `questions.jsonl` 只由 `automation/question_indexing.py index` 生成
- `metainfo.yaml` 虽由 agent 生成，但会被 Python 脚本按协议严格校验

常用命令：

```bash
python3 automation/question_indexing.py index --collection GK_MATH_2026_10YREAL_LXS
python3 automation/question_indexing.py sync --collection GK_MATH_2026_10YREAL_LXS
```

默认数据库位置：

- `db/annotation.sqlite3`
