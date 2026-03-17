# Year-Agent Launcher

本目录用于批量启动年度重排 agent。

## 目录说明

- `prompts/year-2016.md` 到 `prompts/year-2024.md`
  - 各年份专属 prompt
- `prompts/shared-quality-review.md`
  - 可选共享质检 agent 的 prompt
- `runs/`
  - 每次启动后的日志、最终消息、pid 和 manifest

## 启动方式

在仓库根目录执行：

```bash
scripts/launch_year_agents.sh
```

如需错峰更慢，可设置启动间隔秒数：

```bash
START_DELAY_SECONDS=45 scripts/launch_year_agents.sh
```

如需严格限制同时运行数量：

```bash
MAX_CONCURRENT=1 scripts/launch_year_agents.sh
```

停止某次运行：

```bash
scripts/stop_year_agents.sh <run_ts>
```

脚本默认行为：

- 同时启动 9 个年份 agent：
  - 2016
  - 2017
  - 2018
  - 2019
  - 2020
  - 2021
  - 2022
  - 2023
  - 2024
- 采用错峰启动，而不是瞬时并发全部发起
- 默认最多同时运行 `2` 个 agent
- 默认每个 agent 启动间隔 `20` 秒，可通过环境变量 `START_DELAY_SECONDS` 调整
- 可通过环境变量 `MAX_CONCURRENT` 限制同时运行中的 agent 数量
- 在 `automation/agents/runs/<timestamp>/` 下写入：
  - `*.log`
  - `*.final.md`
  - `*.pid`
  - `manifest.txt`

停止脚本行为：

- 读取 `automation/agents/runs/<run_ts>/` 下所有 `*.pid`
- 对仍在运行的 agent 发送 `TERM`
- 不会删除日志或结果文件

## 说明

- `2016` 到 `2024` 正好是 9 个年份。
- 启动脚本默认只启动这 9 个年份 agent，并通过“最大并发数 + 启动间隔”两层节流降低 `429 Too Many Requests` 风险。
- 共享质检 agent 架构仍保留，但不默认启动。
- 如需额外启动共享质检 agent，可单独执行：

```bash
codex exec --skip-git-repo-check --full-auto -C /home/ray/lixiang_gaokao - < automation/agents/prompts/shared-quality-review.md
```

## 年份 agent 的允许读取范围

每个年份 agent 只能读取以下内容：

- `docs/EXAM_REFORMAT_SPEC.md`
- `sources/yearly-raw/<year>.tex`
- `work/yearly-examzh/2025/`
- `work/yearly-examzh/<year>/`
- `assets/images/`
- `third_party/exam-zh/`
- `scripts/build_year_exam.sh`

明确禁止：

- 读取其他年份的 `sources/yearly-raw/<other-year>.tex`
- 读取其他年份的 `work/yearly-examzh/<other-year>/`
- 修改其他年份文件

## 建议

- 启动前先确认：
  - `codex` CLI 可用
  - `tectonic` 可用
- 最稳妥的配置通常是：

```bash
MAX_CONCURRENT=1 START_DELAY_SECONDS=30 scripts/launch_year_agents.sh
```

- 折中配置通常是：

```bash
MAX_CONCURRENT=2 START_DELAY_SECONDS=20 scripts/launch_year_agents.sh
```

- 启动后使用另一个终端观察：

```bash
find automation/agents/runs -maxdepth 2 -type f | sort
```

- 停止某次运行：

```bash
scripts/stop_year_agents.sh 20260317_153000
```
