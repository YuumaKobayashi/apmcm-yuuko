# Merge-Ready English Draft: Experimental Background, Data Description, Audit, and Exploratory Figure Interpretations

*(Note: This file is written in pure academic English for direct integration into the team's LaTeX manuscript. All numeric values are verified against the raw CSV attachments in `2026 APMCM Problem C/date/` and reproducible via `B_work/scripts/`.)*

---

## 1. Background and Ecological Context

The African penguin (*Spheniscus demersus*) is an endangered seabird endemic to the coastal waters of southern Africa. According to the Southern African Foundation for the Conservation of Coastal Birds (SAFCCB), its wild population has declined at an average annual rate of approximately 8%, prompting projections that wild populations could face functional extinction by 2035 [1]. Reflecting this rapid decline, the International Union for Conservation of Nature (IUCN) classifies the species as Critically Endangered [1].

Although African penguins breed, molt, and rest on land, they forage in open coastal waters where inter-individual distances fluctuate continuously and surface waves, glare, and turbidity severely restrict visual signaling [1]. Under such marine conditions, loud sea-surface vocalizations provide a vital mechanism for maintaining group cohesion, recognizing conspecifics, and recruiting companions into coordinated foraging aggregations [1, 2]. Prior bioacoustic research distinguishes three primary sea-surface call types—flat (`flat`), modulated (`mod`), and two-voice (`tv`)—and investigates how acoustic signals degrade across the air-water boundary and elicit behavioral reactions in wild foraging groups [1, 2].

From a mathematical modeling perspective, effective acoustic communication at sea operates as a **two-stage serial bottleneck**:
1. **Physical channel transmission**: A vocalization must retain sufficient spectro-temporal fidelity over distance $d$ to remain recognizable above marine ambient noise.
2. **Receiver behavioral decision**: Even when perceived, nearby penguins modulate their overt responses—head-raising (vigilance/detection), vocalizing (contact), and approaching (recruitment)—depending on behavioral context, call type, distance, and group size.

Quantifying both stages and coupling them into an operational communication-effectiveness index is essential for evaluating how increasing maritime noise and adverse sea states compress penguin communication ranges and for designing evidence-based foraging-habitat conservation policies.

---

## 2. Experimental Protocol and Dataset Overview

The provided empirical dataset originates from field bioacoustic recordings, controlled sound-propagation trials, and at-sea playback experiments conducted on wild African penguins along the South African coast (primarily False Bay and Sea Point; Zenodo record `21376649`) [1, 2]. Across all attachments, **11 CSV data files** (`Data01`–`Data11`), **2 reference R scripts** (`Code1`–`Code2`), and **5 supplementary materials** (`Supplementary1`–`Supplementary5`) document three coordinated experimental modules, summarized in Table 1.

### Table 1. Summary of Empirical Datasets Used in Modeling

| Dataset ID | File Name in `date/` | Experimental Module | Dimensions | Primary Grouping / Structure | Valid Observations & Missingness |
|---|---|---|---|---|---|
| `Data01` | `Data01_AfricanPenguins_seasurface_calls_acoustics.csv` | Sea-surface call acoustic measurements | 108 rows $\times$ 11 cols | 3 call types: `flat` ($n=44$), `mod` ($n=40$), `tv` ($n=24$); 16 dates (2021–2022), 2 sites (`FalseBay`: 105, `Seapoint`: 3) | `Duration`, `F01`, `Fpeak`, `Q25`, `Q50`, `Q75`: 108/108 valid; `F02`: 24/108 (`tv` only); `PulseRate`: 54/108 (`mod`: 34/40, `tv`: 20/24, `flat`: 0/44) |
| `Data02` | `Data02_AfricanPenguins_playbacks_data.csv` | At-sea playback behavioral experiments | 278 rows $\times$ 40 cols | 139 paired trials (`expID` 1–160, 21 skipped IDs), each with 1 `call` and 1 `control`; 3 contexts (`commuting`: 130, `searching`: 76, `after`: 72); 29 `PlaybackTrack` levels | Zero missingness in design/binary flags; latencies populated when behavior recorded (`HeadsUp`: 68, `Approach`: 28, `Vocal`: 85; see Section 3.2) |
| `Data03`–`05` | `Data03..05_correlation1m_*_spectrogram.csv` | Signal degradation (spectrogram correlation vs. 1 m ref.) | 3 files $\times$ (300 rows $\times$ 7 cols) | 3 call types (`flat`, `mod`, `tv`) across 7 distances: $d \in \{4, 8, 16, 32, 64, 128, 256\}$ m | `flat`: 1,960/2,100 valid (230–300/dist); `mod`: 2,030/2,100 (230–300/dist); `tv`: 1,860/2,100 (190–300/dist) |
| `Data06`–`08` | `Data06..08_correlation1m_*_amplitude_spectrum.csv` | Signal degradation (amplitude spectrum correlation vs. 1 m ref.) | 3 files $\times$ (300 rows $\times$ 7 cols) | Same $3 \times 7$ distance design as `Data03`–`05` | Exact row-for-row identical missingness mask as `Data03`–`05` per call type |
| `Data09`–`11` | `Data09..11_correlation1m_*_envelope.csv` | Signal degradation (amplitude envelope correlation vs. 1 m ref.) | 3 files $\times$ (300 rows $\times$ 7 cols) | Same $3 \times 7$ distance design as `Data03`–`05` | Exact row-for-row identical missingness mask as `Data03`–`05` per call type |
| `Supp. 1–5` | `Supplementary1`–`5` (PDFs, MP4, 3 WAVs) | Protocol verification & qualitative reference | 3 PDFs, 1 MP4 (44.93 s), 3 WAVs (1.00–1.21 s, 12 kHz, 16-bit mono) | Group-size distribution ($N=139$), playback video clip, Bayesian hurdle summaries, GAM degradation reference, exemplar call audio | Used strictly for protocol alignment and qualitative acoustic verification |

### 2.1 Sea-Surface Call Acoustic Dataset (`Data01`)
`Data01` compiles eight quantitative acoustic parameters extracted from $N = 108$ sea-surface calls: call duration (`Duration`, s), first and second fundamental frequencies (`F01`, `F02`, Hz), peak frequency (`Fpeak`, Hz), spectral energy quartiles (`Q25`, `Q50`, `Q75`, Hz), and modulation pulse rate (`PulseRate`, pulses/s). Samples are unbalanced across the three types (`flat`: 44, 40.7%; `mod`: 40, 37.0%; `tv`: 24, 22.2%).

### 2.2 At-Sea Playback Experiment Dataset (`Data02`)
`Data02` records $N = 278$ playback exposures collected across 12 field days in June 2022, structured as **139 paired experiments** (`expID`). In each experiment, a focal penguin group (group size `Npenguins`: range 1–40, median = 8, IQR = 3–15, mean = 10.76) experienced one natural penguin call (`Type = call`; `flat`: 48, `mod`: 33, `tv`: 58) drawn from 28 distinct audio tracks (11 `flat`, 7 `mod`, 10 `tv`) and one matched control broadcast (`Type = control`, 139 trials). Playback order was counterbalanced across trials (81 trials presented `call` first; 58 presented `control` first). Broadcast distances ranged from 5 m to 200 m (median = 80 m; 13 discrete levels) across three behavioral contexts: `commuting` ($n = 130$), `searching` ($n = 76$), and `after` feeding ($n = 72$).

Three behavioral responses were scored: head-raising (`HeadsUpYesNo`, `HeadsUpLatency`, `HeadsUpDuration`), approaching the vessel (`ApproachYesNo`, `ApproachLatency`, `ApproachDuration`, `ApproachRelDist`), and vocal responding (`VocalYesNo`, `VocalLatency`, `VocalNcallsBefore`, `VocalNcalls`, `VocalRelNCalls`, and sequential response call types `VR1`–`VR19`). Consistent with the underlying field protocol [2] and empirical duration truncation in `Data02`, baseline vocalization (`VocalNcallsBefore`) was recorded over a **60 s (1 min) pre-playback window**, and post-playback behavioral responses were tracked over a **60 s (1 min) observation window** (both `HeadsUpDuration` and `ApproachDuration` cap at exactly 60 s across 4 and 7 trials, respectively, while all observed `VocalLatency` values fall below 47.8 s).

### 2.3 Signal Propagation Degradation Datasets (`Data03`–`Data11`)
`Data03`–`Data11` quantify how faithfully calls recorded at seven geometrically spaced propagation distances ($d = 4, 8, 16, 32, 64, 128, 256$ m) correlate with a 1 m near-field reference recording across three complementary acoustic representations:
- **Spectrogram correlation** (`Data03`–`05`): captures joint time–frequency modulation structure;
- **Amplitude-spectrum correlation** (`Data06`–`08`): captures energy distribution across frequency bands;
- **Amplitude-envelope correlation** (`Data09`–`11`): captures temporal amplitude modulation patterns.

Each file contains a $300 \times 7$ matrix of correlation coefficients bounded strictly within $[0.051, 0.995]$. Valid replicate counts per distance range from 190 to 300 (all exact multiples of 10), yielding overall completeness rates of 93.33% (`flat`: 1,960/2,100), 96.67% (`mod`: 2,030/2,100), and 88.57% (`tv`: 1,860/2,100). Crucially, missingness masks are **100% row-for-row identical** across the three metrics for each call type, confirming that every valid cell $(i, d)$ represents a matched measurement of the same broadcast replicate across all three acoustic representations.

---

## 3. Data Quality Audit and Preprocessing Safeguards

Before formal modeling, all 11 CSV datasets underwent a systematic integrity audit without altering raw values. Six structural characteristics directly inform model specification:

1. **Structural Missingness and Label Leakage Prevention (`Data01`)**:
   - `F02` is populated in 24/24 `tv` calls (100%) and absent in 44/44 `flat` and 40/40 `mod` calls (0%), because a second fundamental frequency is the *defining property* of a two-voice call. Including `F02` (or its non-null indicator) in a general classifier introduces tautological target leakage.
   - `PulseRate` is structurally absent in all 44/44 `flat` calls (0% valid) and available only for `mod` (34/40, 85.0%) and `tv` (20/24, 83.3%). Consequently, three-group nonparametric tests apply only to the six complete features (`Duration`, `F01`, `Fpeak`, `Q25`, `Q50`, `Q75`), whereas `PulseRate` supports a two-group comparison between `mod` and `tv`.
2. **Bimodal Peak Frequency Distribution (`Data01`)**:
   - Exactly 28 calls (`flat`: 4, `mod`: 15, `tv`: 9) exhibit `Fpeak < 500 Hz`, and 28 calls satisfy `Q25 > Fpeak` (27 overlapping). In harmonic calls where a single narrow fundamental bin (~240–300 Hz) slightly exceeds upper harmonic peaks while >75% of cumulative energy resides above 500 Hz, `Fpeak` shifts abruptly to the fundamental band. This bimodality inflates `Fpeak` variance in `mod` and `tv`, favoring robust rank-based tests and spectral median (`Q50`) / fundamental (`F01`) features.
3. **Exact Coding Rule of Net Vocal Response (`Data02`)**:
   - Full-table verification across all 278 rows proves two exact identities (0 exceptions):
     $$\text{VocalRelNCalls} = \max(\text{VocalNcalls} - \text{VocalNcallsBefore},\, 0), \qquad \text{VocalYesNo} = \mathbb{I}(\text{VocalRelNCalls} > 0).$$
   - Thus `VocalRelNCalls` measures the net post-playback call increase relative to the 60 s pre-playback baseline (whereas `VR1`–`VR19` store the sequential call types, including a hybrid `modflat` label).
4. **Flag-Zero Non-Null Latency Audit (`Data02`)**:
   - Overall response consistency is exact: `ResponseYesNo` equals `HeadsUpYesNo | ApproachYesNo | VocalYesNo` in 278/278 rows (0 discrepancies), and `HeadsUp` exhibits zero flag–latency anomalies.
   - Four rows (`expID` = 34, 80, 136, 160; CSV lines 60, 134, 236, 279) have `VocalYesNo = 0` alongside non-null `VocalLatency` (0.8–26.8 s) and positive `VocalNcalls` (1–4) strictly because post-playback calls did not exceed baseline `VocalNcallsBefore` (3–11).
   - Five rows (`expID` = 25, 53, 80, 129, 130; CSV lines 47, 92, 135, 223, 224) have `ApproachYesNo = 0`, `ApproachDuration = 0`, and `ApproachRelDist = 0`, yet record a non-null `ApproachLatency` (3–13 s). All 9 records are flagged and preserved verbatim; conditional latency modeling explicitly follows the confirmed positive-response indicator (`*YesNo == 1`, consistent with `Code1`) unless otherwise noted.
   - Nine `HeadsUpYesNo == 1` rows have `HeadsUpLatency == 0.0` s (instantaneous or ongoing vigilance at playback onset), requiring a small positive floor or offset prior to logarithmic transformation.
5. **Repeated-Measures Hierarchy and Within-Pair Drift (`Data02`)**:
   - Because wild penguins swim between paired broadcasts, `Distance` differs between the `call` and `control` exposures in **90 of 139** `expID` pairs, and `Npenguins` differs in **2 pairs** (`expID = 42, 66`). Moreover, 28 natural tracks are reused across 139 call playbacks. Modeling must therefore account for clustering via `expID` and `PlaybackTrack` while treating `Distance` and `Npenguins` at the exposure level.
   - Sample sizes at long playback distances are sparse: at $d = 150$ m, only 8 natural call trials exist (`flat`: 3, `mod`: 3, `tv`: 2; plus 8 controls), restricting strong distance-stratified inference beyond ~100 m.
6. **Cross-Metric Scale Disparity and Non-Monotonic Near-Field Propagation (`Data03`–`Data11`)**:
   - At the closest measured distance ($d = 4$ m), mean raw correlations for spectrogram (0.824–0.908) and amplitude spectrum (0.825–0.923) exceed envelope correlations (0.626–0.675) by ~0.22–0.27. Applying an unnormalized reliable-recognition threshold of $0.7$ directly to raw envelope correlation yields no valid solution for `flat` (4 m mean 0.650) or `tv` (4 m mean 0.626). Normalizing each metric to its 4 m reference ($F_k(d) = \bar{r}_k(d)/\bar{r}_k(4\text{ m})$) resolves this scale mismatch while preserving relative attenuation dynamics.
   - Minor filename conventions differ between the problem statement text (`two_voice`, `amplitude_envelope`) and the supplied CSV files (`twovoice`, `envelope`), which is standardized in all loading scripts.

---

## 4. Confirmed Exploratory Figures: Captions and Interpretations

*(Each interpretation corresponds directly to verified CSV tables and 300 DPI English figures in `B_work/figures/`.)*

### Figure B1 (`fig_B1_data01_acoustic_features_comparison.png`) & Figure B2 (`fig_B2_data01_spectral_profile_by_calltype.png`)
- **Suggested Caption (Fig. B1)**: *Distribution of six acoustic parameters across African penguin sea-surface call types (`flat`: $n=44$; `mod`: $n=40$; `tv`: $n=24$; `Data01`, $N=108$). Boxplots indicate interquartile ranges and medians (bold horizontal bars); individual observations are jittered. `F02` is uniquely present in two-voice calls (median = 303.5 Hz, IQR = 299.8–315.8 Hz) and `PulseRate` is structurally absent in flat calls ($n=0/44$).*
- **Suggested Caption (Fig. B2)**: *Spectral frequency profile (median and IQR across `F01`, `F02`, `Q25`, `Fpeak`, `Q50`, and `Q75`) comparing flat, modulated, and two-voice sea-surface calls (`Data01`, $N=108$).*
- **Key Interpretation**:
  - Two-voice calls exhibit the lowest fundamental frequency (`F01` median = 274.5 Hz vs. 287.0 Hz for `mod` and 298.0 Hz for `flat`) and lowest spectral energy center (`Q50` median = 844.5 Hz vs. 864.5 Hz for `mod` and 908.0 Hz for `flat`), alongside a slightly higher mean duration (0.415 s vs. 0.398 s for `mod` and 0.371 s for `flat`) and an exclusive second fundamental frequency (`F02` median = 303.5 Hz).
  - Despite these systematic median shifts, interquartile ranges overlap substantially across all six complete features, and `Fpeak` exhibits pronounced downward bimodality in `mod` and `tv` (lower quartile drops to 286.8 Hz and 296.0 Hz). Acoustically, lower fundamental and median frequencies together with dual-source redundancy (`F01` + `F02`) provide a physical basis for superior long-range propagation robustness in two-voice calls.

### Figure B3 (`fig_B3_data02_behavior_combinations.png`)
- **Suggested Caption**: *Behavioral response combinations in at-sea playback experiments (`Data02`, $N=278$). (a) Frequency and percentage of all eight mutually exclusive combinations of head-raising (H), vocalizing (V), and approaching (A) under natural calls ($n=139$) versus control sounds ($n=139$). (b) Stacked positive response composition stratified by playback stimulus type (`control`, `flat`, `mod`, `tv`).*
- **Key Interpretation**:
  - Natural calls elicited an overall behavioral response in **64.75%** of trials (90/139), five times the **12.95%** baseline rate under control sounds (18/139).
  - Crucially, control broadcasts induced **zero approach responses (0/139)** and **zero multi-behavior combinations (`HV`, `HA`, `VA`, `HVA` = 0)**; control reactions consisted almost exclusively of isolated head-raising (`H`: 13/139, 9.35%)—indistinguishable in count from isolated `H` under natural calls (10/139, 7.19%)—and rare isolated vocalizations (`V`: 5/139, 3.60%).
  - In contrast, composite responses involving vocalization (`V`, `HV`, `VA`, `HVA`: 76/139, 54.68%) and vessel approach (`A`, `HA`, `VA`, `HVA`: 23/139, 16.55%) are strongly call-specific. Across natural call types, overall response rate increases modestly from `flat` (60.42%, 29/48) to `mod` (63.64%, 21/33) and `tv` (68.97%, 40/58), while context exerts an even stronger raw effect (`searching` calls: 94.74%, 36/38 vs. `commuting`: 53.85%, 35/65 and `after`: 52.78%, 19/36).

### Figure B4 (`fig_B4_data03_11_raw_vs_normalized_degradation.png`)
- **Suggested Caption**: *Empirical signal-degradation profiles from 4 m to 256 m across spectrogram, amplitude-spectrum, and amplitude-envelope correlations (`Data03`–`Data11`, $N=190$–$300$ replicates per distance). Top panels (a–c) show raw mean $\pm$ SD correlations with 1 m reference calls; bottom panels (d–f) show 4 m-normalized relative fidelity $F_k(d) = \bar{r}_k(d)/\bar{r}_k(4\text{ m})$. Horizontal reference lines mark thresholds 0.5 and 0.7.*
- **Key Interpretation**:
  - Raw envelope correlations begin markedly lower at 4 m (0.626–0.675) than spectrogram and amplitude-spectrum correlations (0.824–0.923), demonstrating why metric-specific normalization is mandatory prior to composite fidelity construction and threshold inversion.
  - Across all nine empirical series, decay is non-monotonic in the near field (4–64 m)—often peaking slightly at 8 m (e.g., normalized `mod` envelope = 1.12, `tv` spectrogram = 1.07) due to near-field sea-surface reflection/interference—followed by a steep roll-off between 64 m and 256 m.
  - At long distance ($d = 128$ m), relative fidelity ranks strictly **`tv` > `mod` > `flat`** across all three independent metrics (`tv`: 0.90 / 0.94 / 0.72; `mod`: 0.71 / 0.78 / 0.54; `flat`: 0.45 / 0.49 / 0.33 for spectrogram, amplitude spectrum, and envelope, respectively), confirming the superior long-range transmission robustness of two-voice calls.

---

## 5. Preliminary References (APMCM Format)

[1] Organizing Committee of the APMCM, 2026 APMCM Problem C: Acoustic Communication and Playback Responses of African Penguins at Sea, https://www.saikr.com/vse/apmcm26, 2026-11-26.
[2] A. Thiebault, C. Huetz, T. Aubin, L. Pichegru, T. Carpenter-Kling, A. McInnes, I. Charrier, Contact and recruit – the importance of acoustic communication in the foraging strategy of a flightless seabird[J], Open Research Europe, 2026, 6: 343. (Dataset archived at https://zenodo.org/records/21376649, 2026-11-26.)
