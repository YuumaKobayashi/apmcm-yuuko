"""Regenerate this question's descriptive tables and figures."""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def find_data_dir(start_dir: Path) -> Path:
    """Locate the 'date' directory containing Problem C CSV attachments."""
    candidates = [
        start_dir.parent.parent / "problemC" / "date",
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
    print(f"Data dir   : {data_dir}")
    print(f"Tables dir : {tables_dir}")
    print(f"Figures dir: {figures_dir}")


if __name__ == "__main__":
    main()
