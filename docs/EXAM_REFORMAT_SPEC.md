# 高考数学试卷重排执行规范

本文件是整个项目的统一执行手册。
任何后续 agent 即使没有历史对话上下文，也应仅凭本文件理解项目目标、目录结构、标准流程、交付要求和风险处理方式。

---

## 1. 项目背景

项目目标是将一本“十年高考数学真题汇编”的 LaTeX 大文件，拆分为按年份组织的真题试卷，并使用 `exam-zh` 模板重新排版，最终得到 10 个独立 PDF。

原始资料并不干净：

- 原始大文件同时包含真题、附录、参考答案和解析。
- 同一年通常包含多张试卷，例如全国卷、北京卷、天津卷、上海卷等。
- 原始文本来自抽取/OCR，存在错字、断行、题干错位、公式杂糅、图片位置不理想等问题。

因此本项目不是简单“换模板”，而是一个持续的“抽取 + 清洗 + 重排 + 校对 + 风险记录”流程。

---

## 2. 最终目标

每个年份都应形成一套可维护、可继续精修的 `exam-zh` 版本，满足以下要求：

- 真题与答案解析分离。
- 试卷按年份独立组织。
- 同一年内部按卷拆分。
- 卷首层级清楚。
- 图片、表格、题号、题型结构正确。
- 版式适合电子书写与批注。
- 最终输出为 `dist/yearly-pdf/<year>.pdf`。
- 后续 agent 可以逐年接力，而不需要重新理解整个项目。

---

## 3. 标准目录结构

整个仓库统一采用下面的结构维护，不要再把不同阶段的文件混放在根目录。

```text
docs/
  EXAM_REFORMAT_SPEC.md

assets/
  images/

sources/
  master/
    gaokao_math_10y_original.tex
    gaokao_math_10y_original.pdf
  yearly-raw/
    2016.tex
    ...
    2025.tex
    README.md

work/
  yearly-examzh/
    2025/
      main.tex
      paper1.tex
      paper2.tex
      paper3.tex
      paper4.tex
      paper5.tex
      RISKS.md

dist/
  yearly-pdf/
    2025.pdf

build/
  legacy-master/
    gaokao_math_10y_original.aux
    gaokao_math_10y_original.log
    gaokao_math_10y_original.out
    gaokao_math_10y_original.synctex.gz

third_party/
  exam-zh/

scripts/
  split_year_exams.py
```

### 3.1 目录职责

- `docs/`：项目规范和协作文档。
- `assets/`：图片等共享静态资源。
- `sources/master/`：原始总源文件和原始整本 PDF。
- `sources/yearly-raw/`：按年份抽取后的原始稿。
- `work/yearly-examzh/`：按年份组织的 `exam-zh` 工作稿。
- `dist/yearly-pdf/`：最终交付 PDF。
- `build/`：历史编译副产物与临时构建产物。
- `third_party/`：外部模板、第三方代码。

### 3.2 命名原则

- 原始总源统一使用 ASCII 名称：
  - `sources/master/gaokao_math_10y_original.tex`
  - `sources/master/gaokao_math_10y_original.pdf`
- 每年抽取稿统一命名为：
  - `sources/yearly-raw/<year>.tex`
- 每年工作目录统一命名为：
  - `work/yearly-examzh/<year>/`
- 每年工作目录中的固定文件名为：
  - `main.tex`
  - `paper1.tex`
  - `paper2.tex`
  - `paper3.tex`
  - `paper4.tex`
  - `paper5.tex`
  - `RISKS.md`
- 最终 PDF 统一命名为：
  - `dist/yearly-pdf/<year>.pdf`

说明：

- 分卷文件不再带年份前缀，因为年份已由目录本身表达。
- 风险文件统一命名为 `RISKS.md`，避免根目录出现大量 `<year>_RISKS.md`。
- `paper1.tex` 到 `paperN.tex` 是正文文件，`main.tex` 不是正文文件。

---

## 4. 文件职责分离

### 4.1 原始稿与重排稿职责分离

- `sources/yearly-raw/` 只存放按年份抽取的原始真题稿。
- `work/yearly-examzh/` 只存放重排后的 `exam-zh` 工作稿。
- `dist/yearly-pdf/` 只存放编译后的交付 PDF。
- **不要**在重排阶段回写 `sources/yearly-raw/`。

### 4.2 根目录保持干净

- 根目录只应保留通用目录，如 `docs/`、`sources/`、`work/`、`dist/`、`assets/`、`third_party/`、`scripts/`、`build/`。
- 不要在根目录直接堆放：
  - 某一年的 `tex`
  - 某一年的 `pdf`
  - 编译日志
  - 风险记录

### 4.3 图片与模板路径约定

- 图片统一存放在 `assets/images/`。
- 第三方模板统一存放在 `third_party/exam-zh/`。
- 在 `work/yearly-examzh/<year>/main.tex` 中，图片统一通过相对路径 `../../../assets/images/` 引用。
- 编译 `main.tex` 时，需要显式把 `third_party/exam-zh/` 作为 TeX 搜索路径。

### 4.4 主文件职责约定

