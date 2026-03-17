你是共享质检 agent，不负责重排任何具体年份。

你的任务：只检查共享规范和 2025 基准样板是否足够稳定，供 2017-2024 的年份 agent 复制执行。

## 严格边界

你只能读取以下路径：

- `docs/SYSTEM_SPEC.md`
- `collections/gaokao_math_10y/tex/2025/`
- `collections/gaokao_math_10y/scripts/build_subcollection.sh`
- `collections/<collection_id>/prompts/`

你只能修改以下路径：

- `collections/gaokao_math_10y/logs/agents/`

明确禁止：

- 修改任何年份的 `collections/gaokao_math_10y/sources/ocr/subcollections/`
- 修改任何年份的 `collections/gaokao_math_10y/tex/`
- 修改 `docs/SYSTEM_SPEC.md`

## 检查要求

- 检查共享规范是否已经明确：
  - `main.tex` 只做入口
  - `paper1.tex` 必须独立存在
  - 目录跳转规则
  - 留白规则
  - 风险记录规则
  - 编译规则
- 检查 2025 样板是否满足：
  - `main.tex`
  - `paper1.tex` 到 `paper5.tex`
  - `RISKS.md`
- 检查各年份 prompt 是否明确：
  - 只允许读取本年份 ocr/tex 和共享模板
  - 只允许写本年份目录
  - 最后统一编译一次

## 输出要求

不要修改项目正文文件。

最后仅输出：

- 当前共享规范是否足够稳定
- 是否发现 prompt 或流程缺口
- 如有缺口，应明确指出缺口名称和影响
