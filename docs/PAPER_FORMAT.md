# Paper Format

本文件定义仓库内 `template: exam-zh` collection 的推荐正文组织格式。

目标不是替代：

- `docs/SYSTEM_SPEC.md`
- `docs/EXAM_ZH_AUTHORING_CONTRACT.md`

而是把已经稳定下来的“`main.tex` 如何装配、`paper*.tex` 如何组织正文”的写法单独固化，方便：

- 重排 agent 统一输出
- review agent 统一检查
- 后续新 collection 直接复用

## 1. 适用范围

本规范适用于：

- `collections/<collection_id>/tex/<subcollection_id>/main.tex`
- `collections/<collection_id>/tex/<subcollection_id>/paper*.tex`

当前默认面向：

- `template: exam-zh`
- OCR 重排后的试卷/卷册型资料

## 2. 设计原则

### 2.1 `main.tex` 只做装配

`main.tex` 负责：

- 导言区与公共宏
- 统一排版设置
- 目录页
- 页脚样式
- `\input{paper*.tex}` 的装配顺序

`main.tex` 不负责：

- 题目正文
- 单卷题干与题目环境
- 将正文直接写在文件尾部

### 2.2 `paper*.tex` 只做单卷正文

每个 `paper*.tex` 负责：

- 单卷锚点
- 单卷标题
- 大题分区
- 题目环境
- 题内图片、表格、公式

不应在 `paper*.tex` 中重复定义全局页脚、全局标题或整册目录。

### 2.3 结构优先于视觉微调

优先保证：

- 卷边界稳定
- 题号稳定
- 大题标题稳定
- 后续可抽题、可校验

不优先追求：

- 局部视觉小修小补
- 任意自定义版式技巧

## 3. `main.tex` 推荐结构

### 3.1 导言区

`main.tex` 通常应包含：

- `\documentclass{exam-zh}`
- 题目内容所需宏包
- 图片路径 `\graphicspath`
- 公共数学宏
- 标题、科目等整册信息

### 3.2 公共分页宏

如无特殊原因，建议在 `main.tex` 中定义：

```tex
\newcommand{\ObjectiveScratchSpace}{\par\vspace{10\baselineskip}}
\newcommand{\ProblemPageBreak}{\par\vspace*{\fill}\clearpage}
```

用途：

- `\ObjectiveScratchSpace`：客观题段末预留作答空白
- `\ProblemPageBreak`：解答题之间分页

### 3.3 单卷标题宏

建议在 `main.tex` 中统一定义：

```tex
\newcommand{\PaperTitle}[2]{%
  \clearpage
  \begin{center}
    {\zihao{3}\bfseries \parbox{0.9\textwidth}{\centering #1}\par}
    \vspace{0.5em}
    {\zihao{-4}#2\par}
  \end{center}
  \vspace{1em}
}
```

说明：

- 具体排版细节可以调整
- 但 `\PaperTitle{标题}{副标题}` 这一调用形式建议保持稳定

### 3.4 目录项宏

建议在 `main.tex` 中统一定义目录跳转宏，例如：

```tex
\newcommand{\PaperDirectoryItem}[2]{\item \hyperlink{#1}{#2}}
```

## 4. 特殊页脚规范

### 4.1 必须使用自定义页脚

`main.tex` 必须启用自定义页脚，不应只依赖模板默认页码。

建议使用：

- `fancyhdr`
- 或效果等价的页脚方案

### 4.2 推荐页脚切换宏

建议定义：

```tex
\newcommand{\CurrentPaperFooterTitle}{}
\newcommand{\SetPaperFooterTitle}[1]{\gdef\CurrentPaperFooterTitle{#1}}
\newcommand{\ApplyPaperFooterStyle}{%
  \fancypagestyle{plain}{%
    \fancyhf{}
    \fancyfoot[C]{\small \CurrentPaperFooterTitle\ 第 \thepage\ 页（共 \pageref{LastPage}\ 页）}
  }%
  \pagestyle{plain}%
}
```

