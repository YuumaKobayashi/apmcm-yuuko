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


    run_batch2_data01(data_dir, tables_dir, figures_dir)
    print(f"Data dir   : {data_dir}")
    print(f"Tables dir : {tables_dir}")
    print(f"Figures dir: {figures_dir}")


if __name__ == "__main__":
    main()
