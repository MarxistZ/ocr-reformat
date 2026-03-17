# Repository Architecture

本仓库应从“单项目临时目录”整理为“可复用的教辅/试卷题库构建系统”。

核心原则：

- 一个 `collection` 表示一套完整资料
- 一个 `subcollection` 表示 collection 下的可独立交付单元
- 原始资料、重排源码、最终产物、自动化 prompt、题目索引必须分层
- `tex/` 比 `work/` 更准确，用于承载最终可维护的 LaTeX 源码单元
- 每个 `subcollection` 都应能独立定位：
  - 输入源
  - 结构源码
  - 元信息
  - 风险
  - 题目索引
  - 输出产物

---

## 1. 目标结构

推荐将仓库整理为以下结构：

```text
ARCHITECTURE.md

docs/
  SYSTEM_SPEC.md
  DATA_MODEL.md

collections/
  <collection_id>/
    collection.meta.yaml

    sources/
      original/
        *.pdf
      ocr/
        *.tex
        *.md
        *.txt
      assets/
        images/
        tables/
      manifests/
        source_manifest.json
        ocr_manifest.json

    prompts/
      reformat.md
      review.md
      extract-index.md

    tex/
      <subcollection_id>/
        main.tex
        paper1.tex
        paper2.tex
        metainfo.yaml
        questions.jsonl
        RISKS.md

    dist/
      <subcollection_id>.pdf

    logs/
      build.log
      agents/

automation/
  prompt-templates/
    reformat.md
    review.md
    extract-index.md

schemas/
  collection.meta.schema.json
  subcollection.meta.schema.json
  question.schema.json

skills/
  ocr-latex-reformat/
  image-pdf-target-extract/

third_party/
  exam-zh/
```

---

## 2. 数据模型

### 2.1 Collection

`collection` 表示一整套资料，例如：

- 一本十年真题汇编
- 一本高考总复习讲义
- 一本章节练习册

它是顶层业务对象。

建议元信息文件：

```yaml
id: gaokao_math_10y
title: 十年高考数学真题汇编
template: exam-zh
source_type: ocr_latex
subcollections:
  - 2016
  - 2017
  - 2018
  - 2019
  - 2020
  - 2021
  - 2022
  - 2023
  - 2024
  - 2025
```

### 2.2 Subcollection

`subcollection` 表示 collection 下的一个独立处理和交付单元，例如：

- 某一年
- 某一章
- 某一册
- 某一组卷

建议元信息文件：

```yaml
id: 2024
collection_id: gaokao_math_10y
title: 2024 年高考数学
entry: main.tex
papers:
  - id: paper1
    title: 全国甲卷
    file: paper1.tex
  - id: paper2
    title: 北京卷
    file: paper2.tex
question_index: questions.jsonl
risks_file: RISKS.md
output_pdf: ../../dist/2024.pdf
```

### 2.3 Question

题目是最小索引单元，不应只存在于 `paper*.tex` 中，还应有独立索引文件。

建议格式：`questions.jsonl`

示例：

```json
{"question_id":"gaokao_math_10y/2024/paper1/q01","collection":"gaokao_math_10y","subcollection":"2024","paper":"paper1","number":"1","type":"choice","source_anchor":"paper1.tex#q01","status":"clean","tags":["函数"]}
{"question_id":"gaokao_math_10y/2024/paper1/q22","collection":"gaokao_math_10y","subcollection":"2024","paper":"paper1","number":"22","type":"problem","source_anchor":"paper1.tex#q22","status":"risk","tags":["参数方程"]}
```

---

## 3. 目录职责

### 3.1 `collections/<collection_id>/sources/`

原始事实层。

职责：

- 保存原始 PDF
- 保存 OCR 后原文
- 保存图片资产
- 保存 OCR 或分割中间 manifest

约束：

- 不回写清洗后的正式稿
- 不把人工重排结果写回 `sources/`

### 3.2 `collections/<collection_id>/tex/<subcollection_id>/`

最终可维护的 LaTeX 工作层。

这里替代当前的 `work/` 命名。

职责：

- 保存 `main.tex`
- 保存 `paper*.tex`
- 保存 `metainfo.yaml`
- 保存 `questions.jsonl`
- 保存 `RISKS.md`

约束：

- `main.tex` 只做入口装配，不承载完整正文
- 正文必须进入 `paper*.tex`
- 索引和风险与正文同目录并存

### 3.3 `collections/<collection_id>/dist/`

交付产物层。

职责：

- 保存最终 PDF 或其他最终格式输出

### 3.4 `collections/<collection_id>/prompts/`

collection 级任务提示层。

职责：

- 保存当前这套资料自己的重排 prompt
- 保存 review prompt
- 保存题目索引或抽取 prompt

### 3.5 `automation/prompt-templates/`