说明：

- 页脚文案可以调整
- 但“当前卷标题可切换”这一能力应保留

### 4.3 目录页与各卷正文页脚应可区分

推荐写法：

```tex
\SetPaperFooterTitle{目录}
```

以及：

```tex
\SetPaperFooterTitle{卷 1：2025 全国一卷}
\input{paper1.tex}
```

要求：

- 每个 `\input{paper*.tex}` 前，显式设置该卷页脚标题
- 不要依赖隐式状态或默认值

## 5. `main.tex` 装配顺序

推荐结构如下：

```tex
\begin{document}
\ApplyPaperFooterStyle
\maketitle

\SetPaperFooterTitle{目录}
\section*{试卷目录}
\begin{itemize}
  \PaperDirectoryItem{paper:<subcollection_id>:1}{卷 1：...}
\end{itemize}

\clearpage
\SetPaperFooterTitle{卷 1：...}
\input{paper1.tex}
\SetPaperFooterTitle{卷 2：...}
\input{paper2.tex}
\end{document}
```

要求：

- 目录先于正文
- 各卷装配顺序与 `metainfo.yaml` 中 `papers[*]` 一致

## 6. `paper*.tex` 推荐结构

### 6.1 文件开头

每个 `paper*.tex` 应从以下结构开始：

```tex
\hypertarget{paper:<subcollection_id>:<paper_no>}{}
\PaperTitle
  {<paper title>}
  {<paper subtitle>}
```

说明：

- 锚点用于目录跳转
- 标题与副标题用于卷面展示与人工校验

### 6.2 大题分区

大题标题统一使用：

```tex
\section*{一、选择题：...}
```

不要使用：

- 自然文本硬分区
- 注释代替分区
- 自定义不稳定标题命令

### 6.3 客观题

推荐写法：

```tex
\begin{question}[index = 1]
  题干 \paren
  \begin{choices}
    \item A
    \item B
    \item C
    \item D
  \end{choices}
\end{question}
```

要求：

- 必须显式写 `index`
- 选项使用 `choices`
- 客观题段末建议加入 `\ObjectiveScratchSpace`

### 6.4 填空题

推荐写法：

```tex
\begin{question}[index = 12]
  题干 \fillin[width = 6em][] 。
\end{question}
```

### 6.5 解答题

推荐写法：

```tex
\begin{problem}[index = 15, points = 13]
  题干。
\end{problem}
\ProblemPageBreak
```

要求：

- 解答题使用 `problem`
- 分值建议显式写 `points`
- 解答题之间优先使用 `\ProblemPageBreak`

## 7. 层级与职责边界

建议保持如下层级：

- 整册层：`main.tex`
- 单卷层：`paper*.tex`
- 大题层：`\section*{...}`
- 单题层：`question/problem`
- 题内素材层：图片、表格、公式、列表

不得出现：

- 在 `main.tex` 中直接写题目正文
- 在 `paper*.tex` 中重建整册目录
- 不经题目环境直接堆放题目文本

## 8. Review 应检查的重点

review 时至少检查：

- `main.tex` 是否只做装配
- 是否定义并启用了自定义页脚
- 是否在每个 `\input{paper*.tex}` 前切换页脚标题
- `paper*.tex` 是否以 `\hypertarget` 和 `\PaperTitle` 开头
- 大题标题是否统一使用 `\section*`
- 题目是否全部进入 `question/problem`
- 客观题和解答题的分页/留白宏是否统一

## 9. 与其他规范的关系

本文件补充的是“稳定写法”。

若与其他规范配合使用，优先级建议如下：

1. `docs/SYSTEM_SPEC.md`
2. `docs/EXAM_ZH_AUTHORING_CONTRACT.md`
3. `docs/PAPER_FORMAT.md`
4. collection 自己的 prompt 薄实例

若 collection 有更强的局部约束，可以在 prompt 中进一步收紧，但不应破坏本文件的层级边界。
