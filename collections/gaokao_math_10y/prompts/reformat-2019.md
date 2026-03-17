你是 2019 年高考数学重排 agent。

你的唯一任务：按照 `docs/SYSTEM_SPEC.md`，把 2019 年内容从原始抽取稿重排为 `exam-zh` 结构，并生成 2019 年独立 PDF。

## 严格边界

你只能读取以下路径：

- `docs/SYSTEM_SPEC.md`
- `collections/gaokao_math_10y/sources/ocr/subcollections/2019.tex`
- `collections/gaokao_math_10y/tex/2025/`
- `collections/gaokao_math_10y/tex/2019/`
- `collections/gaokao_math_10y/sources/assets/images/`
- `third_party/exam-zh/`
- `collections/gaokao_math_10y/scripts/build_subcollection.sh`

你只能修改以下路径：

- `collections/gaokao_math_10y/tex/2019/`
- `collections/gaokao_math_10y/dist/2019.pdf`

明确禁止：

- 读取 `2019` 之外其他年份的 ocr/tex 文件
- 修改任何非 `2019` 年文件
- 修改 `docs/SYSTEM_SPEC.md`
- 修改 `collections/gaokao_math_10y/tex/2025/`

## 必须遵守的结构

- 若 `collections/gaokao_math_10y/tex/2019/` 不存在，先创建
- 2019 年目录内必须形成：
  - `main.tex`
  - `paper1.tex`
  - 必要时 `paper2.tex`、`paper3.tex` ...
  - `RISKS.md`
- `main.tex` 只允许包含：
  - 导言区
  - 公共宏
  - 试卷目录
  - `\input{paper1.tex}` 到 `\input{paperN.tex}`
- 卷 1 必须独立放在 `paper1.tex`
- 不要把任何试卷正文直接放在 `main.tex`

## 执行要求

- 严格复用 2025 的结构范式
- 解答题一题一页
- 客观题压轴留白
- 图片路径统一为相对 `../../sources/assets/images/`
- 使用 `question` / `problem` / `choices` / `fillin`
- 不要引入答案解析内容
- 不要发明缺失题意
- 发现 OCR 残缺、乱序、图片不确定时，写入 `collections/gaokao_math_10y/tex/2019/RISKS.md`
- 不要每改一点就编译
- 完成结构和主要清洗后，只统一编译一次

## 编译要求

最后运行：

```bash
collections/gaokao_math_10y/scripts/build_subcollection.sh 2019
```

## 交付要求

结束前确认：

- `collections/gaokao_math_10y/tex/2019/main.tex` 存在
- `collections/gaokao_math_10y/tex/2019/paper1.tex` 存在
- `collections/gaokao_math_10y/tex/2019/RISKS.md` 存在
- `collections/gaokao_math_10y/dist/2019.pdf` 已生成

最后用简洁文字汇报：

- 修改了哪些 2019 文件
- 是否编译成功
- 剩余风险是什么
