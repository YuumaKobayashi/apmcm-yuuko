# 第一批交付｜`Data02` 海上回放实验数据核对报告（B → A）

- **原始输入文件**：`2026 APMCM Problem C/date/Data02_AfricanPenguins_playbacks_data.csv`
- **数据规模**：**278 行 × 40 列**（共 **139 次**配对实验，每次含 1 条 `call` + 1 条 `control`；`expID` 范围 `1–160`，跳号缺失 21 个编号）
- **行号约定**：本文所有“原始 CSV 行号”均为 **1-based**（第 1 行为表头，第 2–279 行为数据行），可直接用 Excel / 文本编辑器定位
- **复现脚本与配套表**：`B_work/scripts/generate_batch1_batch2.py`；输出见 `B_work/tables/data02_*.csv` 及 `B_work/figures/fig_B3_data02_behavior_combinations.png`
- **修改原则**：**零删改原始值**，所有异常记录完整保留原值，交由队长 A 统一确定建模处理口径

---

## 1. 字段表（核心字段 + 全量 40 列核查）

### 1.1 工作清单重点核查字段（12 个核心字段 + 关联反应总标记）

| 原始字段名 | 中文含义 | 数据类型 / 取值范围 | 单位 | 缺失数 (率) | 定义来源 | 核查备注与待确认项 |
|---|---|---|---|---|---|---|
| `expID` | 实验编号（配对 ID） | 整数，`1–160`（139 个唯一值） | 无 | 0 (0.0%) | `Data02`、`Code1`、`Supplementary3` | 每个 `expID` 严格对应 2 行（1 `call` + 1 `control`）；1–160 中缺少 21 个编号（见第 3.3 节）；作为重复观测随机效应 `(1\|expID)` |
| `Type` | 播放类型（刺激类别） | 分类：`call` (139)、`control` (139) | 无 | 0 (0.0%) | `Data02`、`Code1` | 与 `CallType=='control'` 100% 严格对应；同组内先播 `call` 81 次、先播 `control` 58 次 |
| `CallType` | 叫声类别 | 分类：`control` (139)、`flat` (48)、`mod` (33)、`tv` (58) | 无 | 0 (0.0%) | 题面、`Data02`、`Code1` | `flat` 平直型、`mod` 调制型、`tv` 双声型、`control` 对照声 |
| `Context` | 当时行为情境 | 分类：`commuting` (130)、`searching` (76)、`after` (72) | 无 | 0 (0.0%) | 题面、`Code1`（标签 `After feeding`） | 同一 `expID` 内 `Context` 100% 一致；分别对应通勤、觅食搜寻、觅食后 |
| `Distance` | 船只/扬声器至企鹅群的距离 | 整数，`5–200`（13 个离散值，中位 `80`） | 米 (m) | 0 (0.0%) | 题面、`Supplementary3`（`Distance to the boat`） | **重要**：139 对实验中有 **90 对**的 `call` 与 `control` 行距离不同（企鹅海上游动导致），建模不可假设配对内距离相同 |
| `Npenguins` | 观察到的企鹅数量 | 整数，`1–40`（中位 `8`，均值 `10.76`，IQR `3–15`） | 只 (individuals) | 0 (0.0%) | 题面、`Code1`、`Supplementary1` | **重要**：有 **2 对**（`expID=42, 66`）在 `call` 与 `control` 行间 `Npenguins` 数值不同（详见第 3.3 节） |
| `ResponseYesNo` | 总体是否有反应标记 | 二值：`0` (170)、`1` (108) | 无 | 0 (0.0%) | `Data02`、`Code1` | 核对结果：`ResponseYesNo == (HeadsUpYesNo \| ApproachYesNo \| VocalYesNo)` 在 278 行中 **100% 一致（0 冲突）** |
| `HeadsUpYesNo` | 是否抬头标记 | 二值：`0` (210)、`1` (68) | 无 | 0 (0.0%) | 题面、`Code1` | 与 `HeadsUpLatency`、`HeadsUpDuration` 逻辑 100% 一致（无异常行） |
| `ApproachYesNo` | 是否靠近标记 | 二值：`0` (255)、`1` (23) | 无 | 0 (0.0%) | 题面、`Code1` | **存在 5 条异常**：标记为 `0` 但 `ApproachLatency` 非空（见第 3.1 节） |
| `VocalYesNo` | 是否鸣叫反应标记 | 二值：`0` (197)、`1` (81) | 无 | 0 (0.0%) | 题面、`Code1` | **存在 4 条异常**：标记为 `0` 但 `VocalLatency` 非空且有发声记录；实测该列严格等价于 `VocalRelNCalls > 0`（见第 3.2 节） |
| `HeadsUpLatency` | 抬头潜伏期 | 实数，`0.0–10.0`（中位 `2.0`） | 秒 (s) | 210 (75.5%) | `Data02`、`Code1` | 有效值 68 条（与 `HeadsUpYesNo==1` 完全对应）；**含 9 条精确为 `0.0`**（做对数变换须注意） |
| `ApproachLatency` | 靠近潜伏期 | 实数，`2.0–34.0`（中位 `8.0`） | 秒 (s) | 250 (89.9%) | `Data02`、`Code1` | 有效值 **28 条**，比 `ApproachYesNo==1`（23 条）多出 5 条异常值（见第 3.1 节）；条件于 `ApproachYesNo==1` 时范围 `2.0–34.0` |
| `VocalLatency` | 鸣叫潜伏期 | 实数，`0.5–47.8`（中位 `3.2`） | 秒 (s) | 193 (69.4%) | `Data02`、`Code1` | 有效值 **85 条**，比 `VocalYesNo==1`（81 条）多出 4 条（因 `VocalNcalls <= VocalNcallsBefore`，见第 3.2 节） |