- `main.tex` 只负责：
  - 导言区
  - 公共宏
  - 总说明 `notice`
  - 试卷目录
  - `\input{paper1.tex}` 到 `\input{paperN.tex}`
- `main.tex` 不得直接包含任何一张试卷的题目正文。
- 卷 1 也必须独立抽离为 `paper1.tex`，不要把卷 1 直接写在 `main.tex` 中。
- 推荐在 `main.tex` 的目录区使用超链接跳转到各卷起始位置。

---

## 5. 年份拆分规则

从总文件中抽取某年份真题时，遵守以下规则：

- 年份起点优先按类似
  - `2025 年普通高等学校招生全国统一考试`
  的标题识别。
- 出现 `附录` 时，视为真题部分结束。
- 出现 `参考答案及解析` 时，视为真题部分结束。
- 如果同一年在后文再次从“卷 1”重新开始，通常意味着进入答案解析部分，应停止提取。
- `答案见 Dxx`、目录索引、D 页码索引等，不属于重排后的试卷正文，应删去。

---

## 6. 模板与编译规则

### 6.1 模板

- 必须使用 `exam-zh`。
- 不要手动重复加载与 `exam-zh` 冲突的字体或 `unicode-math` 配置。

### 6.2 编译命令

- 优先使用 `tectonic`。
- 推荐直接使用统一脚本：

```bash
scripts/build_year_exam.sh <year>
```

- 例如 2025：

```bash
scripts/build_year_exam.sh 2025
```

- 脚本内部实际执行的核心命令为：

```bash
tectonic -Z search-path=third_party/exam-zh --outdir dist/yearly-pdf work/yearly-examzh/<year>/main.tex
```

- 由于 `tectonic` 会默认输出 `main.pdf`，脚本会在编译成功后把产物重命名为 `dist/yearly-pdf/<year>.pdf`。

### 6.3 编译策略

- 对单个年份的大批量改动，**不要每一步都编译**。
- 应先完成一批结构性修改，再统一编译。
- 统一编译后，只修：
  - 阻塞编译的错误
  - 明显破坏版面的严重问题
- 不要为了消除所有 warning 过度破坏既定版式策略。

---

## 7. 单卷排版规则

### 7.1 卷首层级

每张卷子必须作为独立卷首，而不是普通段落或与正文同级的随意标题。

卷首至少应包含：

- 卷名
- 试卷信息，例如：
  - `本试卷满分 150 分，考试时间 120 分钟。`

### 7.2 层级关系

- 卷首标题 > 大题标题 > 具体题目
- 不要让“卷标题”和“大题标题”视觉同级。
- 大题标题如：
  - `一、选择题`
  - `二、填空题`
  - `三、解答题`
  可作为正文内部层级。

---

## 8. 题型环境规则

### 8.1 必须使用的环境

- 选择题、填空题：`question`
- 解答题：`problem`
- 选择题选项：`choices`
- 填空：`\fillin`

### 8.2 题号策略

- 为减少跨卷计数冲突，建议显式设置 `index = ...`。
- 每张卷的题号应与原卷一致。

### 8.3 分卷文件策略

如果某年份卷数较多，推荐：

- 主文件 `work/yearly-examzh/<year>/main.tex` 只负责导言区、公共命令、总说明、试卷目录和 `\input` 各卷文件。
- 每张卷或每组卷使用独立子文件。

例如：

```tex
\input{paper1.tex}
\input{paper2.tex}
\input{paper3.tex}
\input{paper4.tex}
\input{paper5.tex}
```

这种方式比把所有卷直接堆在一个文件里更稳定、可读、可维护。

### 8.4 卷目导航规则

- `main.tex` 应在 `notice` 后增加“试卷目录”或等价导航区。
- 导航区至少列出：
  - 卷号
  - 卷别，例如全国一卷、北京卷、上海卷
- 导航区应尽量使用超链接，使用户可从目录直接跳转到对应卷。
- 每个 `paper*.tex` 文件起始处应设置稳定锚点，供 `main.tex` 链接。

---

## 9. 图片与表格规则

### 9.1 图片

- 图片必须保证引用有效。
- 在 `work/yearly-examzh/<year>/` 下编排时，统一通过相对 `../../../assets/images/` 引用。
- 不得破坏原题中的图形信息。

### 9.2 图文位置

- 带图题应尽量保证：
  - 题干
  - 图片
  - 小问或选项
  三者顺序自然。
- 不要把图片孤零零丢在远离题干的位置。

### 9.3 表格

- 可继续使用 `tabular`、`adjustbox`。
- 若表格已可读且稳定，不必强行改成复杂环境。

---

## 10. 留白与书写规则

这是本项目最关键的人工批注需求。

### 10.1 解答题

- 解答题必须一题一页。
- 每道解答题结束后，应补足本页剩余空间，再翻到下一页。

### 10.2 客观题压轴

- 选择题、填空题中的压轴题，或该题型最后一题，必须额外留出可书写空白。
- 留白必须是明确的版式动作，不要只依赖默认段间距。

### 10.3 设计意图

