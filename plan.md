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
2. `GK_MATH_2026_10YREAL_LXS` 已整理到 `collections/GK_MATH_2026_10YREAL_LXS/`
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
5. 顶层题目索引 CLI 已落地：
   - `index` 负责严格校验 `metainfo.yaml` 并生成 `questions.jsonl`
   - `sync` 负责建表并同步 `collections / subcollections / question_core`
6. `GK_MATH_2026_10YREAL_LXS/prompts/` 已改为共享模板 + 年份薄实例

## 待实现模块

### 1. Annotation API

目标：

- 提供一个极简后端接口给前端使用

至少支持：

- 列出 collections
- 列出 subcollections
- 列出 papers
- 列出某卷 questions
- 更新 `question_annotation`

### 2. Annotation Frontend

目标：

- 提供一个实用的日常标注页面

要求：

- 选择 collection / subcollection / paper
- 显示题目列表
- 点击后显示题目 LaTeX 原文
- 修改 `status / tags / note / importance`

### 3. 可选增强

目标：

- 在不破坏现有稳定协议的前提下补强体验

候选项：

- 检索
- 页码映射
- 截图预览
- 更细粒度的资源索引

## 当前约束

- 前端不做实时排版预览
- 不做在线 LaTeX 编辑器
- 不做复杂协作
- 不做复杂检索
- 当前优先 SQLite

## 建议顺序

1. 实现最小 API
2. 实现最小前端
3. 再考虑检索、页码映射、截图预览
