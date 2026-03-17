# Annotation System Walkthrough

本文件用于给后续 agent 快速建立上下文，避免在“题库标注系统”相关任务中重复解释背景。

当前阶段先不细化 `question` 字段设计，只固定：

- 问题背景
- 当前工作流
- 系统目标
- 待实现模块
- 各模块之间的数据流

---

## 1. 问题背景

当前仓库已经完成了第一阶段的重构：

- 仓库以 `collection -> subcollection -> question` 的结构组织
- 每套资料作为一个 `collection`
- 每个年份/章节/分册作为一个 `subcollection`
- LaTeX 重排结果存放在：
  - `collections/<collection_id>/tex/<subcollection_id>/`

对当前项目，主 collection 是：

- `gaokao_math_10y`

当前工作重点，已经不再只是“把 OCR 重排成 PDF”，而是进一步建设一个个人题库归档系统。

这个系统的核心目的不是在线编辑 LaTeX，也不是重做排版，而是：

> 让用户每天做题后，可以快速对题目进行电子化标注、归档、回顾和后续检索准备。

---

## 2. 当前真实工作流

用户当前的实际工作流如下：

1. 对一本教辅或试卷资料进行扫描
2. OCR 转成 LaTeX 或其他文本
3. 在 `collection` 中对 OCR 结果进行重排整理
4. 生成 `dist/` 中可阅读、可做题的重排 PDF
5. 将该 PDF 导入 iPad 做题
6. 每天做完题后，回到电脑进行整理
7. 对当天觉得重要的题目进行人工标注：
   - 写注意事项
   - 写评语
   - 打分类 tag
   - 标记是否重要、是否值得二刷、是否易错

因此，系统需要支持的是：

- 从已经重排好的 `tex` 和 `pdf` 中定位题目
- 让用户快速确认“是不是这题”
- 然后把个人标注沉淀下来

当前阶段不追求 fancy UI，不追求复杂协作，不追求在线排版编辑。

当前阶段追求：

- 实用
- 低摩擦
- 便于每日使用
- 便于长期累积

---

## 3. 系统目标

本系统要解决的，不是“如何生成 PDF”，而是：

> 如何在已经完成重排的基础上，把题目变成可电子化归档、可标注、可后续检索的个人题库对象。

因此系统应分成两层：

### 3.1 文件层

文件层负责保存正式内容资产：

- 原始 OCR 文本
- 重排后的 `tex`
- 编译后的 `pdf`
- 风险记录
- collection / subcollection 元信息

文件层的职责是：

- 作为最终事实来源
- 作为题目定位来源
- 作为后续重建索引的来源

### 3.2 数据库层

数据库层负责保存动态学习状态：

- 题目标注
- 重要性
- 标签
- 评语
- 注意事项
- 复习状态

数据库层的职责是：

- 支撑前端交互
- 支撑每日标注
- 支撑后续筛选和检索

因此，当前系统设计不是“前端直接改 tex 文件”，而是：

> 前端读写数据库；文件只负责定位、校验和回溯。

---

## 4. 当前明确的设计原则

### 4.1 不做在线 LaTeX 编辑器

当前阶段不做：

- 网页直接编辑 `paper*.tex`
- 实时改题面
- 实时排版渲染编辑

原因：

- 复杂度高
- 不符合主要使用场景
- 不利于快速每日回顾

### 4.2 前端不需要排版预览

当前阶段不要求：

- Typst 实时渲染
- LaTeX 实时渲染
- PDF 题目级可视化裁图

当前只需要：

- 让用户看到题目的 LaTeX 原文
- 能确认“这就是这题”

这就足够支撑每日标注。

### 4.3 question 是系统的最小对象

后续系统要围绕 `question` 运转。

每道题都需要：

- 稳定 ID
- 可定位到对应 `paper*.tex`
- 可在数据库中拥有一条记录

但当前阶段，`question` 的字段细节暂缓，后续单独讨论。

### 4.4 AI 重排过程应顺手产出基础 question 信息

在重排阶段，AI 已经天然通读过题目。

因此合理做法是：