这些留白用于：

- 在电子版中书写解题过程
- 做题目批注
- 记录评注与修正

---

## 11. 数学公式排版规则

### 11.1 默认原则

- 题干中的数学表达尽可能使用行内公式。
- 不要把简单公式、函数定义、条件表达无意义地拆成陈列公式。

### 11.2 允许使用陈列公式的情况

仅在以下情况下优先使用陈列公式：

- 公式过长，行内会严重破坏版面。
- 条件本身具有“分段 / 成组 / 并列比较”的结构。
- 题目本身需要突出该表达。

### 11.3 实际执行准则

- 能收回行内的尽量收回行内。
- 但超长条件如果强行行内化反而更差，则允许改为展示结构。

---

## 12. OCR / 抽取文本处理原则

原始稿有可能存在：

- 断词
- 丢符号
- 错别字
- 标点混乱
- 图片前后错位
- 题目内容残缺

处理原则：

- 优先做最小必要修正。
- 不要过度润色题意。
- 不要在没有依据时主观补题。
- 若题意残缺，应在风险文件中显式记录。

---

## 13. 风险记录制度

每个年份都必须有显式风险记录文件：

- `work/yearly-examzh/<year>/RISKS.md`

内容至少包含：

- 当前状态
- 已知风险点
- 风险影响
- 后续处理建议

### 必须记录的风险类型

- 原始 OCR 文本疑似残缺
- 题号或题序疑似错乱
- 图片与题干对应关系不完全确定
- 编译虽然通过，但仍有非阻塞 warning
- 采用临时过渡结构，例如 `\iffalse` 保留旧内容
- 当前目录迁移或命名调整后，旧路径文档尚未完全清理

---

## 14. 推荐执行流程

下列流程适用于任何年份。

### 第 1 步：读规范

- 先读本文件 `docs/EXAM_REFORMAT_SPEC.md`
- 再读该年份已有风险文件，如果存在

### 第 2 步：确认输入与当前状态

检查：

- `sources/yearly-raw/<year>.tex`
- `work/yearly-examzh/<year>/main.tex`
- `work/yearly-examzh/<year>/paper1.tex`
- 是否已有 `paper*.tex`
- 是否已有 `RISKS.md`

### 第 3 步：确定组织方式

优先采用：

- 主文件 `work/yearly-examzh/<year>/main.tex`
- 子文件 `paper1.tex`、`paper2.tex`、`paper3.tex` ...

### 第 4 步：先做结构

优先完成：

- 卷首标题块
- 卷目导航区
- 大题分节
- `question` / `problem` / `choices` / `fillin`
- 图片路径统一
- 解答题逐题独页
- 客观题压轴留白

### 第 5 步：再做文本优化

优先处理：

- 明显断裂题干
- 明显冗余的展示公式
- 长题干中不必要的换行
- 图文关系不佳的题

### 第 6 步：统一编译

- 不要每小步都编译
- 完成一批修改后统一编译
- 只回头修真正阻塞的问题和严重版面问题

### 第 7 步：更新风险文件

- 若发现新的不确定点，必须写入 `work/yearly-examzh/<year>/RISKS.md`

### 第 8 步：交付

交付时至少说明：

- 修改了哪些文件
- 该年份是否可编译
- 当前剩余风险是什么

---

## 15. 多 agent 协作建议

本项目允许并建议多 agent 并行，但必须避免互相覆盖。

### 15.1 推荐分工方式

最安全的并行方式是按年份分工：

- agent A：2025
- agent B：2024
- agent C：2023

### 15.2 同一年内分工

若多人处理同一年，建议按卷分工，并使用独立子文件：

- `paper1.tex`
- `paper2.tex`
- `paper3.tex`
- `paper4.tex`
- `paper5.tex`

### 15.3 协作纪律

- 不要直接重写他人已经稳定的卷文件。
- 先看风险文件和主文件当前组织方式。
- 如果遇到不完整题目或高风险 OCR 问题，先记入风险文件，不要擅自猜测。

---

## 16. 编译通过后的验收标准

一个年份达到“可继续人工精修”的最低标准，应满足：

- 能成功编译出 PDF
- 图片路径全部有效
- 没有把答案解析块混入真题正文
- 单卷标题层级清楚
- 主要题型已转换为 `exam-zh` 结构
- 解答题一题一页
- 客观题压轴有明确留白
- 已有该年份风险文件
- 输出文件位于 `dist/yearly-pdf/<year>.pdf`

---

## 17. 当前基准年份

当前 2025 年已经是本项目的基准样板年份。

相关文件：

- `work/yearly-examzh/2025/main.tex`
- `work/yearly-examzh/2025/paper1.tex`
- `work/yearly-examzh/2025/paper2.tex`
- `work/yearly-examzh/2025/paper3.tex`
- `work/yearly-examzh/2025/paper4.tex`
- `work/yearly-examzh/2025/paper5.tex`
- `work/yearly-examzh/2025/RISKS.md`
- `dist/yearly-pdf/2025.pdf`

后续年份建议参考 2025 的组织方式推进，而不是重新发明一套排版结构。
