# Plan

本文件记录当前系统的实现路线和后续待办。

它不是稳定规范文件；稳定规范见：

- [SYSTEM_SPEC.md](/home/ray/lixiang_gaokao/docs/SYSTEM_SPEC.md)
- [DB_SCHEMA.md](/home/ray/lixiang_gaokao/docs/DB_SCHEMA.md)

## 当前目标

在现有 `collection -> subcollection -> tex` 结构上，补齐题目索引与数据库驱动的个人标注系统。

当前重点不是在线编辑 LaTeX，也不是复杂检索，而是：

- 从 `paper*.tex` 稳定抽题
- 把题目同步进数据库
- 提供一个低摩擦的每日标注入口

## 已完成

1. 仓库已迁移为 `collection` 结构
2. `gaokao_math_10y` 已整理到 `collections/gaokao_math_10y/`
3. `tex/<subcollection>/` 已具备：
   - `main.tex`
   - `paper*.tex`
   - `metainfo.yaml`
   - `questions.jsonl`
   - `RISKS.md`
4. 数据库第一版 schema 已建立：
   - `collections`
   - `subcollections`
   - `question_core`
   - `question_annotation`

## 待实现模块

### 1. Question Extraction

目标：

- 从 `collections/<collection_id>/tex/<subcollection_id>/paper*.tex` 中抽取题目基础信息

输出：

- `questions.jsonl`
- 后续用于同步数据库的结构化记录

要求：

- 先做规则驱动抽取
- 保证 `question_id` 稳定
- 能提取 LaTeX 原文片段

### 2. Sync To DB

目标：

- 将 collection / subcollection / question core 信息同步到数据库

要求：

- `question_core` 可反复 upsert
- 不覆盖 `question_annotation`

### 3. Annotation API

目标：

- 提供一个极简后端接口给前端使用

至少支持：

- 列出 collections
- 列出 subcollections
- 列出 papers
- 列出某卷 questions
- 更新 `question_annotation`

### 4. Annotation Frontend

目标：

- 提供一个实用的日常标注页面

要求：

- 选择 collection / subcollection / paper
- 显示题目列表
- 点击后显示题目 LaTeX 原文
- 修改 `status / tags / note / importance`

## 当前约束

- 前端不做实时排版预览
- 不做在线 LaTeX 编辑器
- 不做复杂协作
- 不做复杂检索
- 当前优先 SQLite

## 建议顺序

1. 实现 `index_questions.py`
2. 实现 `sync_questions_to_db.py`
3. 实现最小 API
4. 实现最小前端
5. 再考虑检索、页码映射、截图预览

