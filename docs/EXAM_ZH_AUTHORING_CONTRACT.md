# exam-zh Authoring Contract

本文件定义仓库在 `exam-zh` 模板之上的写作协议。

目标不是修改第三方模板，而是约束“本仓库如何使用 `exam-zh`”，使后续 Python 抽题稳定可复用。

说明：

- 本文件不是 `exam-zh` 的完整显示/排版使用手册
- 本文件只定义本仓库为了“稳定重排 + 稳定抽题”所要求的最小强约束
- 本文件优先提供“最常用、最该照抄”的写法
- 如果本文件信息不足，再参照：
  - [EXAM_ZH.md](/home/ray/lixiang_gaokao/docs/EXAM_ZH.md)
  - `third_party/exam-zh/README.md`

## 1. 适用范围

当前协议适用于：

- 以 `template: exam-zh` 声明的 collection
- OCR 重排后写入 `collections/<collection_id>/tex/<subcollection_id>/` 的 `paper*.tex`
- 同目录下由 agent 生成的 `metainfo.yaml`

## 2. 必须满足的结构

### 2.1 `paper*.tex` 顶部结构

每个 `paper*.tex` 必须包含：

1. 顶层锚点：

```tex
\hypertarget{paper:<subcollection_id>:<paper_no>}{}
```

2. 标题宏：

```tex
\PaperTitle
  {<paper title>}
  {<paper subtitle>}
```

说明：

- `\PaperTitle` 是正式协议的一部分
- parser 会验证其存在
- `paper title` 用于人工展示和抽取校验

### 2.2 大题分区

大题标题必须使用：

```tex
\section*{...}
```

parser 会将最近的 `\section*{...}` 作为题目的 `section_title`。

### 2.3 题目环境

只允许以下环境作为正式题目边界：

```tex
\begin{question}[index = 1]
...
\end{question}
```

```tex
\begin{problem}[index = 15, points = 17]
...
\end{problem}
```

要求：

- `question` 和 `problem` 都必须显式提供 `index`
- `problem` 可选提供 `points`
- 不依赖注释、不依赖自然文本猜题号

### 2.4 资源引用

图片等资源必须使用标准 LaTeX 引用：

```tex
\includegraphics{...}
```

parser 会从题目 LaTeX 原文中提取资源路径。

### 2.5 `metainfo.yaml`

`metainfo.yaml` 仍然由重排 agent 生成，但它不是自由文本，而是受强约束的结构化产物。

最小固定字段：

```yaml
id: <subcollection_id>
collection_id: <collection_id>
title: <subcollection title>
entry: main.tex
papers:
  - id: paper1
    title: "卷 1：..."
    file: paper1.tex
question_index: questions.jsonl
risks_file: RISKS.md
output_pdf: ../../dist/<subcollection_id>.pdf
```

要求：

- `id` 必须等于当前子单元目录名
- `collection_id` 必须等于当前 collection id
- `entry` 固定为 `main.tex`
- `question_index` 固定为 `questions.jsonl`
- `risks_file` 固定为 `RISKS.md`
- `output_pdf` 固定为 `../../dist/<subcollection_id>.pdf`
- `papers[*].id`、`papers[*].file`、`papers[*].title` 必须与实际 `paper*.tex` 一一对应
- `papers[*].title` 是导航标题，推荐形式如 `卷 3：北京卷`
- 后续 Python 脚本会校验该文件，但不会自动替 agent 修正

## 3. 常用排版用法

本节不追求全面，只覆盖当前仓库最常用的 `exam-zh` 写法。

### 3.1 最小骨架

```tex
\documentclass{exam-zh}

\examsetup{
  paren/show-paren = true,
}

\begin{document}

\section*{一、选择题}

\begin{question}[index = 1]
  题干 \paren
  \begin{choices}
    \item A
    \item B
    \item C
    \item D
  \end{choices}
\end{question}

\section*{二、填空题}

\begin{question}[index = 2]
  题干 \fillin[width = 6em][] 。
\end{question}

\section*{三、解答题}

\begin{problem}[index = 3, points = 12]
  题干。
\end{problem}

\end{document}
```

### 3.2 选择题

