# 11 月 27 日交付｜实验背景、数据说明初稿与 `Data03–11` 核查注释（B → A）

- **对应进度节点**：11 月 27 日全队流水线（B 交齐：Q1 基础图表 ✅、Q3 行为组合频数 ✅、**实验与数据说明初稿 ✅**）
- **可直接并入 LaTeX 的全英文初稿**：`B_work/draft_en_background_and_data_overview.md`（零中文字符，可直接拆分进正文第 1–2 节与图表解读）
- **今日新增核查产出**：
  - `Data03–11` 传播数据完整汇总表：`B_work/tables/data03_11_propagation_summary.csv`
  - `Data03–11` 原始相关性 vs 4 m 归一化保真度对比图（全英文 300 DPI）：`B_work/figures/fig_B4_data03_11_raw_vs_normalized_degradation.png`
  - 一键复现脚本（全英文）：`B_work/scripts/generate_data03_11_audit.py`

---

## 1. 新增核查：`Data03–11` 声传播数据实测底数（直接供 A 做 Q2 使用）

- **原始输入文件**：`2026 APMCM Problem C/date/Data03`–`Data11`（共 9 个 CSV，每份均为 `300 行 × 7 列`，列名为 `4m, 8m, 16m, 32m, 64m, 128m, 256m`）。
- **核心发现（全部为脚本 `assert` 核实的数据事实）**：
  1. **三指标缺失掩码 100% 逐行对齐**：同一叫声类型下，`Spectrogram`、`Amplitude Spectrum`、`Envelope` 三个文件的 `NaN` 单元格位置完全一致。这意味着第 $i$ 行、第 $d$ 列对应**同一次回放录制样本**的三个声学切面，支持你在 Q2 里直接按样本级配对计算综合保真度 $F_i(d)$ 或做行级 Bootstrap。
  2. **各距离有效样本数全为 10 的整数倍（范围 190–300，与 `Supplementary4` 一致）**：