### 1.2 其余 27 个辅助字段核查

| 原始字段名 | 中文含义 | 数据类型 / 取值范围 | 单位 | 缺失数 (率) | 定义来源 | 核查备注与待确认项 |
|---|---|---|---|---|---|---|
| `Date` | 实验日期 | 日期字符串（`DD/MM/YYYY`，共 12 天，2022-06-06 至 2022-06-28） | 日期 | 0 (0.0%) | `Data02` | 同一 `expID` 内 100% 一致 |
| `PlaybackTrack` | 播放音轨编号 | 分类（29 个唯一值：`control` 1 条、`flat` 11 条、`mod` 7 条、`tv` 10 条） | 无 | 0 (0.0%) | `Data02`、`Code1`、`Supplementary3` | 多条实验共用同一音轨，形成重复刺激结构；`Code1` 将其作为随机效应 `(1\|CallType:PlaybackTrack)` |
| `HeadsUpDuration` | 抬头持续时间 | 整数，`0–60`（全样本中位 `0`；发生时中位 `22.0`） | 秒 (s) | 0 (0.0%) | 题面、`Code1`（`Heads up duration (s)`） | 最大值截断在 **60 s**（4 条精确为 60）；与 `HeadsUpYesNo==1` 严格一致 |
| `ApproachDuration` | 靠近持续时间 | 整数，`0–60`（全样本中位 `0`；发生时中位 `25.0`） | 秒 (s) | 0 (0.0%) | 题面、`Code1` | 最大值截断在 **60 s**（7 条精确为 60）；与 `ApproachYesNo==1` 严格一致 |
| `ApproachRelDist` | 靠近相对距离比例 | 实数，`0.0–0.9`（发生时取值 `0.167–0.900`） | 无量纲比例 | 0 (0.0%) | `Data02`（数据推断） | 当且仅当 `ApproachYesNo==1` 时 `>0`；**待确认**：推测为“向船靠近距离 / 初始距离”，附件未给公式定义 |
| `VocalNcallsBefore` | 回放前基线鸣叫次数 | 整数，`0–11`（中位 `0`） | 次 (calls) | 0 (0.0%) | `Code1`、`Supplementary3`、原论文 | 原论文（Thiebault et al. 2026）定义为回放前 **60 s (1 min)** 内的鸣叫数 |
| `VocalNcalls` | 回放后观察期内总鸣叫次数 | 整数，`0–19`（中位 `0`） | 次 (calls) | 0 (0.0%) | 题面、`Code1` | 包含所有回放后听到的鸣叫（即使未超过基线 `VocalNcallsBefore`） |
| `VocalRelNCalls` | 回放后相对基线的净增鸣叫次数 | 整数，`0–19`（中位 `0`） | 次 (calls) | 0 (0.0%) | 数据实测验证 | **重要纠偏**：题面第 7 页将 `VocalRelNCalls` 误释为“应答叫声类型”，但实测 278 行中 **100% 满足** `VocalRelNCalls = max(VocalNcalls - VocalNcallsBefore, 0)`，且 `VocalYesNo == (VocalRelNCalls > 0)` |
| `VR1`–`VR19` | 回放后第 1 至第 19 声应答叫声的类型 | 分类：`flat`、`mod`、`tv`、`modflat` | 无 | `VR1`: 193 (69.4%)；递升至 `VR15–19`: 277 (99.6%) | 题面第 7 页、`Code1` | 出现 `Data01` 中不存在的混合标签 **`modflat`**；有 3 行非空 `VR` 个数少于 `VocalNcalls`（见第 3.3 节） |