常用结构：

```tex
\begin{question}[index = 1]
  题干 \paren
  \begin{choices}
    \item 选项 A
    \item 选项 B
    \item 选项 C
    \item 选项 D
  \end{choices}
\end{question}
```

常用约定：

- 单选、多选都使用 `question` 环境
- 选项使用 `choices`
- 选择括号使用 `\paren`

### 3.3 填空题

常用结构：

```tex
\begin{question}[index = 12]
  题干 \fillin[width = 6em][] 。
\end{question}
```

常用约定：

- 填空题仍使用 `question`
- 填空横线使用 `\fillin`
- 常用宽度可写为 `width = 6em`、`8em` 等

### 3.4 解答题

常用结构：

```tex
\begin{problem}[index = 17, points = 12]
  题干。
\end{problem}
```

常用约定：

- 解答题使用 `problem`
- 分值优先显式写入 `points`
- 需要分页时，优先使用仓库在 `main.tex` 中已定义的局部分页宏；若未定义，再使用标准分页命令

### 3.5 解答或答案

如果需要保留答案或解答，可使用：

```tex
\begin{solution}
  解答内容。
\end{solution}
```

说明：

- `solution` 主要用于显示答案或给后续整理留解答区
- 题库抽取当前不依赖 `solution` 作为核心结构

### 3.6 常用全局设置

常见设置入口：

```tex
\examsetup{
  paren/show-paren = true,
  fillin/show-answer = false,
  solution/show-solution = show-stay,
}
```

常见用途：

- `paren/show-paren`：控制选择题括号
- `fillin/show-answer`：控制填空题是否显示答案
- `solution/show-solution`：控制解答是否显示

### 3.7 常用数学与素材写法

常用数学常数：

```tex
\eu \qquad \iu \qquad \uppi
```

图片引用：

```tex
\includegraphics[max width=0.2\textwidth]{foo.jpg}
```

### 3.8 当前仓库推荐的分页写法

对于解答题分页，优先遵循 collection 已定义的本地宏，例如：

```tex
\ProblemPageBreak
```

如果当前 collection 没有定义本地宏，再退回标准命令：

```tex
\clearpage
```

## 4. 字段来源约定

### 4.1 来自 TeX 的字段

- `paper_id`
- `question_no`
- `question_type`
- `source_file`
- `source_anchor`
- `latex_source`
- `asset_refs`
- `section_title`

### 4.2 来自 metadata 的字段

`collection.meta.yaml` 必须提供：

- `subject`
- `stage`
- `origin_type`

`metainfo.yaml` 负责提供：

- `subcollection_id`
- `paper` 列表
- `paper title`
- `output_pdf`

其中：

- `metainfo.yaml` 由 agent 生成
- 但其固定字段和 `papers[*]` 会被 Python 严格校验
- `paper title` 允许是简短导航标题，不要求与 `\PaperTitle` 的长标题完全相同

### 4.3 由 Python 生成的字段

- `question_id`

`question_id` 格式固定为：

```text
<collection_id>/<subcollection_id>/<paper_id>/q<question_no>
```

其中 `question_no` 会做安全归一化，不由 LLM 自由生成主键。

## 5. 不推荐的做法

以下内容不作为正式机器协议：

- 注释中的结构标记
- 依赖自然语言推断题号
- 让 LLM 直接输出完整 `question_core`
- 修改 `third_party/exam-zh` 源码以适配解析器

注释只用于：

- OCR 风险说明
- 人工复核提示
- 无法恢复内容说明

## 6. 失败条件

以下情况应视为协议违规，并由 parser 直接报错：

- `paper*.tex` 缺少顶层 `\hypertarget`
- `paper*.tex` 缺少 `\PaperTitle`
- 题目环境缺少 `index`
- 使用协议外的题目边界表达方式
- `metainfo.yaml` 缺少固定字段
- `metainfo.yaml` 中的 `papers[*]` 与实际 `paper*.tex` 不一致

## 7. 实现原则

- 解析器只解析协议内写法，不猜自由格式
- collection-specific 差异只允许出现在 metadata 和轻量 adapter 中
- 不引入 legacy compatibility mode