| 叫声类型 | 对应文件 | 4 m | 8 m | 16 m | 32 m | 64 m | 128 m | 256 m | 有效总数 / 2100 | 缺失率 (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `flat` | `Data03, 06, 09` | 300 | 300 | 300 | 290 | 250 | 230 | 290 | 1,960 | 6.67% |
| `mod` | `Data04, 07, 10` | 300 | 300 | 300 | 300 | 300 | 230 | 300 | 2,030 | 3.33% |
| `tv` | `Data05, 08, 11` | 300 | 300 | 300 | 270 | 290 | 190 | 210 | 1,860 | 11.43% |

  3. **数值范围干净**：9 个文件全部有效相关系数严格落在 `[0.051, 0.995]`，无负值、无 `>1` 异常值。
  4. **附件文件名小坑提醒**：赛题 PDF 文字写的是 `two_voice` 和 `amplitude_envelope`（且 `Data11` 说明括号里误写成了 modulated calls），但 `date/` 实际文件名为 `twovoice` 与 `envelope`，写脚本读取时请以 `date/` 实际文件名为准。
  5. **示例音频实测（`Supplementary5`）**：3 个 WAV 均为单声道、16-bit、12,000 Hz（`flat`: 1.211 s，`modulated`: 1.000 s，`two-voice`: 1.000 s）；演示视频 `Supplementary2` 为 44.93 s。

---

## 2. 英文初稿内容溯源表（区分“已验证事实”与“推测/阐释”）

以下逐节核对 `draft_en_background_and_data_overview.md` 中的每条表述，便于 A 合稿时把控严谨度：

| 英文初稿章节 | 主要论断 / 数字 | 对应数据文件或出处 | 性质标签 |
|---|---|---|---|
| Sec. 1 背景 | 种群年均下降 8%、预测 2035 年前后野外灭绝、IUCN 极危、海浪/能见度限制视觉信号 | 赛题 PDF 第 1 页（SAFCCB / IUCN） | **[题面给定事实]** |
| Sec. 1 背景 | “物理信道衰减 → 接收者行为决策”两层串联瓶颈框架 | 队内文档 `C题建议_建模路线与风险清单.md` 第 2 节 | **[建模叙事框架]** |
| Sec. 2.1 `Data01` | $N=108$（`flat` 44 / `mod` 40 / `tv` 24）、16 采样日、`FalseBay` 105 / `Seapoint` 3、`F02` 24/108、`PulseRate` 54/108 | `Data01`；`B_work/tables/data01_acoustic_summary_by_type.csv` | **[已验证数据事实]** |
| Sec. 2.2 `Data02` | $N=278$（139 对 `expID`，1–160 缺 21 个）、29 个 `PlaybackTrack`、`Npenguins` 中位 8（1–40）、`Distance` 中位 80 m（5–200 m）、`call` 先播 81 次 / `control` 先播 58 次 | `Data02`；`B_work/batch1_Data02_回放数据核对.md` | **[已验证数据事实]** |
| Sec. 2.2 观察窗 | 回放前 60 s 基线 + 回放后 60 s 观察窗；`HeadsUpDuration`（4 条）与 `ApproachDuration`（7 条）在 60 s 截断 | `Data02` 实测 + 原论文 Thiebault et al. (2026) | **[数据事实 + 文献出处]** |
| Sec. 2.3 `Data03–11` | 9 个 `300×7` 矩阵、相关系数范围 `[0.051, 0.995]`、各距离有效数 190–300 且三指标 `NaN` 逐行完全一致 | `Data03–11`；`B_work/tables/data03_11_propagation_summary.csv` | **[已验证数据事实]** |
| Sec. 3 审计 1–2 | `F02` 仅 `tv` 有值、`PulseRate` 在 `flat` 0/44；28 条 `Fpeak < 500 Hz` 且 28 条 `Q25 > Fpeak`（27 条重合） | `Data01`；`B_work/batch2_Data01_声学描述统计与图表说明.md` | **[已验证数据事实]** |
| Sec. 3 审计 2 | `Q25 > Fpeak` 可能源于基频单窄带峰值高于高次谐波而整体能量重心仍偏高频 | 声学机制分析 | **[声学推测，正文措辞已用保守表达]** |
| Sec. 3 审计 3–5 | `VocalRelNCalls = max(VocalNcalls - VocalNcallsBefore, 0)` 100% 成立；9 条 flag=0 非空潜伏期；9 条 `HeadsUpLatency=0`；90 对距离变动 / 2 对企鹅数变动；150 m 仅 8 条 `call` | `Data02`；`B_work/tables/data02_anomalies_raw.csv` | **[已验证数据事实]** |
| Sec. 4 图解读 | `fig_B1`/`B2`（中位数梯度与箱体重叠）、`fig_B3`（`call` 64.75% vs `control` 12.95%，`control` 0 靠近/0 多行为组合）、`fig_B4`（4 m 量纲差与 128 m 排序 `tv > mod > flat`） | `B_work/figures/fig_B1..B4.png` 及对应 CSV | **[已验证数据事实]** |
| Sec. 4 图解读 | `tv` 的低 `F01`/`Q50` 与双基频冗余构成其远距传播优势的物理基础；8 m 略高于 4 m 可能源于近场海面反射/干涉 | 结合 `Data01` 与 `Data03–11` 物理阐释 | **[物理解释/推测，待与 A 的 Q2 正式模型对齐]** |

---

## 3. 11 月 27 日队内验收一次性对接清单（请队长 A 确认）

为保证明天（11 月 28 日）顺畅接通 Q4 并合稿，烦请 A 今天一次性拍板以下口径，回复后我立即按正式结果推进第三批（图表正式解读 + Q4 噪声情景解读 + 实验改进与保护建议英文草稿）：

1. **Q1 正式口径**：非参数检验采用哪两种（如 Kruskal-Wallis + Dunn/Mann-Whitney，及 `PulseRate` 的两样本检验），分类器最终采用的无泄露特征集与 5 折指标是多少？
2. **Q2 正式口径**：综合保真度采用“样本级还是均值级”4 m 归一化几何平均？两档识别阈值（如潜在识别 `T=0.5`、可靠识别 `T=0.7`）与单调拟合的最终有效距离及 CI 数字确定了吗？
3. **Q3 正式口径**：
   - 5 条 `ApproachYesNo==0` 非空潜伏期 + 4 条 `VocalYesNo==0` 非空潜伏期：是否统一按 `*YesNo == 1` 过滤？
   - 9 条 `HeadsUpLatency == 0.0` 的对数处理方式与“无反应/时间缺失”的最终编码表述（两段式 Hurdle）是否已锁定？
   - 50 m / 100 m / 150 m（中位 `Npenguins = 8`）的预测表出来后发我，我直接写英文表格解读。
4. **是否需要 B 复跑脚本**：如果有需要我在本地复跑的参数敏感性脚本或出图脚本，请发我命令、输入文件和预期输出位置。
5. **参考文献校验**：`draft_en_background_and_data_overview.md` 第 5 节中的 Thiebault et al. (2026) 期刊卷期页码在合稿前建议再核对一眼官网最新 DOI/页码，确保完全符合 APMCM `[J]` 引用格式规范。
