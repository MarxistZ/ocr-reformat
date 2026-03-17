# DB Schema

本文件定义题目标注系统的第一版 SQLite 结构。

目标：

- 轻量
- 可直接服务前端标注
- 不过度设计
- 仍保留后续扩展空间

当前只设计 4 张表：

1. `collections`
2. `subcollections`
3. `question_core`
4. `question_annotation`

不包含：

- 日志表
- 标签字典表
- 知识点树表
- PDF 页码映射表

这些后续如有必要再加。

数据库 schema 文件位置：

- [schema.sql](/home/ray/lixiang_gaokao/db/schema.sql)

---

## 1. 设计原则

### 1.1 文件层和数据库层分开

文件层保存正式内容资产：

- `tex`
- `pdf`
- `metainfo`

数据库层保存：

- collection 信息
- subcollection 信息
- question 基础记录
- question 个人标注

### 1.2 `question_core` 可重建

`question_core` 的字段应尽量来自：

- `paper*.tex`
- `metainfo.yaml`
- collection 元信息
- `questions.jsonl` 只是上述信息经索引脚本归一化后的中间产物

它是“结构化事实层”，理论上可以通过脚本重新抽取和同步。

### 1.3 `question_annotation` 不重建

`question_annotation` 保存你的日常学习记录，例如：

- 状态
- 标签
- 备注
- 重要程度
- 复习信息

这些数据只能人工维护，不能在重建 `question_core` 时被覆盖。

---

## 2. `collections`

用途：

- 让前端和脚本明确有哪些 collection
- 保存 collection 级元信息

字段：

- `collection_id`
  - 主键
  - 例如 `GK_MATH_2026_10YREAL_LXS`
- `title`
  - collection 标题
- `subject`
  - 学科
  - 例如 `math`
- `stage`
  - 学段
  - 例如 `senior_high`
- `template`
  - 例如 `exam-zh`
- `source_type`
  - 例如 `ocr_latex`
- `subcollection_key`
  - 例如 `year`
- `root_path`
  - collection 根路径
- `created_at`
- `updated_at`

说明：

- 这张表很薄，主要是为了避免前端完全靠扫文件系统生成一级导航

---

## 3. `subcollections`

用途：

- 保存 collection 下的子单元信息
- 对应当前项目里的 `2016`、`2024`、`2025`

字段：

- `subcollection_pk`
  - 主键
  - 推荐形式：`<collection_id>/<subcollection_id>`
- `collection_id`
  - 所属 collection
- `subcollection_id`
  - 子单元标识，例如 `2024`
- `title`
  - 子单元标题
- `entry_tex`
  - 对应 `main.tex`
- `output_pdf`
  - 对应输出 PDF 路径
- `sort_order`
  - 用于排序
- `created_at`
- `updated_at`

说明：

- `subcollection_id` 不在全局范围内唯一，因此单独保留 `subcollection_pk`
- 同时约束 `(collection_id, subcollection_id)` 唯一

---

## 4. `question_core`

用途：

- 保存题目的基础客观信息
- 支撑题目定位
- 支撑后续前端展示原题
- 为后续检索做准备

字段：

- `question_id`
  - 主键
  - 推荐形式：`<collection>/<subcollection>/<paper>/q<no>`
- `collection_id`
- `subcollection_id`
- `paper_id`
  - 例如 `paper1`
- `question_no`
  - 原题号，保留为文本
- `question_type`
  - 例如 `choice`、`fillin`、`problem`
- `source_file`
  - 对应 tex 文件
- `source_anchor`
  - 题目锚点
- `latex_source`
  - 题目 LaTeX 原文片段
- `subject`
  - 学科
- `stage`
  - 学段
- `origin_type`
  - 来源类型，例如 `exam`、`mock`、`workbook`
- `year`
  - 有年份时填写
- `curriculum`
  - 可选课程体系字段
- `paper_title`
  - 例如“全国甲卷”
- `asset_refs_json`
  - 题目关联图片/表格资源
- `extra_meta_json`
  - 预留扩展信息
- `created_at`
- `updated_at`

说明：

- 这张表是“结构化事实层”
- `latex_source` 当前阶段保留在库中，便于前端直接显示原题内容
- `asset_refs_json` 和 `extra_meta_json` 使用 JSON 字符串，避免一开始拆太多表

---

## 5. `question_annotation`

用途：

- 保存题目的个人学习标注
- 这是前端每日主要读写的表

字段：

- `question_id`
  - 主键，同时外键关联 `question_core`
- `status`
  - 当前状态
  - 默认 `new`
- `tags_json`
  - 个人标签数组
- `knowledge_tags_json`
  - 知识点标签数组
  - 用于按知识点检索相关题目
- `method_tags_json`
  - 方法标签数组
  - 用于按解题方法检索相关题目
- `teaching_usage_json`
  - 教学用途标签数组
  - 例如 `课堂例题`、`课后巩固`、`专题突破`
- `note`
  - 备注、评语、注意事项
- `importance`
  - 0-5
- `difficulty`
  - 1-5，可为空
  - 用于主观难度判断
- `is_typical`
  - 是否为典型题
- `mastery`
  - 默认 `unknown`
- `review_count`
  - 复习次数
- `last_reviewed_at`
- `next_review_at`
- `mistake_types_json`
  - 错误类型数组
- `is_starred`
  - 是否收藏
- `created_at`
- `updated_at`

说明：

- 这张表不应在同步 `question_core` 时被覆盖
- 当前阶段将知识点、方法、教学用途仍保留在 annotation 层
- 当前阶段不单独拆标签表、错因表、知识点树表，保持简单

---

## 6. 为什么现在就保留 `collections` / `subcollections`

虽然系统核心是题目，但仍建议保留这两张表。

原因：

- 前端选择器需要 collection / subcollection 层级
- 不能只依赖 `question_core` 反推导航
- 某个 subcollection 还未抽题时，也应该能被前端和脚本识别
- 以后扩展多个 collection 时更稳

因此：

- `collections` / `subcollections` 很轻
- 但值得现在就建

---

## 7. 为什么暂时不做更多表

当前阶段不做以下拆分：

- `question_tag` 关联表
- `mistake_type` 字典表
- `annotation_log`
- `knowledge_point` 树表

原因：

- 当前只有个人使用场景
- 每日标注优先级高于复杂关系设计
- JSON 字段已经足够支撑第一版

等到真正开始做复杂检索、统计、推荐时，再考虑拆表。

---

## 8. 当前推荐的同步职责

后续建议的数据流：

1. `automation/question_indexing.py index --collection <collection_id>`
   - 从 `paper*.tex` 抽出 `question_core` 记录
2. `automation/question_indexing.py sync --collection <collection_id>`
   - upsert `collections`
   - upsert `subcollections`
   - upsert `question_core`
   - 不覆盖 `question_annotation`
3. 前端
   - 查询 `question_core + question_annotation`
   - 修改只写 `question_annotation`

这保证：

- core 可重建
- annotation 可长期积累
