# EXAM_ZH

本文件是仓库内的 `exam-zh` 使用手册速查版。

定位：

- 比 [EXAM_ZH_AUTHORING_CONTRACT.md](/home/ray/lixiang_gaokao/docs/EXAM_ZH_AUTHORING_CONTRACT.md) 更完整
- 但仍然不是 `exam-zh` 官方完整手册的替代品
- 重点覆盖当前仓库 OCR 重排最常见的排版写法

建议查阅顺序：

1. 先看 [EXAM_ZH_AUTHORING_CONTRACT.md](/home/ray/lixiang_gaokao/docs/EXAM_ZH_AUTHORING_CONTRACT.md)
2. 如果协议文档信息不足，再看本文件
3. 若仍不够，再看 `third_party/exam-zh/README.md` 和示例

## 1. 最小文档结构

```tex
\documentclass{exam-zh}

\examsetup{
  paren/show-paren = true,
}

\title{2024 年普通高等学校招生全国统一考试}
\subject{数学}

\begin{document}
\maketitle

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

## 2. 常用环境

### 2.1 `question`

用于：

- 选择题
- 多选题
- 填空题
- 其他非解答题

常见参数：

- `index`
- `points`
- `show-points`
- `show-answer`

示例：

```tex
\begin{question}[index = 5]
  题干 \paren
  \begin{choices}
    \item A
    \item B
    \item C
    \item D
  \end{choices}
\end{question}
```

### 2.2 `problem`

用于：

- 解答题
- 证明题
- 计算题

常见参数：

- `index`
- `points`
- `show-points`

示例：

```tex
\begin{problem}[index = 17, points = 12]
  已知……
\end{problem}
```

### 2.3 `solution`

用于展示答案或解答。

示例：

```tex
\begin{solution}
  解答内容。
\end{solution}
```

当前仓库说明：

- `solution` 可用，但不是抽题协议的主结构
- 若题目只需要题干，不必强行补 `solution`

## 3. 常用命令

### 3.1 `\paren`

用于选择题括号。

示例：

```tex
题干 \paren
```

带答案示例：

```tex
\paren[B]
```

### 3.2 `\fillin`

用于填空横线。

示例：

```tex
\fillin[width = 6em][]
```

带答案示例：

```tex
\fillin[$1$]
```

注意：

- 如果答案里有复杂中括号，优先用额外花括号保护

### 3.3 `choices`

用于选择题选项。

示例：

```tex
\begin{choices}
  \item A
  \item B
  \item C
  \item D
\end{choices}
```

常用可选参数：

- `columns`
- `label-pos`
- `label`

示例：

```tex
\begin{choices}[label-pos = top-left, columns = 2]
  \item 选项 A
  \item 选项 B
  \item 选项 C
  \item 选项 D
\end{choices}
```

## 4. 常用 `\examsetup`

示例：

```tex
\examsetup{
  paren/show-paren = true,
  paren/show-answer = false,
  fillin/show-answer = false,
  solution/show-solution = show-stay,
}
```

常见可调项：

- `paren/show-paren`
- `paren/show-answer`
- `fillin/show-answer`
- `solution/show-solution`
- `choices/...`
- `page/...`
- `sealline/...`

适用建议：

- 日常题库重排优先只改必要项
- 不要一开始就大幅改全局样式

## 5. 数学与图形

推荐数学常数：

```tex
\eu \qquad \iu \qquad \uppi
```

图片示例：

```tex
\begin{center}
  \includegraphics[max width=0.2\textwidth]{foo.jpg}
\end{center}
```

建议：

- 统一使用标准 `\includegraphics`
- 图片路径尽量稳定，不要一边重排一边重命名

## 6. 页面控制

`exam-zh` 本身负责题目样式，不负责你仓库的题库分页策略。

当前仓库建议：

- 解答题一题一页
- 压轴题前尽量预留半页左右空白

优先做法：

```tex
\ProblemPageBreak
```

如果当前 collection 没有定义这个本地宏，再退回：

```tex
\clearpage
```

## 7. 与本仓库协议的关系

必须记住：

- 本文件是“怎么用 `exam-zh`”
- [EXAM_ZH_AUTHORING_CONTRACT.md](/home/ray/lixiang_gaokao/docs/EXAM_ZH_AUTHORING_CONTRACT.md) 是“仓库要求你必须怎么写”

冲突时以协议文档为准。