---

## 2. 基础频数表（总体反应率与 8 类行为组合）

> 配套 CSV：`B_work/tables/data02_overall_response_summary.csv`、`B_work/tables/data02_behavior_combinations_8way.csv`；可视化见 `B_work/figures/fig_B3_data02_behavior_combinations.png`。

### 2.1 按自然叫声（`call`）与对照声（`control`）的总体与分项反应率

| 分组维度 | 组别 | 播放次数 ($N$) | 总体有反应次数 | 总体反应率 (%) | 抬头次数 (率 %) | 鸣叫次数 (率 %) | 靠近次数 (率 %) |
|---|---|---:|---:|---:|---:|---:|---:|
| `Type` | **自然叫声 (`call`)** | **139** | **90** | **64.75%** | 55 (39.57%) | 76 (54.68%) | 23 (16.55%) |
| `Type` | **对照声音 (`control`)** | **139** | **18** | **12.95%** | 13 (9.35%) | 5 (3.60%) | 0 (0.00%) |
| `Type` | **合计 (`ALL`)** | **278** | **108** | **38.85%** | **68 (24.46%)** | **81 (29.14%)** | **23 (8.27%)** |
| `CallType` | `flat`（平直型） | 48 | 29 | 60.42% | 21 (43.75%) | 26 (54.17%) | 4 (8.33%) |
| `CallType` | `mod`（调制型） | 33 | 21 | 63.64% | 15 (45.45%) | 16 (48.48%) | 8 (24.24%) |
| `CallType` | `tv`（双声型） | 58 | 40 | 68.97% | 19 (32.76%) | 34 (58.62%) | 11 (18.97%) |
| `CallType` | `control`（对照声） | 139 | 18 | 12.95% | 13 (9.35%) | 5 (3.60%) | 0 (0.00%) |

*补充（按 `Context × Type` 核对）*：`searching` 情境下 `call` 反应率高达 **94.7%**（36/38，对照 5/38 = 13.2%），明显高于 `commuting`（35/65 = 53.8%，对照 6/65 = 9.2%）与 `after`（19/36 = 52.8%，对照 7/36 = 19.4%）。

### 2.2 抬头（H）、鸣叫（V）、靠近（A）8 类行为组合频数表

编码规则：`(HeadsUpYesNo, VocalYesNo, ApproachYesNo)` 构成 8 个互斥且完备的类别（含三项全为 0 的 `none`）。

