# B 成员阶段交接总览（第一批 + 第二批）

> 对应阶段：C 题第一批（`Data02` 回放核对）与第二批（`Data01` 声学描述统计与基础图表）
> 原始数据目录：`2026 APMCM Problem C/date/`
> 备注：当前产出统一存放在仓库目录 `B_work/` 下，所有脚本均采用相对路径。

---

## 1. 本次交付文件清单

| 批次 | 文件路径 | 用途说明 |
|---|---|---|
| 第一批 (`Data02`) | `B_work/batch1_Data02_回放数据核对.md` | 40 列完整字段表、总体反应率与 8 类组合频数、9 条核心异常原值定位、观察窗口出处及 5 个待 A 拍板问题 |
| 第一批 (`Data02`) | `B_work/tables/data02_overall_response_summary.csv` | 按 `Type` 与 `CallType` 的总体反应率及 H/V/A 单项发生率（英文 CSV） |
| 第一批 (`Data02`) | `B_work/tables/data02_behavior_combinations_8way.csv` | 8 类行为组合（含 `none`）频数与占比，按 `call/control` 与 `flat/mod/tv` 展开（英文 CSV） |
| 第一批 (`Data02`) | `B_work/tables/data02_anomalies_raw.csv` | 全部异常记录原值表（含 1-based CSV 行号、`expID`、异常类型与关联列原值） |
| 第一批 (`Data02`) | `B_work/figures/fig_B3_data02_behavior_combinations.png` | 全英文 300 DPI `Data02` 8 类组合及分叫声类型反应构成对比图 |
| 第二批 (`Data01`) | `B_work/batch2_Data01_声学描述统计与图表说明.md` | 三类叫声完整描述统计表、`tv` 组 24 条抽检逐行核验记录、图表观察与数据质量提醒 |
| 第二批 (`Data01`) | `B_work/tables/data01_acoustic_summary_by_type.csv` | `flat/mod/tv/ALL` 的有效数、缺失数、中位数、Q1/Q3/IQR、均值、标准差、极值（英文 CSV） |
| 第二批 (`Data01`) | `B_work/tables/data01_tv_spotcheck_raw.csv` | 抽组核对用的 `tv` 组全部 24 条原始记录（含原始 CSV 行号） |
| 第二批 (`Data01`) | `B_work/figures/fig_B1_data01_acoustic_features_comparison.png` | 全英文 300 DPI `Data01` 六面板声学特征分布对比图 |
| 第二批 (`Data01`) | `B_work/figures/fig_B2_data01_spectral_profile_by_calltype.png` | 全英文 300 DPI `Data01` 频谱频率剖面图（中位数 + IQR） |
| 复现脚本 | `B_work/scripts/generate_batch1_batch2.py` | 纯英文脚本（含全英文注释），一键重跑生成上述全部 CSV 与高清 PNG |

---

## 2. 已核对的关键数字与硬校验结果

- **`Data02`（278 行 = 139 对 `call` + `control`）**：
  - 总体反应率：`call` **90/139 (64.75%)** vs `control` **18/139 (12.95%)**；`ResponseYesNo` 与 `H|V|A` 零冲突。
  - 8 类组合求和校验：`call` 组 = **139**、`control` 组 = **139**、合计 = **278**（`assert` 校验通过）。
  - 异常定位：
    - `ApproachYesNo == 0` 但 `ApproachLatency` 非空：**5 条**（CSV 行号 `47, 92, 135, 223, 224`）；
    - `VocalYesNo == 0` 但 `VocalLatency` 非空：**4 条**（CSV 行号 `60, 134, 236, 279`，已查明系 `VocalNcalls <= VocalNcallsBefore` 导致 `VocalRelNCalls = 0`）；
    - 纠偏发现：题面将 `VocalRelNCalls` 误解释为应答叫声类型，实测 278 行 100% 满足 `VocalRelNCalls = max(VocalNcalls - VocalNcallsBefore, 0)`；
    - 观察窗口：原论文（Thiebault et al. 2026）为回放前 60 s 基线 + 回放后 60 s 观察窗，数据中 `HeadsUpDuration` 与 `ApproachDuration` 均在 60 s 截断。
- **`Data01`（108 条）**：
  - 三类计数：`flat = 44`、`mod = 40`、`tv = 24`，求和 = **108**（`assert` 校验通过）。
  - 结构性缺失：`F02` 仅 `tv` 有效（24/24）；`PulseRate` 在 `flat` 组 100% 缺失（0/44，`mod` 34/40，`tv` 20/24）。
  - 抽组复核：已对 `tv` 全组 24 条逐行核对样本数、缺失行号（`74, 77, 78, 98`）及中位数计算，全部一致。

---

## 3. 一键复现命令（PowerShell）

在仓库根目录执行（无报错，输出全部 CSV 与 PNG）：

```powershell
python "B_work\scripts\generate_batch1_batch2.py"
```

---

## 4. 待队长 A 确认事项（汇总）

详见 `batch1_Data02_回放数据核对.md` 第 4.2 节与 `batch2_Data01_声学描述统计与图表说明.md` 第 3 节，核心 5 项：
1. `ApproachYesNo == 0` 的 5 条非空潜伏期记录是否统一按 `ApproachYesNo == 1` 排除？
2. `VocalYesNo == 0` 的 4 条净增为 0 的发声记录在潜伏期模型中按 $n=81$ 还是 $n=85$ 口径？
3. 9 条 `HeadsUpLatency == 0.0` 对数变换偏移口径如何统一？
4. Q1 中 `PulseRate`（`flat` 100% 缺失）与 `F02`（仅 `tv` 有值）的检验与特征处理口径如何确定？
5. 仓库目录名（是否保持 `B_work/` 或移至 `2026 APMCM Problem C/` 下）确认后即可推送至 `main`。

---

## 5. AI 辅助使用与人工核验记录（按竞赛规定留底）

| 日期 | 使用环节 | AI 辅助用途 | 产出文件 | 人工核验方式与结果 |
|---|---|---|---|---|
| 2026-11-26 | 数据核查与可视化 | 编写 Python 核查脚本、生成描述统计 CSV 与全英文 300 DPI 图表、辅助检索原论文观察窗口出处 | `B_work/scripts/generate_batch1_batch2.py`、`tables/*.csv`、`figures/*.png`、`batch1/2_*.md` | 通过脚本 `assert` 校验总行数（278/108）与分组求和（139+139、44+40+24）；逐行抽查 `Data01` `tv` 组 24 条原值与 `Data02` 9 条异常原值行号；人工目视检查 3 张 PNG 确保零中文、无重叠、单位与样本数准确 |
