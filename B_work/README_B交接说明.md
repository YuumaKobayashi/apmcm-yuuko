# B 成员阶段交接总览（第一批 + 第二批 + 11 月 27 日初稿）

> 对应阶段：C 题第一批（`Data02` 回放核对）、第二批（`Data01` 声学描述统计与基础图表）及 11 月 27 日（`Data03–11` 核查 + 可直接合稿的全英文实验与数据说明初稿）
> 原始数据目录：`2026 APMCM Problem C/date/`
> 备注：所有产出统一存放在仓库目录 `B_work/` 下，脚本均采用相对路径、全英文注释，图表与数据表均为全英文零中文。

---

## 1. 交付文件清单

| 批次 | 文件路径 | 用途说明 |
|---|---|---|
| 第一批 (`Data02`) | `B_work/batch1_Data02_回放数据核对.md` | 40 列完整字段表、总体反应率与 8 类组合频数、9 条核心异常原值定位、观察窗口出处及待 A 确认问题 |
| 第一批 (`Data02`) | `B_work/tables/data02_overall_response_summary.csv` | 按 `Type` 与 `CallType` 的总体反应率及 H/V/A 单项发生率（英文 CSV） |
| 第一批 (`Data02`) | `B_work/tables/data02_behavior_combinations_8way.csv` | 8 类行为组合（含 `none`）频数与占比，按 `call/control` 与 `flat/mod/tv` 展开（英文 CSV） |
| 第一批 (`Data02`) | `B_work/tables/data02_anomalies_raw.csv` | 全部异常记录原值表（含 1-based CSV 行号、`expID`、异常类型与关联列原值） |
| 第一批 (`Data02`) | `B_work/figures/fig_B3_data02_behavior_combinations.png` | 全英文 300 DPI `Data02` 8 类组合及分叫声类型反应构成对比图 |
| 第二批 (`Data01`) | `B_work/batch2_Data01_声学描述统计与图表说明.md` | 三类叫声完整描述统计表、`tv` 组 24 条抽检逐行核验记录、图表观察与数据质量提醒 |
| 第二批 (`Data01`) | `B_work/tables/data01_acoustic_summary_by_type.csv` | `flat/mod/tv/ALL` 的有效数、缺失数、中位数、Q1/Q3/IQR、均值、标准差、极值（英文 CSV） |
| 第二批 (`Data01`) | `B_work/tables/data01_tv_spotcheck_raw.csv` | 抽组核对用的 `tv` 组全部 24 条原始记录（含原始 CSV 行号） |
| 第二批 (`Data01`) | `B_work/figures/fig_B1_data01_acoustic_features_comparison.png` | 全英文 300 DPI `Data01` 六面板声学特征分布对比图 |
| 第二批 (`Data01`) | `B_work/figures/fig_B2_data01_spectral_profile_by_calltype.png` | 全英文 300 DPI `Data01` 频谱频率剖面图（中位数 + IQR） |
| 11 月 27 日初稿 | `B_work/draft_en_background_and_data_overview.md` | **纯英文可合稿初稿**：实验背景、全 11 份数据概览表、6 项数据质量审计、4 张图表的英文图注与解读、APMCM 格式参考文献 |
| 11 月 27 日注释 | `B_work/batch3_实验与数据说明及图表解读_交接注释.md` | 中文交接注释：`Data03–11` 缺失与对齐核查表、英文初稿逐句“事实 vs 推测”溯源表、11 月 27 日验收对接清单 |
| 11 月 27 日 (`Data03–11`) | `B_work/tables/data03_11_propagation_summary.csv` | `Data03–11`（9 文件 × 7 距离）有效数、缺失数、均值、标准差、中位数、极值及 4 m 归一化均值（英文 CSV） |
| 11 月 27 日 (`Data03–11`) | `B_work/figures/fig_B4_data03_11_raw_vs_normalized_degradation.png` | 全英文 300 DPI 原始相关性 vs 4 m 归一化相对保真度 6 面板对比图 |
| 复现脚本 | `B_work/scripts/generate_batch1_batch2.py` | 纯英文脚本，一键重跑生成 `Data01`/`Data02` 全部 CSV 与 `fig_B1`–`B3` |
| 复现脚本 | `B_work/scripts/generate_data03_11_audit.py` | 纯英文脚本，一键重跑校验 `Data03–11` 缺失掩码并生成汇总 CSV 与 `fig_B4` |

---

## 2. 已核对的关键数字与硬校验结果