| 组合代码 | 组合含义 `(H, V, A)` | `call` 次数 | `call` 占比 (%) | `control` 次数 | `control` 占比 (%) | `flat` ($n=48$) | `mod` ($n=33$) | `tv` ($n=58$) | 总次数 | 总占比 (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `none` | 无反应 `(0,0,0)` | 49 | 35.25% | 121 | 87.05% | 19 | 12 | 18 | 170 | 61.15% |
| `H` | 仅抬头 `(1,0,0)` | 10 | 7.19% | 13 | 9.35% | 2 | 4 | 4 | 23 | 8.27% |
| `V` | 仅鸣叫 `(0,1,0)` | 29 | 20.86% | 5 | 3.60% | 8 | 3 | 18 | 34 | 12.23% |
| `A` | 仅靠近 `(0,0,1)` | 1 | 0.72% | 0 | 0.00% | 0 | 0 | 1 | 1 | 0.36% |
| `HV` | 抬头+鸣叫 `(1,1,0)` | 28 | 20.14% | 0 | 0.00% | 15 | 6 | 7 | 28 | 10.07% |
| `HA` | 抬头+靠近 `(1,0,1)` | 3 | 2.16% | 0 | 0.00% | 1 | 1 | 1 | 3 | 1.08% |
| `VA` | 鸣叫+靠近 `(0,1,1)` | 5 | 3.60% | 0 | 0.00% | 0 | 3 | 2 | 5 | 1.80% |
| `HVA` | 三项全有 `(1,1,1)` | 14 | 10.07% | 0 | 0.00% | 3 | 4 | 7 | 14 | 5.04% |
| **合计校验** | **8 类求和** | **139** | **100.00%** | **139** | **100.00%** | **48** | **33** | **58** | **278** | **100.00%** |

**核对结论**：
- `call` 组 8 类之和 = `49+10+29+1+28+3+5+14 = 139`（核对通过）；`control` 组 8 类之和 = `121+13+5+0+0+0+0+0 = 139`（核对通过）；总计 `278`。
- `control` 组**从未出现任何多行为组合（`HV/HA/VA/HVA` 全为 0）或任何靠近行为（`A` 总计 0）**，且纯抬头（`H`）在 `call`（10 次）与 `control`（13 次）间几乎无差异。

---

## 3. 异常记录表（行为标记为 0 但潜伏期有值 + 次级逻辑核查）

> 配套明细表：`B_work/tables/data02_anomalies_raw.csv`（均保留原始值，未作任何修改）。
> 经全表扫描：**`HeadsUp` 无异常（0 条）**；**`Approach` 有 5 条**标记为 0 但潜伏期有值；**`Vocal` 有 4 条**标记为 0 但潜伏期及鸣叫次数/VR 有值；所有行为均**不存在**“标记为 1 但潜伏期缺失”的情况（0 条）。

### 3.1 A 类核心异常：`ApproachYesNo == 0` 但 `ApproachLatency` 非空（共 5 条）

| 原始 CSV 行号 | `expID` | `Date` | `Context` | `Type` | `CallType` | `Distance` (m) | `Npenguins` | `ResponseYesNo` | `ApproachYesNo` | `ApproachLatency` (原值, s) | `ApproachDuration` (原值, s) | `ApproachRelDist` (原值) |
|---:|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| **47** | 25 | 08/06/2022 | commuting | call | tv | 80 | 10 | 1 | **0** | **8.0** | 0 | 0.0 |
| **92** | 53 | 10/06/2022 | after | call | tv | 20 | 20 | 0 | **0** | **5.0** | 0 | 0.0 |
| **135** | 80 | 16/06/2022 | after | call | flat | 100 | 5 | 1 | **0** | **13.0** | 0 | 0.0 |
| **223** | 129 | 27/06/2022 | commuting | call | tv | 20 | 18 | 1 | **0** | **3.0** | 0 | 0.0 |
| **224** | 130 | 27/06/2022 | commuting | call | tv | 80 | 30 | 1 | **0** | **11.0** | 0 | 0.0 |

*说明*：这 5 条全为 `call` 回放（4 条 `tv`、1 条 `flat`），且 `ApproachDuration = 0`、`ApproachRelDist = 0.0`，唯独 `ApproachLatency` 有 3–13 s 的数值（其中第 92 行连 `ResponseYesNo` 也是 0）。**推测**可能是企鹅出现短暂转向/启动靠近但未达到“持续靠近”判定阈值，或原始录入残留；需由队长 A 确认在潜伏期建模时是否按 `ApproachYesNo == 1` 过滤掉这 5 条（原作 `Code1` 第 66 行采用 `tab$ApproachYesNo > 0` 过滤）。

### 3.2 B 类核心异常：`VocalYesNo == 0` 但 `VocalLatency` 非空（共 4 条，机制已查明）

| 原始 CSV 行号 | `expID` | `Date` | `Context` | `Type` | `CallType` | `Distance` (m) | `Npenguins` | `ResponseYesNo` | `VocalYesNo` | `VocalLatency` (原值, s) | `VocalNcallsBefore` | `VocalNcalls` | `VocalRelNCalls` | `VR1–VR4` 原值 |
|---:|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **60** | 34 | 09/06/2022 | searching | control | control | 80 | 1 | 0 | **0** | **26.8** | 3 | **2** | 0 | `mod, flat` |
| **134** | 80 | 16/06/2022 | after | control | control | 80 | 5 | 0 | **0** | **7.1** | 11 | **4** | 0 | `mod, mod, mod, flat` |
| **236** | 136 | 27/06/2022 | after | call | tv | 50 | 4 | 0 | **0** | **5.4** | 4 | **1** | 0 | `flat` |
| **279** | 160 | 28/06/2022 | searching | call | tv | 40 | 2 | 1 | **0** | **0.8** | 3 | **2** | 0 | `mod, mod` |

*已查明的数据事实*：这 4 条**不是录入错误**，而是由于实验编码规则 `VocalRelNCalls = max(VocalNcalls - VocalNcallsBefore, 0)` 且 `VocalYesNo = 1{VocalRelNCalls > 0}`。在这 4 次试验中，企鹅回放后确实叫了（`VocalNcalls` 为 1–4 声，因而录到了 `VocalLatency` 与 `VR` 类型），但由于**少于回放前 60 s 基线鸣叫数**（`VocalNcallsBefore` 为 3–11 声），净增量为 0，因此被判为“无净增鸣叫反应（`VocalYesNo = 0`）”。（注：原作 `Code1` 第 62 行在算潜伏期时用 `tab$VocalYesNo > 0` 排除了这 4 条，但在 `VocalNcalls` 的 `hurdle_poisson` 模型中直接用了未扣基线的 `VocalNcalls` 并以 `VocalNcallsBefore` 作协变量！）

### 3.3 其他已核查的次级数据边界（供 A 建模避坑）

1. **`HeadsUpLatency == 0.0`（9 条）**：CSV 第 30、38、58、59、83、108、118、126、265 行（均为 `HeadsUpYesNo == 1`）。若做 $\log(\text{Latency})$ 回归，需决定加小偏移（如 `+0.1` 或 `+0.5`）还是改用非零截断/半秒离散口径。
2. **`VR` 非空个数少于 `VocalNcalls`（3 条）**：CSV 第 62 行（`expID=35`，`VocalNcalls=3` 但仅录 2 个 VR）、第 128 行（`expID=76`，3 vs 2）、第 198 行（`expID=115`，3 vs 1），推测个别应答叫声因重叠或噪杂未能判别类型。
3. **配对内协变量变动**：90/139 个 `expID` 的 `call` 与 `control` 行 `Distance` 不同；2 个 `expID` 的 `Npenguins` 不同：`expID=42`（CSV 第 76 行 control `N=3, D=80m` vs 第 77 行 call `N=5, D=100m`）、`expID=66`（CSV 第 116 行 call `N=6, D=80m` vs 第 117 行 control `N=10, D=50m`）。
4. **`expID` 跳号**：编号范围 `1–160`，实际存在 139 个，缺失的 21 个编号为：`17, 22, 27, 28, 43, 49, 50, 57, 71, 72, 74, 75, 77, 82, 91, 106, 121, 126, 155, 158, 159`（推测为野外被剔除的无效试验，如船只干扰或企鹅潜水消失）。

---

## 4. 观察窗口出处核查与待 A 确认问题

### 4.1 观察窗口出处核查
- **赛题附件直接核查**：
  - 题面 PDF、`Code1`、`Code2`、`Supplementary1/3/4` 全文均**未以文字明确写出**观察窗口秒数。
  - 附件视频 `Supplementary2_Video_recordings_of_a_playback_experiment.mp4` 实测总时长为 **44.93 s**（属单次演示剪辑片段，不代表完整观察窗）。
  - `Data02` 实测边界呈现明确的 **60 s 上限截断**：`HeadsUpDuration` 最大值为 **60 s**（CSV 第 80、126、170、274 行共 4 条触顶 60 s）；`ApproachDuration` 最大值为 **60 s**（CSV 第 2、18、80、174、227、234、279 行共 7 条触顶 60 s）；`VocalLatency` 最大值 **47.8 s**（全样本 `< 60 s`），`HeadsUpLatency` 最大 **10.0 s**，`ApproachLatency` 最大 **34.0 s**。
  - **关键细节**：`HeadsUpLatency + HeadsUpDuration` 最大为 **63 s**（如第 170 行 `3 + 60`），`ApproachLatency + ApproachDuration` 最大为 **77 s**（如第 234 行 `17 + 60`），说明持续时间上限 60 s 可能是从行为开始起最多计 60 s，或总记录时长涵盖回放后 60 s 以上的追踪。
- **原始文献出处**：
  - 本数据集对应原论文为 *Thiebault, A., Huetz, C., Aubin, T., Pichegru, L., Carpenter-Kling, T., McInnes, A., & Charrier, I. (2026). Contact and recruit – the importance of acoustic communication in the foraging strategy of a flightless seabird. Open Research Europe*。文中采用**回放前 60 s（1 min）基线发声记录**（对应 `VocalNcallsBefore`）与**回放后 60 s（1 min）行为响应观察窗口**。

### 4.2 集中交由队长 A 确认的 5 个问题
1. **A 类 5 条 `ApproachYesNo==0` 但 `ApproachLatency` 非空记录**：在 Q3 潜伏期与响应建模中，是否统一按 `ApproachYesNo == 1` 过滤（忽略这 5 条的潜伏期原值，与 `Code1` 口径一致）？
2. **B 类 4 条 `VocalYesNo==0` 但 `VocalLatency` 非空记录**：在 Q3 潜伏期模型中，是按 `VocalYesNo == 1`（$n=81$，仅净增发声，与 `Code1` 潜伏期统计一致）还是按 `VocalNcalls > 0`（$n=85$，含基线已发声）建第二段模型？
3. **9 条 `HeadsUpLatency == 0.0`**：对数潜伏期回归中采用的零值处理口径是什么（如 `+0.1 s`、`+0.5 s` 或 `clip(lower=0.1)`）？
4. **删失 vs 两段式（Hurdle）口径**：鉴于无反应比例高达 70.9%–91.7% 且观察窗为 60 s，确认是否最终锁定“两段式（第一段发生概率 + 第二段条件于发生的潜伏期）”并在论文中说明 60 s 观察窗及为何不采用朴素右删失 AFT？
5. **`expID` 与 `PlaybackTrack` 重复观测处理**：确认 Q3 正式模型是否同时纳入 `expID`（配对聚类/随机截距）和 `PlaybackTrack`（音轨重复），以及是否按 `Type`/`CallType` 处理 90 对内变动的 `Distance`？
