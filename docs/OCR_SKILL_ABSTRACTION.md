# 教辅 OCR 可迁移 Skill 抽象

本文把当前仓库的实现抽象成一套可复用的 pipeline，用于后续迁移到其他教辅、真题集、解析册等 OCR/重排项目。

目标不是复述某一年或某一本书的细节，而是明确：

- 哪些步骤是稳定可复用的
- 哪些步骤是资料实例化
- 模板应如何约束输出结构
- 哪些内容应沉淀为 skill，哪些内容应保留为项目本地配置

## 1. 当前仓库的真实结构

仓库里实际存在两条主线：

1. 图像型流水线
   - 目录：`extract_answer/`
   - 作用：从整本扫描 PDF 中检测答案段、切段、页面矫正、重新输出 PDF
2. 文本型流水线
   - 目录：`sources/`、`work/yearly-examzh/`、`scripts/`、`automation/agents/`
   - 作用：从 OCR/抽取后的 LaTeX 文本中，按年份和试卷拆分，并重排到 `exam-zh` 模板

可以把它们视为同一个通用流程中的两种实现分支：

- 如果输入主要是扫描图像，先走图像清洗分支
- 如果输入已经有 OCR 文本，直接走文本重排分支

## 2. 可迁移的抽象 Pipeline

### Stage A. Source Intake

输入源可能是：

- 整本扫描 PDF
- OCR 后的大型 LaTeX/Markdown/TXT
- 分页图片
- 人工修订清单

这一阶段只做三件事：

1. 明确单一输入源
2. 明确最终交付物
3. 明确禁止回写的源目录

当前仓库对应关系：

- 输入：`sources/master/gaokao_math_10y_original.tex` 或整本扫描 PDF
- 交付：`dist/yearly-pdf/<year>.pdf`
- 禁止回写：`sources/yearly-raw/`

### Stage B. Boundary Detection

核心问题不是“怎么 OCR”，而是“内容边界在哪里”。

边界可能是：

- 按年份切分
- 按册别切分
- 按答案/正文切分
- 按卷别切分
- 按章节切分

当前仓库有两种边界检测方式：

1. 规则型文本边界
   - `scripts/split_year_exams.py`
   - 依据年份标题、附录、答案段、同年重启等标志切分
2. 视觉型边界
   - `extract_answer/pipeline.py`
   - 依据蓝色像素占比和连续命中页检测答案段

可迁移结论：

- skill 应要求先定义边界信号，再写处理逻辑
- 边界信号可以是文本模式、颜色特征、版心结构、页眉页脚、章节标题

### Stage C. Normalization

把源材料归一化到“可继续加工”的中间层。

中间层常见形式：

- `sources/yearly-raw/<unit>.tex`
- 中间 JSON manifest
- page stats CSV
- 切好的分段 PDF
- 页图 PNG

当前仓库对应：

- `sources/yearly-raw/*.tex`
- `extract_answer/work/detection/page_stats.csv`
- `extract_answer/work/detection/segments.json`
- `extract_answer/results/manifest.json`

可迁移结论：

- skill 应强制要求中间层产物可审计
- 每次自动切分都要留下 manifest，而不是只留下最终结果

### Stage D. Structural Reformat

这一阶段把原始内容映射到目标模板结构，而不是立刻追求题面 100% 完美。

当前仓库的结构映射规则非常稳定：

- 一个年份一个目录
- 一个入口文件 `main.tex`
- 多个正文子文件 `paper1.tex` 到 `paperN.tex`
- 一个风险文件 `RISKS.md`

这类规则本质上是“输出骨架模板”，与具体教辅内容无关。

可迁移结论：

- skill 要先搭输出骨架，再填内容
- 模板入口文件只做装配，不承载正文
- 正文按最稳定的业务单元拆文件

### Stage E. OCR Repair

OCR 修复不应混入结构转换里。它应该是单独一层。

当前仓库的 OCR 修复有三种来源：

1. 直接在 `paper*.tex` 中修
2. 在 `fix/OCR_CHECKLIST.md` 里维护统一修正文案
3. 在 `RISKS.md` 中记录暂不确定项

可迁移结论：

- skill 应把修复分成三类：
  - 可确定修复：直接回填
  - 需占位处理：替换为纯文字占位
  - 暂不确定：进入风险登记，不主观补题

### Stage F. Validation

验证必须覆盖两层：

1. 结构验证
   - 文件是否齐全
   - 入口是否只做装配
   - 图片路径是否统一
2. 产物验证
   - 是否可编译
   - 是否生成目标 PDF
   - 是否有明显阻塞问题

当前仓库对应：

- `scripts/build_year_exam.sh`
- agent prompt 中的最终检查项

### Stage G. Risk Handoff

这是当前项目最值得复用的部分之一。

每个输出单元都保留自己的 `RISKS.md`，作用是：

