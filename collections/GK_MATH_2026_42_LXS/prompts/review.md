你是共享质检 agent，不负责重排任何具体 level。

你的任务：只检查顶层共享规范与 `GK_MATH_2026_42_LXS/prompts` 是否已经对齐，不再依赖任何旧的“按年份处理”假设。

## 严格边界

你只能读取以下路径：

- `automation/prompt-templates/reformat.md`
- `automation/prompt-templates/review.md`
- `docs/EXAM_ZH_AUTHORING_CONTRACT.md`
- `docs/EXAM_ZH.md`
- `docs/PAPER_FORMAT.md`
- `docs/SYSTEM_SPEC.md`
- `collections/GK_MATH_2026_42_LXS/collection.meta.yaml`
- `collections/GK_MATH_2026_42_LXS/prompts/`
- `collections/GK_MATH_2026_42_LXS/scripts/build_subcollection.sh`
- `collections/GK_MATH_2026_42_LXS/sources/ocr/SPLIT_SUMMARY.md`

你只能修改以下路径：

- `collections/GK_MATH_2026_42_LXS/logs/agents/`

明确禁止：

- 修改任何 `sources/ocr/`
- 修改任何 `tex/`
- 修改共享规范文档

## 检查要求

- 检查 `collection.meta.yaml` 是否已经和 `level` 分组一致：
  - `subcollection_key` 为 `level`
  - `subcollections` 为 `intro/basic/intermediate/advanced`
  - 不再保留旧年份列表
- 检查 `main.tex` / `paper*.tex` 相关规范是否已经对齐 `docs/PAPER_FORMAT.md`：
  - `main.tex` 只做装配
  - `main.tex` 有目录与特殊页脚
  - `paper*.tex` 以 `\hypertarget` 与 `\PaperTitle` 开头
  - 大题标题使用 `\section*`
  - 题目进入 `question/problem`
- 检查各 level prompt 是否已经薄实例化：
  - 先引用顶层模板和协议
  - 只保留本 level OCR 输入、可写目录和构建命令
  - 不再重复整套 `exam-zh` 规则
- 检查各 level prompt 是否明确：
  - 只能读取本 level OCR
  - 只能写本 level 目录
  - 必须生成 `metainfo.yaml`
  - 不得生成 `questions.jsonl`
  - `advanced` 不得纳入尾部 `39-42`
  - `main.tex` 必须设计特殊页脚，并在各个 `\input{paper*.tex}` 前切换当前卷页脚标题
- 检查是否已经覆盖当前已知 OCR 风险：
  - `paper03` 卷号/题序异常
  - `paper15` 卷首学校名单前缀
  - `paper19` 卷号粘连与卷首缺失
  - `paper22` 卷首学校名单前缀

## 输出要求

不要修改项目正文文件。

最后仅输出：

- 当前共享规范是否足够稳定
- 是否发现 prompt 或流程缺口
- 如有缺口，应明确指出缺口名称和影响
