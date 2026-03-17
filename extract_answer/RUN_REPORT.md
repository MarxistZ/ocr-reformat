# 本次处理报告

## 执行时间

2026-03-17

## 输入

原始 PDF：

`sources/original/理想树十年真题高考数学人教高三数学高考.pdf`

总页数：

`208`

## 使用脚本

1. `extract_answer/install_toolchain.sh`
2. `extract_answer/run_pipeline.sh`
3. `extract_answer/pipeline.py`

## 实际执行命令

```bash
./extract_answer/run_pipeline.sh
```

## 实际检测结果

本次自动检测到 5 个答案段：

1. 第 11-29 页，共 19 页
2. 第 41-56 页，共 16 页
3. 第 85-125 页，共 41 页
4. 第 139-196 页，共 58 页
5. 第 201-204 页，共 4 页

对应清单文件：

1. `extract_answer/work/detection/page_stats.csv`
2. `extract_answer/work/detection/segments.json`

## 实际输出结果

### 原始切段 PDF

1. `extract_answer/results/segments_raw/answers_segment_01_p011-029.pdf`
2. `extract_answer/results/segments_raw/answers_segment_02_p041-056.pdf`
3. `extract_answer/results/segments_raw/answers_segment_03_p085-125.pdf`
4. `extract_answer/results/segments_raw/answers_segment_04_p139-196.pdf`
5. `extract_answer/results/segments_raw/answers_segment_05_p201-204.pdf`

### 处理后 PDF

1. `extract_answer/results/pdf_fixed/answers_segment_01_fixed_p011-029.pdf`
2. `extract_answer/results/pdf_fixed/answers_segment_02_fixed_p041-056.pdf`
3. `extract_answer/results/pdf_fixed/answers_segment_03_fixed_p085-125.pdf`
4. `extract_answer/results/pdf_fixed/answers_segment_04_fixed_p139-196.pdf`
5. `extract_answer/results/pdf_fixed/answers_segment_05_fixed_p201-204.pdf`

### 处理中间页图

位于：

`extract_answer/results/pages_fixed/`

每个段一个子目录，例如：

1. `extract_answer/results/pages_fixed/segment_01/`
2. `extract_answer/results/pages_fixed/segment_04/`

### 运行日志与清单

1. `extract_answer/logs/pipeline.log`
2. `extract_answer/results/manifest.json`

## 当前处理策略

当前脚本已经实际执行了以下步骤：

1. 低分辨率整本扫描，按蓝色像素比例识别答案页
2. 将识别出的答案段按页码切成独立 PDF
3. 对每页先执行专门的四周黑边裁切
4. 对每页执行保守透视修正和展平
5. 对每页执行小角度旋转校正，修复字体方向不水平
6. 结合内容框和投影分析进一步裁掉空白和残余边缘
7. 保留彩色并做背景展平与适度对比度增强
7. 重新封装为处理后 PDF

## 抽查结论

抽查处理后页图时，至少可以确认：

1. 蓝色答案内容被保留
2. 页面整体方向正常
3. 明显四周黑边和顶部黑条较上一版结果进一步减少
4. 输出 PDF 页数与切段页数一致

## 残余风险

本次已经跑通整条流程，但仍有两类残余风险：

1. 段边界是基于颜色阈值自动识别的，可能仍需人工复核
2. 个别页面若原始扫描透视严重，当前保守策略可能只做了旋转和裁边，没有做激进透视拉正

如果需要进一步收紧结果，优先建议：

1. 人工复核 `extract_answer/work/detection/segments.json`
2. 如有必要，调节 `pipeline.py` 中蓝色阈值后重跑

## 后续修复记录

后续复核中发现一版处理中存在两个明显问题：

1. 全页像被蒙上灰雾
2. 字体与图形边缘出现亮色光晕

原因确认如下：

1. 大尺度背景归一化会破坏页面原始亮度关系
2. `CLAHE` 会进一步放大局部反差
3. 最后的锐化会把文字边缘推成高亮边

因此已经在 `extract_answer/pipeline.py` 中移除：

1. 激进背景展平
2. 局部直方图均衡
3. 锐化滤波

当前保留的增强只剩温和的亮度拉伸，目标是：

1. 不制造灰雾
2. 不制造文字光晕
3. 保留黑边裁切、旋转校正和保守正畸

## 分割算法修正

后续人工复核发现，原先的答案段切分仍然有误并问题：

1. `segment_01` 的第 19 页实际是试卷页
2. `segment_03` 的第 37-41 页实际是试卷页
3. `segment_04` 的第 51-54 页实际是试卷页
4. `segment_04` 中间夹有试卷，说明旧规则没有把中间黑白段切开

原因确认如下：

1. 旧规则只要页面满足较弱的蓝色命中，就可能把页尾或中间的试卷页继续粘进答案段
2. 一些试卷页虽然不是答案页，但仍会带有很弱的蓝色元素，足以命中宽松阈值

因此分割算法已改为“双层判定”：

1. 先识别“弱蓝页”
2. 再识别“强蓝页核心”
3. 只用强蓝页决定答案段主干
4. 弱蓝页只有在被强蓝页夹在中间时才保留

当前切分结果已更新为 7 段：

1. `11-28`
2. `41-56`
3. `85-120`
4. `139-160`
5. `173-188`
6. `193-196`
7. `201-204`

对应文件见：

1. `extract_answer/work/detection/segments.json`
2. `extract_answer/results/manifest.json`