- 在重排输出中尽量保留稳定结构
- 后续通过脚本自动抽取基础 question 信息
- 再写入数据库

推荐的分工是：

- AI：提供结构化重排结果和最小题目边界
- 脚本：从 `paper*.tex` 中抽取 question 基础记录
- 数据库：保存个人标注

---

## 5. 要实现的模块

当前建议按下面顺序实现。

### Module 1. Question Extraction

目标：

- 从 `collections/<collection_id>/tex/<subcollection_id>/paper*.tex` 中抽取题目基础信息

输入：

- `paper*.tex`
- `metainfo.yaml`

输出：

- `questions.jsonl`
- 或等价结构化中间数据

职责：

- 识别每道题的起止边界
- 生成稳定 `question_id`
- 记录题目所属：
  - collection
  - subcollection
  - paper
  - 题号
  - 题型
- 提取题目的 LaTeX 原文片段

说明：

- 当前阶段不要求自动打知识点 tag
- 当前阶段不要求自动评估难度

### Module 2. Question Sync To DB

目标：

- 把抽取到的 question 基础数据写入数据库

输入：

- `questions.jsonl`
- collection / subcollection 元信息

输出：

- 数据库中的 question 基础记录

职责：

- upsert 题目记录
- 确保重复导入不会破坏已有人工标注
- 将“结构数据”和“人工标注数据”分层处理

说明：

- 数据库建议优先使用 SQLite
- 不需要一开始就上复杂后端数据库

### Module 3. Annotation API

目标：

- 给前端提供最薄的一层数据接口

建议接口能力：

- 列出 collections
- 列出 subcollections
- 列出 papers
- 列出某卷下的 questions
- 读取某题详细信息
- 更新某题标注字段

当前阶段不需要：

- 用户系统
- 权限系统
- 协作系统

### Module 4. Annotation Frontend

目标：

- 提供一个极简、实用的网页标注页面

最小页面功能：

1. 选择 collection
2. 选择 subcollection
3. 选择 paper
4. 展示题目列表
5. 点击某题时显示：
   - 题号
   - 题型
   - LaTeX 原文
   - 当前标注
6. 修改标注字段并保存

当前阶段不要求：

- fancy UI
- 拖拽排序
- 富文本编辑
- 实时公式渲染

### Module 5. Daily Review Workflow

目标：

- 让用户每天做题后，能快速完成少量重点题标注

典型流程：

1. 打开网页
2. 选择今天做的卷
3. 浏览题目列表
4. 对少量重要题进行标注
5. 保存

系统重点是降低每天回顾的操作成本。

### Module 6. Future Retrieval Preparation

虽然当前阶段不做复杂检索，但系统设计要为之后留出空间。

未来可能扩展：

- 按 tag 查题
- 按重要性查题
- 按复习状态查题
- 按某章节/年份查题
- 汇总错题

因此，现在的 question 索引和数据库结构应预留检索能力。

---

## 6. 模块之间的数据流

推荐的数据流如下：

```text
OCR / Raw Text
  -> AI Reformat
  -> collections/<id>/tex/<subid>/paper*.tex
  -> Question Extraction
  -> questions.jsonl
  -> Sync To DB
  -> frontend reads/writes DB
```

也就是说：

- `tex` 是内容源
- `questions.jsonl` 是结构化中间层
- 数据库是交互层
- 前端只碰数据库

---

## 7. 当前暂不展开讨论的内容

以下内容后续再单独讨论，不在本 walkthrough 中细化：

- `question` 表的字段最终定义
- 数据库 schema 细节
- tag 体系
- review 状态体系
- 难度分级
- 检索和搜索设计
- PDF 页码映射
- 题目截图预览
- Typst / LaTeX 实时预览

---

## 8. 当前推荐的下一步

在当前阶段，推荐优先顺序是：

1. 先讨论并定稿 `question` 的最小字段集
2. 再实现 question extraction 脚本
3. 再实现 SQLite schema 和 sync 脚本
4. 最后做极简前端标注页面

也就是说，当前最关键的未完成工作是：

> 定义 question 作为题库最小对象时，哪些字段必须稳定、必须可回写、必须可长期维护。

