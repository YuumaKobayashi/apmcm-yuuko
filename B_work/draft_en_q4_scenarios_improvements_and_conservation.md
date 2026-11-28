# Merge-Ready English Draft: Problem 4 Noise Scenarios, Experimental Improvements, and Conservation Recommendations

*(Note: Written in pure academic English for direct integration into the Problem 4 and Conclusion sections of the LaTeX manuscript. Quantitative range-compression values are computed reproducibly via `B_work/scripts/generate_q4_noise_reference.py` and match the team's 4 m-normalized geometric-mean logistic fidelity baseline. Slots marked `[ALIGN_WITH_A_Q4]` indicate where final coupled-index numbers from Model 4 can be inserted if weighted differently.)*

---

## 1. Acoustic Masking Scenarios: Elevated Ambient Noise and Adverse Sea Conditions

Increased maritime traffic, wind-generated breaking waves, and rough sea states degrade sea-surface communication through two coupled mechanisms: (i) **signal-to-noise ratio (SNR) reduction**, which requires a higher pristine correlation threshold $T$ for a receiver to reliably discriminate a conspecific call from background masking, and (ii) **uniform correlation degradation**, in which wave scattering and broadband ambient noise depress measured signal correlation by a fraction $\delta \in [0.05, 0.20]$ across all distances.

Using the 4 m-normalized composite fidelity model $F(d) = a / [1 + (d/d_{50})^p]$ (`flat`: $d_{50}=106.1$ m, $p=1.57$; `mod`: $d_{50}=177.5$ m, $p=2.20$; `tv`: $d_{50}=215.0$ m, $p=3.65$), an overall correlation reduction $\delta$ shifts the effective recognition condition from $F(d) \ge T$ to $(1-\delta)F(d) \ge T$, or equivalently $F(d) \ge T/(1-\delta)$. Because foraging recruitment operates across a two-dimensional sea surface, a linear contraction in effective communication radius $R_{\text{eff}}$ induces a **quadratic contraction in effective acoustic coverage area** $A_{\text{eff}} = \pi R_{\text{eff}}^2$. Table 1 and Figure B5 summarize the resulting spatial compression. `[ALIGN_WITH_A_Q4: Replace or supplement with expected responding individuals E_resp if Model 4 uses an integral effectiveness threshold.]`

### Table 1. Changes in Effective Communication Radius and Foraging Coverage Area Under Noise Scenarios

| Scenario Type | Parameter Setting | `flat` Radius (m) / Area (ha) | `mod` Radius (m) / Area (ha) | `tv` Radius (m) / Area (ha) | Relative Area Loss (`flat` / `mod` / `tv`) |
|---|---|---|---|---|---|
| **Baseline (Potential)** | $T = 0.50,\ \delta = 0\%$ | 106.4 m / 3.56 ha | 178.0 m / 9.95 ha | 212.0 m / 14.12 ha | Baseline ($0.0\%$ / $0.0\%$ / $0.0\%$) |
| **Stricter Threshold** | $T = 0.60,\ \delta = 0\%$ | 82.2 m / 2.12 ha | 148.1 m / 6.89 ha | 189.0 m / 11.22 ha | $-40.3\%$ / $-30.8\%$ / $-20.5\%$ |
| **Stricter Threshold (Reliable)** | $T = 0.70,\ \delta = 0\%$ | 62.1 m / 1.21 ha | 121.2 m / 4.62 ha | 166.4 m / 8.70 ha | $-66.0\%$ / $-53.6\%$ / $-38.4\%$ |
| **Noise Attenuation ($T=0.50$)** | $\delta = 5\%$ | 99.5 m / 3.11 ha | 169.7 m / 9.04 ha | 205.8 m / 13.30 ha | $-12.6\%$ / $-9.1\%$ / $-5.8\%$ |
| | $\delta = 10\%$ | 92.3 m / 2.68 ha | 160.8 m / 8.13 ha | 199.0 m / 12.45 ha | $-24.7\%$ / $-18.3\%$ / $-11.8\%$ |
| | $\delta = 15\%$ | 84.8 m / 2.26 ha | 151.4 m / 7.20 ha | 191.6 m / 11.54 ha | $-36.5\%$ / $-27.6\%$ / $-18.3\%$ |
| | $\delta = 20\%$ | 76.9 m / 1.86 ha | 141.2 m / 6.26 ha | 183.4 m / 10.57 ha | $-47.8\%$ / $-37.1\%$ / $-25.1\%$ |
| **Noise Attenuation ($T=0.70$)** | $\delta = 5\%$ | 55.3 m / 0.96 ha | 111.7 m / 3.92 ha | 157.8 m / 7.82 ha | $-20.7\%$ / $-15.2\%$ / $-10.1\%$ |
| | $\delta = 10\%$ | 48.0 m / 0.72 ha | 101.0 m / 3.20 ha | 147.6 m / 6.84 ha | $-40.2\%$ / $-30.7\%$ / $-21.3\%$ |
| | $\delta = 15\%$ | 40.0 m / 0.50 ha | 88.7 m / 2.47 ha | 135.2 m / 5.74 ha | $-58.4\%$ / $-46.5\%$ / $-34.0\%$ |
| | $\delta = 20\%$ | 31.0 m / 0.30 ha | 74.0 m / 1.72 ha | 118.6 m / 4.42 ha | $-75.1\%$ / $-62.8\%$ / $-49.2\%$ |

*(Coverage area is computed as $A = \pi R^2 / 10^4$ in hectares; percentage area loss under $T=0.70$ attenuation is measured relative to the unattenuated $T=0.70$ baseline.)*

### Key Findings from Noise Scenario Analysis
1. **Differential Vulnerability Across Call Types**: Raising the required recognition threshold from $T=0.50$ to $T=0.70$ reduces the effective radius of `flat` calls by **41.7%** (losing **66.0%** of spatial coverage), whereas `tv` calls contract by only **21.5%** in radius (**38.4%** in area) owing to their steeper far-field roll-off exponent ($p=3.65$ vs. $1.57$) and dual-fundamental redundancy [2, 3].
2. **Severe Spatial Fragmentation Under Compound Masking**: Under the stringent criterion ($T=0.70$) combined with a 20% global correlation reduction ($\delta=20\%$), `flat` calls collapse to a **31.0 m** radius (**0.30 ha**, a **75.1%** loss of active area). Although `tv` calls remain the most resilient—retaining a **118.6 m** radius (nearly double the unmasked reliable radius of `flat` calls)—they still suffer a **49.2% contraction in recruitment area** (from 8.70 ha to 4.42 ha).
3. **Behavioral Implications for Group Recruitment**: As established in Problem 3, vigilance detection (`HeadsUp`) decays steeply with distance while conditional vocal response probability remains stable once a signal is recognized, and `searching` penguins respond to 94.74% of detected calls. Consequently, ambient noise primarily throttles **stage-one physical detection** rather than behavioral motivation: shrinking the acoustic horizon fragments scattered `searching` individuals before group recruitment can initiate `[ALIGN_WITH_A_Q4: cite exact % drop in expected responding individuals from Model 4]`.

### Suggested Caption for Figure B5 (`fig_B5_q4_noise_range_compression.png`)
*Sensitivity of effective communication radius across African penguin sea-surface call types under marine noise and sea-state scenarios. (a) Radius contraction when tightening recognition thresholds from $T=0.50$ to $0.60$ and $0.70$. (b) Radius contraction under uniform $0\%$–$20\%$ reductions in signal correlation across all distances for potential ($T=0.50$, solid) and reliable ($T=0.70$, dashed) criteria.*

---

## 2. Sample Limitations and Proposed Improvements for Future Playback Experiments

Empirical auditing of `Data01`–`Data11` identified six structural sample limitations that constrain statistical power and mechanistic inference. We propose targeted experimental upgrades for future field campaigns:

1. **Resolve Far-Field Sample Sparsity via Stratified Distance Sampling (100–250 m)**:
   - *Limitation*: In `Data02`, natural call trials are heavily concentrated at 50–100 m ($n=90/139$), whereas $d=150$ m contains only **8 natural call playbacks** (`flat`: 3, `mod`: 3, `tv`: 2) and $d=200$ m contains only 8, despite `Data03`–`11` showing that critical signal roll-off for `mod` and `tv` occurs between 128 m and 256 m.
   - *Improvement*: Implement a balanced, pre-allocated distance-stratified block design across $\{25, 50, 100, 150, 200, 250\}$ m ($\ge 15$ replicates per call type $\times$ distance cell) to directly bridge the behavioral transition zone with the physical degradation knee.
2. **Eliminate Unmeasured Within-Pair Drift Using Continuous Rangefinder / Drone Tracking**:
   - *Limitation*: Wild penguin movement caused broadcast distance `Distance` to shift between paired `call` and `control` trials in **90 of 139** experiments (`expID`), and altered group counts `Npenguins` in 2 pairs (`expID = 42, 66`). Discrete visual distance bins also introduce rounding error into `ApproachRelDist`.
   - *Improvement*: Pair boat-mounted laser rangefinders with overhead UAV (drone) photogrammetry to log continuous inter-individual trajectories $(x_i(t), y_i(t))$ from $-60$ s to $+120$ s relative to broadcast onset.
3. **Resolve Group-Level Aggregation Bias with Synchronized Hydrophone–Microphone Arrays**:
   - *Limitation*: `Data02` records group-level outcomes (`ResponseYesNo`, `VocalNcalls`) over groups of 1–40 birds (`Npenguins` median = 8) without identifying *how many distinct individuals* responded—the central parameter uncertainty in Problem 4.
   - *Improvement*: Deploy a compact 4-element surface microphone + underwater hydrophone array on the research vessel to localize individual callers via time-difference-of-arrival (TDOA), directly measuring the per-capita response fraction $\eta \in (0, 1]$.
4. **Co-Measure In-Situ Ambient Noise Levels and Sea-State Covariates**:
   - *Limitation*: Neither `Data02` nor `Data03`–`11` logs contemporaneous ambient sound pressure levels (dB SPL in the 100–2,000 Hz band), wind speed, swell height (Beaufort scale), or nearby vessel AIS distances, forcing Problem 4 noise scenarios to rely on parametric threshold/percentage shifts.
   - *Improvement*: Record calibrated broadband and octave-band ambient SPL alongside environmental telemetry during every playback and propagation trial so recognition probability can be modeled directly as a function of received SNR.
5. **Expand Stimulus Track Diversity and Multi-Colony Geographic Coverage**:
   - *Limitation*: `Data02` reuses only 28 exemplar tracks (`flat`: 11, `mod`: 7, `tv`: 10), risking pseudoreplication, while `Data01` draws 105 of 108 calls from a single bay (`FalseBay`, with only 3 `tv` calls from `Seapoint`).
   - *Improvement*: Construct unique exemplar tracks per trial (preventing stimulus pseudoreplication) and replicate experiments across oceanographically distinct colonies (e.g., Algoa Bay, Robben Island, Stony Point) [4].
6. **Extend Observation Windows and Standardize Sub-Threshold Response Protocols**:
   - *Limitation*: Both `HeadsUpDuration` (4 trials) and `ApproachDuration` (7 trials) right-truncate at 60 s, and 5 `ApproachYesNo = 0` trials record positive `ApproachLatency` (3–13 s) with zero duration, creating coding ambiguity.
   - *Improvement*: Extend post-playback observation to 120–180 s for slow swimming approaches and define explicit quantitative kinematic thresholds (e.g., net displacement $>2$ m toward source) to eliminate binary-versus-latency discrepancies.

---

## 3. Conservation Recommendations for Foraging Habitats: Conditions and Limitations

African penguins forage in coastal shipping lanes where commercial vessels, ship-to-ship (STS) bunkering, and small-craft traffic generate intense low-frequency cavitation noise (100–1,000 Hz) [4, 5]. Because our `Data01` audit shows that sea-surface call fundamentals (`F01`: 221–334 Hz; `F02`: 259–330 Hz) and core spectral energy (`Q25`–`Q50`: 495–908 Hz) fall **squarely inside the dominant vessel-noise band**, anthropogenic noise directly masks long-range contact and recruitment signals. Empirical studies in Algoa Bay confirm that offshore bunkering doubled ambient noise (+2 dB SPL) and coincided with severe local breeding population collapse [4]. Grounded in our quantitative modeling, we propose four targeted management interventions (Table 2).

### Table 2. Summary of Acoustic Conservation Measures, Applicable Conditions, and Limitations

| Recommendation | Quantitative & Ecological Basis | Applicable Conditions | Key Limitations & Constraints |
|---|---|---|---|
| **R1. Mandatory Slow-Steaming Zones ($\le 10$ knots) & 500 m Vessel Standoff Around Foraging Flocks** | A 10%–20% noise-induced fidelity loss shrinks reliable `tv` foraging coverage by 21.3%–49.2% and `flat` coverage by 40.2%–75.1% (Table 1). Reducing vessel speed lowers propeller cavitation SPL in the 200–1,000 Hz penguin vocal band. | Coastal transit corridors intersecting known penguin foraging grounds (within 20 km of breeding islands) under calm-to-moderate sea states (Beaufort $\le 3$) where vessel noise dominates ambient levels. | Ineffective under storm/high-wind sea states (Beaufort $\ge 5$) where natural wave-breaking noise masks calls regardless of vessel speed; requires AIS monitoring capacity for enforcement. |
| **R2. Acoustic Buffer Zones ($\ge 20$ km) Prohibiting Offshore STS Bunkering & Industrial Anchoring Near Colonies** | Continuous stationary noise from STS bunkering in Algoa Bay elevated ambient noise by +2 dB SPL and contributed to local colony collapse [4]; seismic airguns similarly trigger spatial avoidance [5]. | Enclosed or semi-enclosed bays (e.g., False Bay, Algoa Bay) where acoustic reflections trap low-frequency noise and overlap high-density colony foraging halos. | High economic and port-logistics opportunity costs; penguins tracking pelagic prey (sardine/anchovy) outside fixed 20 km boundaries remain exposed unless buffers dynamically track prey distributions. |
| **R3. Context-Targeted Quiet Windows During Peak Prey-Searching Hours & Moratoria on Marine Surveys** | Playback modeling shows `searching` penguins exhibit a **94.74%** call response rate (vs. ~53% in `commuting`/`after`), making active prey-search phases the critical acoustic bottleneck for group foraging success [2]. | Daylight foraging peaks (early morning to mid-afternoon) and pre-molt / chick-rearing seasons when energetic demands and group-hunting reliance peak. | Cannot mitigate night-time commercial shipping if vessels reschedule transits without reducing total traffic; effectiveness still depends on regional pelagic fish availability (prey depletion cannot be solved by quietness alone). |
| **R4. Passive Acoustic Monitoring (PAM) & `tv`-Prioritized Conservation Protocol Design** | `tv` calls achieve a **166.4 m** reliable range ($2.7\times$ `flat` range; $7.2\times$ area), whereas high local penguin density (`Npenguins`) suppresses vocal responsiveness (information redundancy). | Non-invasive monitoring of foraging hotspots via moored buoys; emergency ecological attraction or oil-spill deterrence protocols where ethical guidelines permit playback. | Artificial call playback carries **habituation and energy-waste risks** if broadcasted without real prey patches ("ecological trap"); therefore, artificial playback must be restricted to validated research/rescue scenarios rather than routine habitat management. |

### Synthesis of Policy Priorities
Among these measures, **source-level acoustic quieting in core foraging habitats (R1 + R2)** delivers the highest conservation leverage. Because receiver behavioral willingness to respond during active foraging (`searching`) is already near ceiling (94.74%), penguin recruitment failure in noisy waters is driven primarily by **physical range compression** ($R_{\text{eff}}$ shrinkage). Preventing a 15%–20% correlation loss preserves nearly half of the two-dimensional recruitment area for `tv` calls and up to three-quarters for `flat` calls. However, acoustic management must be integrated with pelagic fishery no-take closures around breeding colonies [4], because preserving acoustic coordination only translates into survival gains when sufficient forage fish patches exist to be located and shared.

---

## 4. Verified References (Strict APMCM Format)

[1] Organizing Committee of the APMCM, 2026 APMCM Problem C: Acoustic Communication and Playback Responses of African Penguins at Sea, https://www.saikr.com/vse/apmcm26, 2026-11-26.
[2] A. Thiebault, C. Huetz, T. Aubin, L. Pichegru, T. Carpenter-Kling, A. McInnes, I. Charrier, Contact and recruit – the importance of acoustic communication in the foraging strategy of a flightless seabird[J], Open Research Europe, 2026, 6: 343.
[3] L. Favaro, L. Ozella, D. Pessani, The vocal repertoire of the African penguin (Spheniscus demersus): structure and function of calls[J], PLoS ONE, 2014, 9(7): e103460.
[4] L. Pichegru, L. Vibert, A. Thiebault, I. Charrier, N. Stander, K. Ludynia, M. Lewis, T. Carpenter-Kling, A. M. McInnes, Maritime traffic trends around the southern tip of Africa – Did marine noise pollution contribute to the local penguins' collapse?[J], Science of the Total Environment, 2022, 849: 157878.
[5] L. Pichegru, R. Nyengera, A. M. McInnes, P. A. Pistorius, Avoidance of seismic survey activities by penguins[J], Scientific Reports, 2017, 7: 16305.
