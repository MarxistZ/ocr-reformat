# System Spec

本文件定义当前仓库的稳定系统规范。

它只描述长期有效的系统设计，不记录当前开发进度、迁移进度或实现路线。

## 目标

仓库围绕可复用的 `collection -> subcollection -> question` 结构组织，用于管理教辅、试卷、讲义等 OCR 后重排资料。

系统同时服务两类目标：

1. 文件层整理
   - OCR 文本重排
   - `tex` 结构化维护
   - PDF 构建
2. 题库层整理
   - 题目级索引
   - 数据库驱动的题目标注
   - 后续检索和回顾准备

对当前主 collection：

- `collection_id`: `gaokao_math_10y`
- `subcollection_key`: `year`
- 模板：`exam-zh`

## 核心概念

### Collection

一个 `collection` 表示一整套资料，例如：

- 一本十年真题汇编
- 一本高考复习讲义
- 一本章节练习册

### Subcollection

一个 `subcollection` 表示 collection 下的独立处理单元，例如：

- 某一年
- 某一章
- 某一册
- 某一组卷

### Question

`question` 是后续题库系统中的最小对象。

每道题都需要：

- 稳定 ID
- 可定位到对应 `paper*.tex`
- 可抽取进 `questions.jsonl`
- 可同步到数据库

## 设计原则

### 1. 文件层与数据库层分离

文件层负责保存正式内容资产：

- 原始 OCR 文本
- 重排后的 `tex`
- 编译后的 `pdf`
- 元信息
- 风险记录

数据库层负责保存结构化索引和个人标注。

因此：

- 前端不直接改 `paper*.tex`
- 文件负责定位、校验、回溯
- 数据库负责交互和标注状态

### 2. `tex` 是正式维护层

仓库不再使用泛化的 `work/` 命名，而是使用 `tex/` 表达正式可维护的 LaTeX 源码层。

### 3. `main.tex` 只做装配

`main.tex` 只负责：

- 导言区
- 公共宏
- 目录
- `\input{paper*.tex}`

正文必须进入 `paper*.tex`。

### 4. Question Core 可重建，Annotation 不可重建

后续系统中的题目信息分两层：

- `question_core`
  - 来自 `paper*.tex`、`metainfo.yaml`、collection 元信息
  - 可通过脚本重建
- `question_annotation`
  - 来自人工标注
  - 不应在重建时被覆盖

## 目录规范

```text
collections/
  <collection_id>/
    collection.meta.yaml
    sources/
      original/
      ocr/
        master.tex
        subcollections/
      assets/
        images/
      manifests/
    prompts/
      reformat-2016.md
      ...
      reformat-2024.md
      review.md
    scripts/
      split_collection.py
      build_subcollection.sh
      launch_collection_agents.sh
      stop_collection_agents.sh
      index_questions.py
    tex/
      <subcollection_id>/
      ...
    dist/
    logs/
      agents/
```

## 文件职责

### `sources/`

原始事实层。

- `original/`：原始 PDF
- `ocr/`：OCR 后原文与按子单元切分的原稿
- `assets/`：图片等素材
- `manifests/`：OCR 检查清单、修订清单、来源说明

### `tex/<subcollection>/`

最终可维护源码层。

每个子单元目录必须具备：

- `main.tex`
- `paper1.tex` 到 `paperN.tex`
- `metainfo.yaml`
- `questions.jsonl`
- `RISKS.md`

约束：

- `main.tex` 只做导言、目录、公共宏、`\input`
- 正文必须写在 `paper*.tex`
- `questions.jsonl` 用于题目级索引

### `dist/`

最终交付物，例如 `2016.pdf`。

### `prompts/`

collection 专属 prompt。

- `reformat-<subcollection>.md`
- `review.md`

### `scripts/`

collection 专属脚本层。

这些脚本绑定具体 collection 的路径和规则，因此默认应存放在：

- `collections/<collection_id>/scripts/`

只有真正跨 collection 复用的代码，才应提升为顶层公共模块。

## 关键路径约定

- 子单元主文件：
  - `collections/<collection_id>/tex/<subcollection_id>/main.tex`
- 子单元原始 OCR：
  - `collections/<collection_id>/sources/ocr/subcollections/<subcollection_id>.tex`
- 最终 PDF：
  - `collections/<collection_id>/dist/<subcollection_id>.pdf`
- 图片资源相对路径：
  - 从 `tex/<subcollection_id>/main.tex` 出发统一使用 `../../sources/assets/images/`

## 构建约定

统一脚本：

```bash
collections/<collection_id>/scripts/build_subcollection.sh <subcollection> [collection_id]
```

对当前 collection，例如：

```bash
collections/gaokao_math_10y/scripts/build_subcollection.sh 2024
```

## `tex/<subcollection>/` 必备文件

每个子单元目录必须具备：

```text
tex/<subcollection_id>/
  main.tex
  paper*.tex
  metainfo.yaml
  questions.jsonl
  RISKS.md
```

## 运行流程

当前系统的稳定流程是：

1. 扫描 / OCR
2. 将 OCR 结果整理进 `sources/`
3. 在 `tex/` 中重排为结构化 LaTeX
4. 构建生成 `dist/` PDF
5. 从 `paper*.tex` 抽取题目基础记录
6. 将题目同步进数据库
7. 通过前端对题目进行人工标注

## 当前不做的事情

当前系统规范不要求：

- 在线 LaTeX 编辑器
- 实时排版预览
- 复杂协作系统
- 复杂检索系统

这些可以后续扩展，但不属于当前稳定规范的一部分。
