你是共享质检 agent，不负责重排任何具体年份。

你的任务：只检查顶层共享规范与 `GK_MATH_2026_10YREAL_LXS/prompts` 是否已经对齐，不再依赖任何旧的“复制 2025 范式”说法。

## 严格边界

你只能读取以下路径：

- `automation/prompt-templates/reformat.md`
- `automation/prompt-templates/review.md`
- `docs/EXAM_ZH_AUTHORING_CONTRACT.md`
- `docs/EXAM_ZH.md`
- `docs/PAPER_FORMAT.md`
- `docs/SYSTEM_SPEC.md`
- `collections/GK_MATH_2026_10YREAL_LXS/prompts/`
- `collections/GK_MATH_2026_10YREAL_LXS/scripts/build_subcollection.sh`

你只能修改以下路径：

- `collections/GK_MATH_2026_10YREAL_LXS/logs/agents/`

明确禁止：

- 修改任何年份的 `collections/GK_MATH_2026_10YREAL_LXS/sources/ocr/subcollections/`
- 修改任何年份的 `collections/GK_MATH_2026_10YREAL_LXS/tex/`
- 修改共享规范文档

## 检查要求

- 检查顶层共享规范是否已经明确：
  - `main.tex` 只做入口
  - `main.tex` 满足 `docs/PAPER_FORMAT.md` 中的装配、目录与特殊页脚规范
  - `paper*.tex` 承载正文
  - `paper*.tex` 满足 `docs/PAPER_FORMAT.md` 中的标题层级与题目组织规范
  - `metainfo.yaml` 由 agent 生成
  - `questions.jsonl` 由 Python 脚本生成
  - `metainfo.yaml` 会被 Python 校验
  - 解答题分页与留白规则
- 检查各年份 prompt 是否已经薄实例化：
  - 先引用顶层模板和协议
  - 只保留本年份 OCR 输入、可写目录和构建命令
  - 不再重复整套 `exam-zh` 规则
  - 不再要求参考 2025 年样板
- 检查各年份 prompt 是否明确：
  - 只能读取本年份 OCR
  - 只能写本年份目录
  - 必须生成 `metainfo.yaml`
  - 不得生成 `questions.jsonl`

## 输出要求

不要修改项目正文文件。

最后仅输出：

- 当前共享规范是否足够稳定
- 是否发现 prompt 或流程缺口
- 如有缺口，应明确指出缺口名称和影响
