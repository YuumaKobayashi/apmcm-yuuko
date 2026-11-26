"""
Reproducible data verification, summary tables, and publication-grade figures
for 2026 APMCM Problem C (Batch 1: Data02 playback audit; Batch 2: Data01 acoustics).

Usage (from repository root or scripts folder):
    python generate_batch1_batch2.py
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def find_data_dir(start_dir: Path) -> Path:
    """Locate the 'date' directory containing Problem C CSV attachments."""
    candidates = [
        start_dir.parent.parent / "2026 APMCM Problem C" / "date",
        start_dir.parent.parent / "date",
        start_dir.parent / "date",
    ]
    for cand in candidates:
        if (cand / "Data01_AfricanPenguins_seasurface_calls_acoustics.csv").exists():
            return cand
    raise FileNotFoundError(
        "Could not locate Problem C 'date' directory relative to script path."
    )


def configure_plot_style() -> None:
    """Configure clean academic matplotlib typography (English-only serif style)."""
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["Times New Roman", "DejaVu Serif"],
            "axes.edgecolor": "#333333",
            "axes.linewidth": 0.9,
            "axes.titlesize": 11,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "legend.fontsize": 9,
            "figure.dpi": 300,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "axes.grid": True,
            "grid.alpha": 0.25,
            "grid.linestyle": "--",
        }
    )


def run_batch1_data02(data_dir: Path, tables_dir: Path, figures_dir: Path) -> None:
    """Audit Data02 playback records, export summary tables, anomalies, and figure."""
    csv_path = data_dir / "Data02_AfricanPenguins_playbacks_data.csv"
    df = pd.read_csv(csv_path)
    df["csv_row"] = df.index + 2  # 1-based line number in raw CSV (line 1 is header)

    assert len(df) == 278, f"Expected 278 rows in Data02, got {len(df)}"
    assert df["expID"].nunique() == 139, "Expected 139 unique paired experiments"

    # 1. Overall response rate summary by Type (call vs control) and CallType
    summary_rows = []
    for group_col, groups in [
        ("Type", ["call", "control"]),
        ("CallType", ["flat", "mod", "tv", "control"]),
    ]:
        for grp in groups:
            sub = df[df[group_col] == grp]
            n_total = len(sub)
            n_resp = int(sub["ResponseYesNo"].sum())
            n_h = int(sub["HeadsUpYesNo"].sum())
            n_v = int(sub["VocalYesNo"].sum())
            n_a = int(sub["ApproachYesNo"].sum())
            summary_rows.append(
                {
                    "GroupBy": group_col,
                    "Group": grp,
                    "N_Playbacks": n_total,
                    "N_AnyResponse": n_resp,
                    "AnyResponseRate_Pct": round(100.0 * n_resp / n_total, 2),
                    "N_HeadsUp": n_h,
                    "HeadsUpRate_Pct": round(100.0 * n_h / n_total, 2),
                    "N_Vocal": n_v,
                    "VocalRate_Pct": round(100.0 * n_v / n_total, 2),
                    "N_Approach": n_a,
                    "ApproachRate_Pct": round(100.0 * n_a / n_total, 2),
                }
            )
    overall_df = pd.DataFrame(summary_rows)
    overall_df.to_csv(tables_dir / "data02_overall_response_summary.csv", index=False)

    # 2. Eight-way behavior combination table (H, V, A)
    def encode_combo(row: pd.Series) -> str:
        code = ""
        if row["HeadsUpYesNo"] == 1:
            code += "H"
        if row["VocalYesNo"] == 1:
            code += "V"
        if row["ApproachYesNo"] == 1:
            code += "A"
        return code if code else "none"

    df["Combo"] = df.apply(encode_combo, axis=1)
    combo_order = ["none", "H", "V", "A", "HV", "HA", "VA", "HVA"]
    combo_labels = {
        "none": "None (0,0,0)",
        "H": "Heads-up only (1,0,0)",
        "V": "Vocal only (0,1,0)",
        "A": "Approach only (0,0,1)",
        "HV": "Heads-up + Vocal (1,1,0)",
        "HA": "Heads-up + Approach (1,0,1)",
        "VA": "Vocal + Approach (0,1,1)",
        "HVA": "All three (1,1,1)",
    }

    ct_type = pd.crosstab(df["Combo"], df["Type"]).reindex(combo_order, fill_value=0)
    ct_call = pd.crosstab(df["Combo"], df["CallType"]).reindex(combo_order, fill_value=0)

    assert int(ct_type["call"].sum()) == 139, "Call 8-way combo sum must equal 139"
    assert int(ct_type["control"].sum()) == 139, "Control 8-way combo sum must equal 139"
    assert int(ct_call[["flat", "mod", "tv", "control"]].values.sum()) == 278

    combo_table = pd.DataFrame(
        {
            "Combination": combo_order,
            "Description": [combo_labels[c] for c in combo_order],
            "Call_Count": ct_type["call"].values,
            "Call_Pct": np.round(100.0 * ct_type["call"].values / 139.0, 2),
            "Control_Count": ct_type["control"].values,
            "Control_Pct": np.round(100.0 * ct_type["control"].values / 139.0, 2),
            "Flat_Count": ct_call["flat"].values,
            "Mod_Count": ct_call["mod"].values,
            "TV_Count": ct_call["tv"].values,
            "Total_Count": (ct_type["call"] + ct_type["control"]).values,
            "Total_Pct": np.round(
                100.0 * (ct_type["call"] + ct_type["control"]).values / 278.0, 2
            ),
        }
    )
    combo_table.to_csv(tables_dir / "data02_behavior_combinations_8way.csv", index=False)

    # 3. Anomaly audit: flag==0 with non-null latency / positive counts / VR entries
    vr_cols = [f"VR{i}" for i in range(1, 20)]
    df["VR_NonNullCount"] = df[vr_cols].notna().sum(axis=1)

    anomaly_records = []

    # 3a. ApproachYesNo == 0 but ApproachLatency not null
    mask_a = (df["ApproachYesNo"] == 0) & (
        df["ApproachLatency"].notna()
        | (df["ApproachDuration"] > 0)
        | (df["ApproachRelDist"] > 0)
    )
    for _, r in df[mask_a].iterrows():
        anomaly_records.append(
            {
                "AnomalyCategory": "Approach_Flag0_LatencyPresent",
                "CSV_Row": int(r["csv_row"]),
                "expID": int(r["expID"]),
                "Date": r["Date"],
                "Context": r["Context"],
                "Type": r["Type"],
                "CallType": r["CallType"],
                "PlaybackTrack": r["PlaybackTrack"],
                "Distance_m": int(r["Distance"]),
                "Npenguins": int(r["Npenguins"]),
                "ResponseYesNo": int(r["ResponseYesNo"]),
                "TargetFlagName": "ApproachYesNo",
                "TargetFlagValue": int(r["ApproachYesNo"]),
                "LatencyField": "ApproachLatency",
                "LatencyRawValue": r["ApproachLatency"],
                "RelatedRawFields": (
                    f"ApproachDuration={int(r['ApproachDuration'])}; "
                    f"ApproachRelDist={r['ApproachRelDist']}"
                ),
            }
        )

    # 3b. VocalYesNo == 0 but VocalLatency not null / VocalNcalls > 0 / VR1 not null
    mask_v = (df["VocalYesNo"] == 0) & (
        df["VocalLatency"].notna()
        | (df["VocalNcalls"] > 0)
        | (df["VocalRelNCalls"] > 0)
        | df["VR1"].notna()
    )
    for _, r in df[mask_v].iterrows():
        vrs = [str(r[c]) for c in vr_cols if pd.notna(r[c])]
        anomaly_records.append(
            {
                "AnomalyCategory": "Vocal_Flag0_LatencyAndCallsPresent",
                "CSV_Row": int(r["csv_row"]),
                "expID": int(r["expID"]),
                "Date": r["Date"],
                "Context": r["Context"],
                "Type": r["Type"],
                "CallType": r["CallType"],
                "PlaybackTrack": r["PlaybackTrack"],
                "Distance_m": int(r["Distance"]),
                "Npenguins": int(r["Npenguins"]),
                "ResponseYesNo": int(r["ResponseYesNo"]),
                "TargetFlagName": "VocalYesNo",
                "TargetFlagValue": int(r["VocalYesNo"]),
                "LatencyField": "VocalLatency",
                "LatencyRawValue": r["VocalLatency"],
                "RelatedRawFields": (
                    f"VocalNcallsBefore={int(r['VocalNcallsBefore'])}; "
                    f"VocalNcalls={int(r['VocalNcalls'])}; "
                    f"VocalRelNCalls={int(r['VocalRelNCalls'])}; "
                    f"VR=[{','.join(vrs)}]"
                ),
            }
        )

    # 3c. Secondary audit: VR non-null count != VocalNcalls
    mask_vr = df["VR_NonNullCount"] != df["VocalNcalls"]
    for _, r in df[mask_vr].iterrows():
        vrs = [str(r[c]) for c in vr_cols if pd.notna(r[c])]
        anomaly_records.append(
            {
                "AnomalyCategory": "Vocal_VRCountMismatch",
                "CSV_Row": int(r["csv_row"]),
                "expID": int(r["expID"]),
                "Date": r["Date"],
                "Context": r["Context"],
                "Type": r["Type"],
                "CallType": r["CallType"],
                "PlaybackTrack": r["PlaybackTrack"],
                "Distance_m": int(r["Distance"]),
                "Npenguins": int(r["Npenguins"]),
                "ResponseYesNo": int(r["ResponseYesNo"]),
                "TargetFlagName": "VocalYesNo",
                "TargetFlagValue": int(r["VocalYesNo"]),
                "LatencyField": "VocalLatency",
                "LatencyRawValue": r["VocalLatency"],
                "RelatedRawFields": (
                    f"VocalNcalls={int(r['VocalNcalls'])}; "
                    f"VR_NonNullCount={int(r['VR_NonNullCount'])}; "
                    f"VR=[{','.join(vrs)}]"
                ),
            }
        )

    # 3d. Secondary audit: HeadsUpLatency == 0
    mask_h0 = df["HeadsUpLatency"] == 0
    for _, r in df[mask_h0].iterrows():
        anomaly_records.append(
            {
                "AnomalyCategory": "HeadsUp_ZeroLatency",
                "CSV_Row": int(r["csv_row"]),
                "expID": int(r["expID"]),
                "Date": r["Date"],
                "Context": r["Context"],
                "Type": r["Type"],
                "CallType": r["CallType"],
                "PlaybackTrack": r["PlaybackTrack"],
                "Distance_m": int(r["Distance"]),
                "Npenguins": int(r["Npenguins"]),
                "ResponseYesNo": int(r["ResponseYesNo"]),
                "TargetFlagName": "HeadsUpYesNo",
                "TargetFlagValue": int(r["HeadsUpYesNo"]),
                "LatencyField": "HeadsUpLatency",
                "LatencyRawValue": r["HeadsUpLatency"],
                "RelatedRawFields": f"HeadsUpDuration={int(r['HeadsUpDuration'])}",
            }
        )

    anom_df = pd.DataFrame(anomaly_records)
    anom_df.to_csv(tables_dir / "data02_anomalies_raw.csv", index=False)

    # 4. Figure B3: Data02 8-way behavior combination distribution (English-only)
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw={"width_ratios": [1.35, 1.0]})

    # Left panel: Call vs Control percentage across all 8 combinations
    x = np.arange(len(combo_order))
    width = 0.38
    ax = axes[0]
    bars_call = ax.bar(
        x - width / 2,
        combo_table["Call_Pct"],
        width=width,
        color="#2B5C8F",
        edgecolor="#1A1A1A",
        linewidth=0.6,
        label="Natural Call (n = 139)",
    )
    bars_ctrl = ax.bar(
        x + width / 2,
        combo_table["Control_Pct"],
        width=width,
        color="#A6A6A6",
        edgecolor="#1A1A1A",
        linewidth=0.6,
        label="Control Sound (n = 139)",
    )
    for bar, cnt in zip(bars_call, combo_table["Call_Count"]):
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h + 1.2,
            f"{cnt}",
            ha="center",
            va="bottom",
            fontsize=8,
            color="#1B3A5C",
            fontweight="bold",
        )
    for bar, cnt in zip(bars_ctrl, combo_table["Control_Count"]):
        h = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            h + 1.2,
            f"{cnt}",
            ha="center",
            va="bottom",
            fontsize=8,
            color="#4D4D4D",
        )
    ax.set_xticks(x)
    ax.set_xticklabels(combo_order)
    ax.set_ylabel("Percentage of Playbacks (%)")
    ax.set_xlabel("Behavior Combination (H: Heads-up, V: Vocal, A: Approach)")
    ax.set_title("(a) Eight-Way Response Combination: Call vs. Control")
    ax.set_ylim(0, 100)
    ax.legend(frameon=True, facecolor="white", framealpha=0.9, loc="upper right")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Right panel: Stacked positive-response profile by CallType
    ax2 = axes[1]
    groups_ct = ["control", "flat", "mod", "tv"]
    group_labels = [
        "Control\n(n=139)",
        "Flat\n(n=48)",
        "Modulated\n(n=33)",
        "Two-voice\n(n=58)",
    ]
    pos_combos = ["H", "V", "HV", "HVA", "VA", "HA", "A"]
    combo_colors = {
        "H": "#636363",
        "V": "#3182BD",
        "HV": "#31A354",
        "HVA": "#E6550D",
        "VA": "#756BB1",
        "HA": "#E6AB02",
        "A": "#C51B7D",
    }
    totals = np.array([139, 48, 33, 58], dtype=float)
    bottom = np.zeros(len(groups_ct))
    for c in pos_combos:
        vals = np.array([ct_call.loc[c, g] for g in groups_ct], dtype=float)
        pcts = 100.0 * vals / totals
        ax2.bar(
            np.arange(len(groups_ct)),
            pcts,
            bottom=bottom,
            width=0.58,
            color=combo_colors[c],
            edgecolor="white",
            linewidth=0.5,
            label=c,
        )
        bottom += pcts
    for idx_g, tot_pct in enumerate(bottom):
        ax2.text(
            idx_g,
            tot_pct + 1.5,
            f"{tot_pct:.1f}%",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
        )
    ax2.set_xticks(np.arange(len(groups_ct)))
    ax2.set_xticklabels(group_labels)
    ax2.set_ylabel("Positive Response Rate (%)")
    ax2.set_xlabel("Playback Stimulus Type")
    ax2.set_title("(b) Response Composition by Call Type")
    ax2.set_ylim(0, 88)
    ax2.legend(
        title="Combination",
        ncol=2,
        frameon=True,
        facecolor="white",
        framealpha=0.9,
        loc="upper left",
        fontsize=8,
        title_fontsize=8.5,
    )
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle(
        "African Penguin Sea-Surface Playback Behavioral Responses (Data02, N = 278)",
        fontsize=12,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    fig.savefig(figures_dir / "fig_B3_data02_behavior_combinations.png")
    plt.close(fig)


def run_batch2_data01(data_dir: Path, tables_dir: Path, figures_dir: Path) -> None:
    """Compute Data01 descriptive statistics, export CSVs, and generate English figures."""
    csv_path = data_dir / "Data01_AfricanPenguins_seasurface_calls_acoustics.csv"
    df = pd.read_csv(csv_path)
    df["csv_row"] = df.index + 2

    counts = df["CallType"].value_counts().to_dict()
    assert counts == {"flat": 44, "mod": 40, "tv": 24}, f"Unexpected counts: {counts}"
    assert sum(counts.values()) == 108, "Total Data01 sample size must equal 108"

    units = {
        "Duration": "s",
        "F01": "Hz",
        "F02": "Hz",
        "Fpeak": "Hz",
        "Q25": "Hz",
        "Q50": "Hz",
        "Q75": "Hz",
        "PulseRate": "pulses/s",
    }
    num_cols = list(units.keys())

    summary_rows = []
    for ct in ["flat", "mod", "tv", "ALL"]:
        sub = df if ct == "ALL" else df[df["CallType"] == ct]
        for col in num_cols:
            s = sub[col]
            n_total = len(s)
            n_valid = int(s.notna().sum())
            n_miss = int(s.isna().sum())
            if n_valid > 0:
                q1 = float(s.quantile(0.25))
                med = float(s.median())
                q3 = float(s.quantile(0.75))
                iqr = q3 - q1
                mean = float(s.mean())
                sd = float(s.std(ddof=1)) if n_valid > 1 else np.nan
                mn = float(s.min())
                mx = float(s.max())
            else:
                q1 = med = q3 = iqr = mean = sd = mn = mx = np.nan
            summary_rows.append(
                {
                    "CallType": ct,
                    "Variable": col,
                    "Unit": units[col],
                    "N_Total": n_total,
                    "N_Valid": n_valid,
                    "N_Missing": n_miss,
                    "Missing_Pct": round(100.0 * n_miss / n_total, 2),
                    "Median": round(med, 4) if pd.notna(med) else np.nan,
                    "Q1": round(q1, 4) if pd.notna(q1) else np.nan,
                    "Q3": round(q3, 4) if pd.notna(q3) else np.nan,
                    "IQR": round(iqr, 4) if pd.notna(iqr) else np.nan,
                    "Mean": round(mean, 4) if pd.notna(mean) else np.nan,
                    "SD": round(sd, 4) if pd.notna(sd) else np.nan,
                    "Min": round(mn, 4) if pd.notna(mn) else np.nan,
                    "Max": round(mx, 4) if pd.notna(mx) else np.nan,
                }
            )
    stat_df = pd.DataFrame(summary_rows)
    stat_df.to_csv(tables_dir / "data01_acoustic_summary_by_type.csv", index=False)

    # Export spot-check raw table for tv group (n = 24)
    tv_raw = df[df["CallType"] == "tv"][
        [
            "csv_row",
            "Date",
            "Location",
            "CallType",
            "Duration",
            "F01",
            "F02",
            "Fpeak",
            "Q25",
            "Q50",
            "Q75",
            "PulseRate",
        ]
    ]
    tv_raw.to_csv(tables_dir / "data01_tv_spotcheck_raw.csv", index=False)

    # Colorblind-safe palette
    order = ["flat", "mod", "tv"]
    labels = ["Flat\n(n=44)", "Modulated\n(n=40)", "Two-voice\n(n=24)"]
    palette = {"flat": "#2B5C8F", "mod": "#D95F02", "tv": "#1B9E77"}
    rng = np.random.default_rng(2026)

    # Figure B1: 6-panel acoustic feature comparison (boxplot + jittered observations + medians)
    panels = [
        ("Duration", "Call Duration (s)", "(a) Call Duration"),
        ("F01", "First Fundamental Frequency, F01 (Hz)", "(b) First Fundamental Freq. (F01)"),
        ("Fpeak", "Peak Frequency, Fpeak (Hz)", "(c) Peak Frequency (Fpeak)"),
        ("Q25", "25th-Percentile Frequency, Q25 (Hz)", "(d) Spectral Quartile Q25"),
        ("Q50", "Median Frequency, Q50 (Hz)", "(e) Spectral Median (Q50)"),
        ("PulseRate", "Pulse Rate (pulses/s)", "(f) Pulse Rate (NA for Flat)"),
    ]

    fig, axes = plt.subplots(2, 3, figsize=(12.2, 7.2))
    axes_flat = axes.ravel()

    for ax, (col, ylabel, title) in zip(axes_flat, panels):
        data_groups = [df.loc[df["CallType"] == c, col].dropna().values for c in order]
        positions = np.arange(1, 4)

        for idx_c, (c, vals) in enumerate(zip(order, data_groups), start=1):
            if len(vals) == 0:
                ax.text(
                    idx_c,
                    0.5,
                    "No valid\nobservations\n(n = 0/44)",
                    ha="center",
                    va="center",
                    fontsize=8.5,
                    color="#666666",
                    transform=ax.get_xaxis_transform(),
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="#F4F4F4", edgecolor="#CCCCCC"),
                )
                continue

            bp = ax.boxplot(
                [vals],
                positions=[idx_c],
                widths=0.45,
                patch_artist=True,
                showfliers=False,
                medianprops=dict(color="#111111", linewidth=1.8),
                whiskerprops=dict(color="#333333", linewidth=1.0),
                capprops=dict(color="#333333", linewidth=1.0),
                boxprops=dict(edgecolor="#222222", linewidth=1.0),
            )
            bp["boxes"][0].set_facecolor(palette[c])
            bp["boxes"][0].set_alpha(0.35)

            jitter = rng.uniform(-0.14, 0.14, size=len(vals))
            ax.scatter(
                np.full(len(vals), idx_c) + jitter,
                vals,
                s=18,
                color=palette[c],
                alpha=0.75,
                edgecolors="white",
                linewidths=0.3,
                zorder=3,
            )

            med_val = np.median(vals)
            fmt = f"{med_val:.3f}" if col == "Duration" else f"{med_val:.1f}"
            ax.annotate(
                f"Med={fmt}\n(n={len(vals)})",
                xy=(idx_c, np.max(vals)),
                xytext=(0, 5),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=7.8,
                color="#222222",
            )

        ax.set_xlim(0.45, 3.55)
        ax.set_xticks(positions)
        ax.set_xticklabels(labels)
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ymin, ymax = ax.get_ylim()
        ax.set_ylim(ymin, ymax + 0.18 * (ymax - ymin))

    fig.suptitle(
        "Comparison of Acoustic Characteristics Across African Penguin Sea-Surface Call Types (Data01, N = 108)",
        fontsize=12.5,
        fontweight="bold",
        y=0.99,
    )
    fig.text(
        0.5,
        0.005,
        "Note: F02 is uniquely present in Two-voice calls (n = 24/24, median = 303.5 Hz, IQR = 299.8-315.8 Hz) and absent in Flat/Modulated calls.",
        ha="center",
        fontsize=9,
        style="italic",
        color="#333333",
    )
    plt.tight_layout(rect=[0, 0.03, 1, 0.96])
    fig.savefig(figures_dir / "fig_B1_data01_acoustic_features_comparison.png")
    plt.close(fig)

    # Figure B2: Spectral profile summary (F01, F02, Q25, Fpeak, Q50, Q75 median & IQR)
    freq_cols = ["F01", "F02", "Q25", "Fpeak", "Q50", "Q75"]
    fig2, ax = plt.subplots(figsize=(8.8, 4.8))
    x_pos = np.arange(len(freq_cols))
    offsets = {"flat": -0.22, "mod": 0.0, "tv": 0.22}
    pretty_name = {
        "flat": "Flat (n = 44)",
        "mod": "Modulated (n = 40)",
        "tv": "Two-voice (n = 24)",
    }

    for c in order:
        xs, meds, err_lo, err_hi = [], [], [], []
        for idx_f, fcol in enumerate(freq_cols):
            s = df.loc[df["CallType"] == c, fcol].dropna()
            if len(s) == 0:
                continue
            med = s.median()
            q1 = s.quantile(0.25)
            q3 = s.quantile(0.75)
            xs.append(idx_f + offsets[c])
            meds.append(med)
            err_lo.append(med - q1)
            err_hi.append(q3 - med)
        ax.errorbar(
            xs,
            meds,
            yerr=[err_lo, err_hi],
            fmt="o",
            markersize=7,
            capsize=4,
            linewidth=1.6,
            color=palette[c],
            label=pretty_name[c],
        )

    ax.set_xticks(x_pos)
    ax.set_xticklabels(
        [
            "F01\n(1st Fund.)",
            "F02\n(2nd Fund.,\nTV only)",
            "Q25\n(25th Pct.)",
            "Fpeak\n(Peak Freq.)",
            "Q50\n(Median Freq.)",
            "Q75\n(75th Pct.)",
        ]
    )
    ax.set_ylabel("Frequency (Hz)")
    ax.set_xlabel("Spectral Feature")
    ax.set_title("Spectral Frequency Profile by Call Type: Median and Interquartile Range (Data01, N = 108)")
    ax.set_ylim(150, 1320)
    ax.legend(frameon=True, facecolor="white", framealpha=0.95, loc="upper left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    fig2.savefig(figures_dir / "fig_B2_data01_spectral_profile_by_calltype.png")
    plt.close(fig2)


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    work_dir = script_dir.parent
    tables_dir = work_dir / "tables"
    figures_dir = work_dir / "figures"
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    data_dir = find_data_dir(script_dir)
    configure_plot_style()

    run_batch1_data02(data_dir, tables_dir, figures_dir)
    run_batch2_data01(data_dir, tables_dir, figures_dir)

    print("SUCCESS: Generated Batch 1 (Data02) and Batch 2 (Data01) tables and figures.")
    print(f"Data dir   : {data_dir}")
    print(f"Tables dir : {tables_dir}")
    print(f"Figures dir: {figures_dir}")


if __name__ == "__main__":
    main()