- **`Data01`（108 条）**：`flat = 44`、`mod = 40`、`tv = 24`（合计 **108**）；`F02` 仅 `tv` 有值（24/24），`PulseRate` 在 `flat` 组 100% 缺失（0/44，`mod` 34/40，`tv` 20/24）；`tv` 全组 24 条已逐行核验中位数及 4 条缺失行号（`74, 77, 78, 98`）。
- **`Data02`（278 行 = 139 对 `call` + `control`）**：
  - 总体反应率：`call` **90/139 (64.75%)** vs `control` **18/139 (12.95%)**；8 类组合求和严格等于 `139 / 139 / 278`；`ResponseYesNo` 与 `H|V|A` 零冲突。
  - 异常定位：`ApproachYesNo==0` 且潜伏期非空 **5 条**（CSV 行号 `47, 92, 135, 223, 224`）；`VocalYesNo==0` 且潜伏期非空 **4 条**（CSV 行号 `60, 134, 236, 279`，实测全表 100% 满足 `VocalRelNCalls = max(VocalNcalls - VocalNcallsBefore, 0)` 且 `VocalYesNo == (VocalRelNCalls > 0)`）；另有 9 条 `HeadsUpLatency == 0.0`、90 对内 `Distance` 变动、2 对内 `Npenguins` 变动。
  - 观察窗口：原论文（Thiebault et al. 2026）为回放前 60 s 基线 + 回放后 60 s 观察窗，数据中 `HeadsUpDuration` 与 `ApproachDuration` 均在 60 s 截断。
- **`Data03–11`（9 × 300 × 7）**：有效相关系数严格位于 `[0.051, 0.995]`；各距离有效数 190–300（均为 10 的整数倍），且**同一叫声类型下三个声学指标的缺失掩码 100% 逐行一致**；128 m 处 4 m 归一化保真度在三指标上均严格满足 `tv > mod > flat`。

---

## 3. 一键复现命令（PowerShell）

在仓库根目录执行：

```powershell
python "B_work\scripts\generate_batch1_batch2.py"
python "B_work\scripts\generate_data03_11_audit.py"
```

---

## 4. 待队长 A 确认事项（11 月 27 日验收对接）

详见 `B_work/batch3_实验与数据说明及图表解读_交接注释.md` 第 3 节，核心为：
1. Q3 异常行（5 条 `Approach` + 4 条 `Vocal`）、9 条 `HeadsUpLatency == 0.0` 与“无反应/删失”最终处理口径；
2. Q1 两种非参数检验与无泄露分类器最终数字、Q2 有效通信距离与 CI 最终数字、Q3 的 50/100/150 m 预测表（确认后 B 立刻补写正式英文解读与 Q4 保护建议/实验改进草稿）；
3. 是否有需要 B 复跑的脚本命令。

---

## 5. AI 辅助使用与人工核验记录（按竞赛规定留底）

| 日期 | 使用环节 | AI 辅助用途 | 产出文件 | 人工核验方式与结果 |
|---|---|---|---|---|
| 2026-11-26 | `Data01`/`Data02` 核查与可视化 | 编写 Python 核查脚本、生成描述统计 CSV 与全英文 300 DPI 图表、辅助检索原论文观察窗口出处 | `B_work/scripts/generate_batch1_batch2.py`、`tables/data01_*.csv`、`tables/data02_*.csv`、`figures/fig_B1..B3.png`、`batch1/2_*.md` | 脚本 `assert` 校验总行数（278/108）与分组求和（139+139、44+40+24）；逐行抽查 `Data01` `tv` 组 24 条原值与 `Data02` 9 条异常行号；目视检查 3 张 PNG 确保零中文、无遮挡、单位与样本数准确 |
| 2026-11-27 | `Data03–11` 核查与英文初稿撰写 | 编写 `Data03–11` 缺失与掩码对齐核查脚本、绘制 `fig_B4`、起草可合稿全英文实验背景/数据说明与图表解读初稿 | `B_work/scripts/generate_data03_11_audit.py`、`tables/data03_11_propagation_summary.csv`、`figures/fig_B4_*.png`、`draft_en_background_and_data_overview.md`、`batch3_*.md` | 脚本 `assert` 校验 9 文件维度（300×7）及三指标逐行缺失掩码一致；核对英文初稿与 `fig_B4` 全文零中文字符；在 `batch3` 注释表中逐条对照数据文件区分“事实”与“推测” |