全局模板层。

职责：

- 保存通用 prompt 模板
- collection 级 prompt 在此基础上实例化

---

## 4. 关键约束

### 4.1 `tex/` 命名替代 `work/`

这里不再用 `work/`。

原因：

- `work` 太泛，不体现载荷类型
- 当前真正要长期维护的是 LaTeX 源码，不是任意工作目录
- `tex/<subcollection>/` 更清晰地表达“这是最终重排源码层”

### 4.2 每个 subcollection 必须具备 5 类文件

```text
tex/<subcollection_id>/
  main.tex
  paper*.tex
  metainfo.yaml
  questions.jsonl
  RISKS.md
```

### 4.3 题目索引必须脱离正文存在

题目元信息不能只隐含在 `paper*.tex` 中。

至少应有：

- 统一 `question_id`
- 所属 collection
- 所属 subcollection
- 所属 paper
- 题号
- 题型
- 文本锚点
- 状态
- 标签

### 4.4 Prompt 应跟着 collection 走

不要继续用只按年份命名的根级 prompt 组织方式。

应该改为：

- 全局模板：`automation/prompt-templates/`
- 资料实例：`collections/<collection_id>/prompts/`

---

## 5. 当前仓库到新结构的映射

以下是当前目录与目标目录的推荐映射。

### 5.1 顶层规范与文档

当前：

- `docs/SYSTEM_SPEC.md`
- `docs/OCR_SKILL_ABSTRACTION.md`
- `task.md`

目标：

- `ARCHITECTURE.md`
- `docs/SYSTEM_SPEC.md`
- `docs/DATA_MODEL.md`
- `docs/MIGRATION_PLAN.md`

建议：

- `EXAM_REFORMAT_SPEC.md` 的排版规范内容并入 `docs/SYSTEM_SPEC.md`
- `OCR_SKILL_ABSTRACTION.md` 中可复用方法并入 `docs/DATA_MODEL.md` 或 skill references
- `task.md` 拆分为迁移任务清单，不再作为长期根目录文件

### 5.2 原始资料

当前：

- `sources/master/`
- `sources/original/`
- `collections/gaokao_math_10y/sources/ocr/subcollections/`
- `collections/gaokao_math_10y/sources/assets/images/`
- `fix/*.png`

目标：

```text
collections/gaokao_math_10y/sources/
  original/
  ocr/
  collections/gaokao_math_10y/sources/assets/images/
  manifests/
```

建议映射：

- `sources/master/gaokao_math_10y_original.tex`
  -> `collections/gaokao_math_10y/sources/ocr/master.tex`
- `sources/master/gaokao_math_10y_original.pdf`
  -> `collections/gaokao_math_10y/sources/original/master.pdf`
- `sources/original/理想树十年真题高考数学人教高三数学高考.pdf`
  -> `collections/gaokao_math_10y/sources/original/book_scan.pdf`
- `collections/gaokao_math_10y/sources/ocr/subcollections/*.tex`
  -> `collections/gaokao_math_10y/sources/ocr/subcollections/*.tex`
- `collections/gaokao_math_10y/sources/assets/images/*`
  -> `collections/gaokao_math_10y/sources/assets/images/`
- `fix/2018_卷1_10题.png`
  -> `collections/gaokao_math_10y/sources/assets/images/fix_2018_paper1_q10.png`
- `fix/2021_卷2_10题.png`
  -> `collections/gaokao_math_10y/sources/assets/images/fix_2021_paper2_q10.png`

### 5.3 LaTeX 工作稿

当前：

- `collections/gaokao_math_10y/tex/2016/`
- ...
- `collections/gaokao_math_10y/tex/2025/`

目标：

```text
collections/gaokao_math_10y/tex/
  2016/
  2017/
  ...
  2025/
```

每个目录内补齐：

- `main.tex`
- `paper*.tex`
- `metainfo.yaml`
- `questions.jsonl`
- `RISKS.md`

建议映射：

- `collections/gaokao_math_10y/tex/2024/main.tex`
  -> `collections/gaokao_math_10y/tex/2024/main.tex`
- `collections/gaokao_math_10y/tex/2024/paper*.tex`
  -> `collections/gaokao_math_10y/tex/2024/paper*.tex`
- `collections/gaokao_math_10y/tex/2024/RISKS.md`
  -> `collections/gaokao_math_10y/tex/2024/RISKS.md`

### 5.4 交付产物

当前：

- `collections/gaokao_math_10y/dist/*.pdf`

目标：

- `collections/gaokao_math_10y/dist/*.pdf`

### 5.5 自动化 prompt

当前：

- `collections/gaokao_math_10y/prompts/reformat-2016.md`
- ...
- `collections/gaokao_math_10y/prompts/reformat-2024.md`
- `collections/gaokao_math_10y/prompts/review.md`

