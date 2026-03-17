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

- `collection_id`: `GK_MATH_2026_10YREAL_LXS`
- `subcollection_key`: `year`
- 模板：`exam-zh`
- 写作协议：`exam-zh` 仓库子协议，见 [EXAM_ZH_AUTHORING_CONTRACT.md](/home/ray/lixiang_gaokao/docs/EXAM_ZH_AUTHORING_CONTRACT.md)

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

仓库使用 `tex/` 表达正式可维护的 LaTeX 源码层。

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
        source.pdf
      ocr/
        source.tex
        subcollections/
      assets/
        images/
      manifests/
    prompts/
      reformat-*.md
      review.md
    scripts/
      *.py
      *.sh
    tex/
      <subcollection_id>/
      ...
    dist/
      *.pdf
    logs/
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
- `metainfo.yaml` 由重排 agent 生成，但必须满足共享协议并通过脚本校验
- `questions.jsonl` 用于题目级索引，且只由索引脚本生成

### `dist/`

最终交付物，例如 `2016.pdf`。

### `prompts/`

collection 专属 prompt。

- `reformat-<subcollection>.md`
- `review.md`

全局 prompt 模板位于：

- `automation/prompt-templates/reformat.md`
- `automation/prompt-templates/review.md`
- `automation/prompt-templates/annotate.md`

其中：

- `reformat` 用于 OCR 重排
- `review` 用于共享质检
- `annotate` 用于标注交互层设计与约束

对于 `template: exam-zh` 的 collection，重排产物还必须满足：

- [EXAM_ZH_AUTHORING_CONTRACT.md](/home/ray/lixiang_gaokao/docs/EXAM_ZH_AUTHORING_CONTRACT.md)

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
3. 将 OCR 内容整理为 LaTeX 或其他可结构化文本
4. 通过 LLM 重排到 `tex/`，生成 `main.tex`、`paper*.tex`、`metainfo.yaml`、`RISKS.md`
5. 进行人工审阅（交互式），修正明显结构问题和 OCR 问题
6. 按 collection 自己的处理流生成交付物，例如 PDF
7. 从 `paper*.tex` 抽取题目基础记录
8. 将题目同步进数据库
9. 通过前端对题目进行人工标注

说明：

- 第 4 步中的 `metainfo.yaml` 由 agent 生成，但必须通过 Python 严格校验
- 第 7 步生成 `questions.jsonl`，不要求 LLM 直接维护题目索引文件
- 第 6 步的实现方式是 collection-specific 的
- 不同类型资料可以有不同的编译、导出、构建或整理流程
- 系统规范只要求“能从结构化 `tex` / 文本进入可交付产物与可抽取元信息阶段”，不规定统一命令或统一脚本接口

## 当前不做的事情

当前系统规范不要求：

- 在线 LaTeX 编辑器
- 实时排版预览
- 复杂协作系统
- 复杂检索系统

这些可以后续扩展，但不属于当前稳定规范的一部分。
