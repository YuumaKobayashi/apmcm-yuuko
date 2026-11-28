# B 成员阶段交接总览（全四批交付与终稿核查就绪版）

> 对应阶段：C 题第一批（`Data02` 回放核对）、第二批（`Data01` 声学描述统计与基础图表）、第三批前半（`Data03–11` 核查 + 全英文实验与数据说明初稿）、第三批后半（**Q4 噪声情景、未来实验改进、保护建议及适用条件/局限性英文稿 + 终稿 PDF 逐项核查表**）
> 原始数据目录：`2026 APMCM Problem C/date/`
> 备注：所有产出统一存放在仓库目录 `B_work/` 下，脚本均采用相对路径、全英文注释，图表与数据表及两份可合稿英文文档均为 100% 全英文零中文。

---

## 1. 交付文件全量清单（共 22 个文件）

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
| 11 月 27 日初稿 | `B_work/draft_en_background_and_data_overview.md` | **纯英文可合稿初稿（一）**：生态背景、全 11 份数据概览表、6 项数据质量审计、`fig_B1`–`B4` 图注与解读、参考文献 |
| 11 月 27 日注释 | `B_work/batch3_实验与数据说明及图表解读_交接注释.md` | 中文注释：`Data03–11` 缺失与掩码对齐核查、英文初稿逐句“事实 vs 推测”溯源表 |
| 11 月 27 日 (`Data03–11`) | `B_work/tables/data03_11_propagation_summary.csv` | `Data03–11`（9 文件 × 7 距离）有效数、缺失数、均值、标准差、中位数、极值及 4 m 归一化均值（英文 CSV） |
| 11 月 27 日 (`Data03–11`) | `B_work/figures/fig_B4_data03_11_raw_vs_normalized_degradation.png` | 全英文 300 DPI 原始相关性 vs 4 m 归一化相对保真度 6 面板对比图 |
| **11 月 28 日初稿** | `B_work/draft_en_q4_scenarios_improvements_and_conservation.md` | **纯英文可合稿初稿（二）**：Q4 噪声/海况情景分析、6 条未来回放实验改进方案、4 条觅食栖息地声学保护建议及适用条件/局限性、5 篇已核验真实参考文献 |
| **11 月 28 日注释 & 终审表** | `B_work/batch4_Q4建议与实验改进_溯源注释及终稿核查表.md` | 中文注释：Q4 英文稿数据与文献逐项溯源表 + **11 月 29 日终稿 PDF 逐项查漏核查就绪表** |
| **11 月 28 日 (Q4)** | `B_work/tables/q4_noise_scenario_reference.csv` | Q4 阈值提升（`0.5/0.6/0.7`）与全距离相关衰减（`0%–20%`）下的有效半径与覆盖面积变化表（英文 CSV） |
| **11 月 28 日 (Q4)** | `B_work/figures/fig_B5_q4_noise_range_compression.png` | 全英文 300 DPI Q4 环境噪声与恶劣海况通信半径压缩对比图 |
| 复现脚本 1 | `B_work/scripts/generate_batch1_batch2.py` | 纯英文脚本，一键复现 `Data01`/`Data02` 全部 CSV 与 `fig_B1`–`B3` |
| 复现脚本 2 | `B_work/scripts/generate_data03_11_audit.py` | 纯英文脚本，一键复现 `Data03–11` 缺失掩码校验、汇总 CSV 与 `fig_B4` |
| 复现脚本 3 | `B_work/scripts/generate_q4_noise_reference.py` | 纯英文脚本，一键复现 Q4 噪声情景敏感性表与 `fig_B5` |

---

## 2. 一键复现全部结果命令（PowerShell）

在仓库根目录执行：

```powershell
python "B_work\scripts\generate_batch1_batch2.py"
python "B_work\scripts\generate_data03_11_audit.py"
python "B_work\scripts\generate_q4_noise_reference.py"
```

---

## 3. 剩余收尾工作说明（仅剩被动配合项）

B 侧所有独立数据分析、出图与英文正文撰写模块已 **100% 完成**。后续仅剩两项配合收尾：
1. **若 A 需要复跑脚本或替换 Q4 耦合指标数字**：发来命令或最终数字后，10 分钟内完成替换/复跑；
2. **11 月 29 日终稿 PDF 总检**：A 编译出完整论文 PDF 后发来，B 按 `batch4` 第 2 节核查表逐页核对（零中文、匿名页眉、≤25 页、四问必答项、图表单位与数字一致性），20 分钟内反馈页码修改清单。

---

## 4. AI 辅助使用与人工核验记录（按竞赛规定留底）

| 日期 | 使用环节 | AI 辅助用途 | 产出文件 | 人工核验方式与结果 |
|---|---|---|---|---|
| 2026-11-26 | `Data01`/`Data02` 核查与可视化 | 编写 Python 核查脚本、生成描述统计 CSV 与全英文 300 DPI 图表、辅助检索原论文观察窗口出处 | `B_work/scripts/generate_batch1_batch2.py`、`tables/data01_*.csv`、`tables/data02_*.csv`、`figures/fig_B1..B3.png`、`batch1/2_*.md` | 脚本 `assert` 校验总行数（278/108）与分组求和（139+139、44+40+24）；逐行抽查 `Data01` `tv` 组 24 条原值与 `Data02` 9 条异常行号；目视检查 3 张 PNG 确保零中文、无遮挡、单位与样本数准确 |
| 2026-11-27 | `Data03–11` 核查与英文初稿（一） | 编写 `Data03–11` 缺失掩码对齐核查脚本、绘制 `fig_B4`、起草全英文实验背景/数据说明与图表解读初稿 | `B_work/scripts/generate_data03_11_audit.py`、`tables/data03_11_propagation_summary.csv`、`figures/fig_B4_*.png`、`draft_en_background_and_data_overview.md`、`batch3_*.md` | 脚本 `assert` 校验 9 文件维度（300×7）及三指标逐行缺失掩码一致；核对英文初稿与 `fig_B4` 零中文字符；在 `batch3` 注释表中逐条对照数据文件区分“事实”与“推测” |
| 2026-11-28 | Q4 噪声情景、实验改进与保护建议英文稿（二） | 编写 Q4 噪声敏感性参考脚本、检索核验南非企鹅船舶噪声实证文献、起草 Q4 全英文合稿段落及终稿 PDF 审校表 | `B_work/scripts/generate_q4_noise_reference.py`、`tables/q4_noise_scenario_reference.csv`、`figures/fig_B5_*.png`、`draft_en_q4_*.md`、`batch4_*.md` | 核对拟合基准与队内 `d50`（106.1/177.5/215.0 m）及 `T=0.7` 距离（62/121/166 m）完全一致；逐篇核验 5 篇真实期刊文献（作者、刊名、年份、卷期页码）；扫描全部英文文件/脚本/CSV 零中文且零本地路径痕迹 |