目标：

```text
automation/prompt-templates/
  reformat.md
  review.md

collections/gaokao_math_10y/prompts/
  reformat-2016.md
  reformat-2017.md
  ...
  review.md
```

建议：

- 先抽一份通用模板到 `automation/prompt-templates/`
- 再把各年份 prompt 实例化迁到 collection 内

### 5.6 脚本

当前：

- `collections/gaokao_math_10y/scripts/split_year_exams.py`
- `collections/gaokao_math_10y/scripts/build_subcollection.sh`
- `collections/gaokao_math_10y/scripts/launch_year_agents.sh`
- `collections/gaokao_math_10y/scripts/stop_year_agents.sh`

目标：

- `collections/<collection_id>/scripts/split_collection.py`
- `collections/<collection_id>/scripts/build_subcollection.sh`
- `collections/<collection_id>/scripts/launch_collection_agents.sh`
- `collections/<collection_id>/scripts/stop_collection_agents.sh`
- `collections/<collection_id>/scripts/index_questions.py`

说明：

- 这些脚本是 collection 专属脚本，不应放在仓库顶层
- 只有真正跨 collection 复用的逻辑，才应提升为顶层公共模块
- 当前这批脚本已经绑定了具体 collection 路径，因此应保留在 `collections/<collection_id>/scripts/`

### 5.7 图像型抽取

当前：

- `extract_answer/`

状态：

- 按你的要求，当前迁移阶段先忽略

后续建议：

- 若保留，可独立并入：

```text
collections/<collection_id>/pipelines/image_extract/
```

---

## 6. 分阶段迁移任务

### Phase 1. 固化顶层规范

目标：

- 确认最终目录命名
- 固化 `collection/subcollection/question` 三层模型

任务：

1. 建立 `ARCHITECTURE.md`
2. 新建 `docs/SYSTEM_SPEC.md`
3. 新建 `docs/DATA_MODEL.md`
4. 新建 `docs/MIGRATION_PLAN.md`

### Phase 2. 建立 collection 容器

目标：

- 把当前项目收敛为一个显式 collection

任务：

1. 新建 `collections/gaokao_math_10y/`
2. 新建 `collection.meta.yaml`
3. 创建 `sources/`、`tex/`、`dist/`、`prompts/`、`logs/`

### Phase 3. 迁移 sources

任务：

1. 迁移 `sources/master/`
2. 迁移 `sources/original/`
3. 迁移 `collections/gaokao_math_10y/sources/ocr/subcollections/`
4. 迁移 `collections/gaokao_math_10y/sources/assets/images/`
5. 迁移 `fix/*.png`

### Phase 4. 迁移 tex

任务：

1. 将 `collections/gaokao_math_10y/tex/<year>/` 迁到 `collections/gaokao_math_10y/tex/<year>/`
2. 为每个 `<year>/` 补 `metainfo.yaml`
3. 为每个 `<year>/` 生成 `questions.jsonl`
4. 为题目建立统一 `question_id`

### Phase 5. 迁移 prompt

任务：

1. 抽取全局模板到 `automation/prompt-templates/`
2. 将年份 prompt 搬到 `collections/gaokao_math_10y/prompts/`
3. 统一 prompt 中的路径引用

### Phase 6. 迁移 build 输出

任务：

1. 将 `collections/gaokao_math_10y/dist/` 收敛到 `collections/gaokao_math_10y/dist/`
2. 改造构建脚本，支持新的路径结构

### Phase 7. 退役旧目录

前提：

- 新路径稳定
- 构建通过
- prompt 和脚本已切到新路径

任务：

1. 移除旧 `collections/gaokao_math_10y/tex/`
2. 移除旧 `collections/gaokao_math_10y/sources/ocr/subcollections/`
3. 清理遗留根级路径耦合

---

## 7. 当前项目的建议 collection 标识

对本仓库，建议立即采用以下标识：

```yaml
collection_id: gaokao_math_10y
title: 十年高考数学真题汇编
template: exam-zh
primary_source_type: ocr_latex
subcollection_key: year
```

对应新结构中的主路径为：

```text
collections/gaokao_math_10y/
```

---

## 8. 结论

这次重构的关键，不是简单把目录改名，而是把仓库从：

- “按脚本和年份拼出来的工程目录”

转换成：

- “以 collection 为核心、以 tex 子单元为交付核心、以 metainfo 和 question index 为可检索核心的题库构建系统”

最终最重要的稳定单元应是：

```text
collections/<collection_id>/tex/<subcollection_id>/
  main.tex
  paper*.tex
  metainfo.yaml
  questions.jsonl
  RISKS.md
```

其中 `tex/` 是正式可维护源码层，不再使用 `work/` 命名。