- 记录未确认的 OCR 缺失
- 限制后续 agent 不要随意脑补
- 把不确定性从“对话上下文”转移到“文件系统”

可迁移结论：

- skill 必须内建风险交接机制
- 风险文件与正文并列，不混在聊天回复里

## 3. 当前仓库可抽象出的核心角色

### 3.1 Spec

代表“全局规范”，当前对应：

- `docs/EXAM_REFORMAT_SPEC.md`

职责：

- 定义目录结构
- 定义命名
- 定义主文件职责
- 定义编译方式
- 定义排版规则

迁移时应保留这个角色，但改成通用教材/题库规范。

### 3.2 Canonical Example

代表“可复制样板”，当前对应：

- `work/yearly-examzh/2025/`

职责：

- 作为其他年份 agent 的复制基准
- 固化 `main.tex` / `paper*.tex` / `RISKS.md` 的关系

迁移时必须有一个基准样板目录，否则 agent 容易风格漂移。

### 3.3 Executors

代表执行脚本，当前对应：

- `scripts/split_year_exams.py`
- `extract_answer/pipeline.py`
- `scripts/build_year_exam.sh`

职责：

- 让稳定步骤脚本化
- 减少 agent 每次重写同类逻辑

### 3.4 Prompts

代表严格边界和任务说明，当前对应：

- `automation/agents/prompts/year-*.md`
- `automation/agents/prompts/shared-quality-review.md`

职责：

- 限定读取范围
- 限定写入范围
- 指定必须产物
- 指定最后验证方式

迁移时，prompt 模板本身就是 skill 资产。

## 4. 模板应该怎么用

### 4.1 模板不是“填空题”，而是“约束骨架”

当前项目里最有效的模板，不是某一题的文案，而是以下结构模板：

- 目录模板
- `main.tex` 入口模板
- `RISKS.md` 风险模板
- 年度 agent prompt 模板

这些模板的价值在于：

- 限制输出形式
- 减少 agent 自由发挥
- 让后续接手者快速定位问题

### 4.2 模板分三层

#### 层 1：结构模板

定义固定目录和文件职责，例如：

- `sources/raw/`
- `work/<unit>/`
- `dist/`
- `main`
- `part`
- `RISKS`

#### 层 2：内容模板

定义某类文件内部的标准段落，例如：

- `main.tex` 只保留导言、目录、`\input`
- `RISKS.md` 固定包含“当前状态 / 已知风险 / 后续建议”
- prompt 固定包含“读取边界 / 写入边界 / 交付要求”

#### 层 3：实例模板

定义某个项目的实际变量，例如：

- 单元名称是 `year`、`chapter` 还是 `volume`
- 使用 `exam-zh` 还是其他模板
- 题型环境名是什么
- 交付是 PDF、Markdown 还是 JSON

skill 应固化前两层，把第三层留给项目配置。

## 5. 建议拆成哪些 Skill 能力

如果后续真的要做成可复用 skill，不建议把全部逻辑塞进一个大 skill。建议拆成 4 个能力块。

1. `ocr-boundary-detect`
   - 负责边界识别和切分
   - 输入可以是 PDF、图片或大文本
2. `ocr-structure-reformat`
   - 负责把原始 OCR 内容映射到目标模板结构
3. `ocr-repair-and-risk`
   - 负责修订清单、占位策略、风险登记
4. `ocr-agent-orchestration`
   - 负责 prompt 模板、读写边界、批量 agent 启动策略

如果只做一个 skill，则至少在 `references/` 中把这四块拆开。

## 6. 迁移到其他教辅时只需替换什么

真正需要替换的通常只有以下内容：

1. 边界信号
   - 年份标题、章节标题、颜色特征、页眉规则
2. 输出单元
   - 年份、章节、册别、专题、单元
3. 模板目标
   - `exam-zh`、讲义模板、习题册模板、HTML 模板
4. 修复策略
   - 是否允许占位
   - 是否允许保留图片引用
   - 是否允许删去答案解析
5. 验证方式
   - 编译 PDF
   - 导出 Markdown
   - 生成结构化 JSON

不需要替换的，是下面这些“方法论”：

- 先切边界，再做重排
- 先搭骨架，再修细节
- 修复与风险分层
- 每个单元独立风险文件
- prompt 严格约束读写范围

## 7. 对当前项目最重要的抽象结论

一句话总结当前仓库：

> 这不是“做 OCR”，而是“把不稳定 OCR 源，约束性地搬运到稳定模板，并且把不确定性文件化”。

如果以后做 skill，最应该沉淀的不是某一年的题面，而是以下五个固定动作：

1. 定义边界信号
2. 生成中间层 manifest
3. 搭建目标结构骨架
4. 执行最小必要修复
5. 把剩余不确定性写入风险文件

