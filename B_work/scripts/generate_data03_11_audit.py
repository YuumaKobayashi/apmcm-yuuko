"""
Reproducible audit table and exploratory visualization for Data03-Data11
(acoustic signal propagation degradation across 4 m to 256 m), 2026 APMCM Problem C.

Usage (from repository root):
    python B_work/scripts/generate_data03_11_audit.py
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


FILE_MAP = [
    ("flat", "Spectrogram", "Data03_correlation1m_flat_call_spectrogram.csv"),
    ("mod", "Spectrogram", "Data04_correlation1m_modulated_call_spectrogram.csv"),
    ("tv", "Spectrogram", "Data05_correlation1m_twovoice_call_spectrogram.csv"),
    ("flat", "Amplitude Spectrum", "Data06_correlation1m_flat_call_amplitude_spectrum.csv"),
    ("mod", "Amplitude Spectrum", "Data07_correlation1m_modulated_call_amplitude_spectrum.csv"),
    ("tv", "Amplitude Spectrum", "Data08_correlation1m_twovoice_call_amplitude_spectrum.csv"),
    ("flat", "Envelope", "Data09_correlation1m_flat_call_envelope.csv"),
    ("mod", "Envelope", "Data10_correlation1m_modulated_call_envelope.csv"),
    ("tv", "Envelope", "Data11_correlation1m_twovoice_call_envelope.csv"),
]

DIST_COLS = ["4m", "8m", "16m", "32m", "64m", "128m", "256m"]
DIST_VALS = [4, 8, 16, 32, 64, 128, 256]


def find_data_dir(start_dir: Path) -> Path:
    """Locate the 'date' directory containing Problem C CSV attachments."""
    candidates = [
        start_dir.parent.parent / "2026 APMCM Problem C" / "date",
        start_dir.parent.parent / "date",
        start_dir.parent / "date",
    ]
    for cand in candidates:
        if (cand / "Data03_correlation1m_flat_call_spectrogram.csv").exists():
            return cand
    raise FileNotFoundError(
        "Could not locate Problem C 'date' directory relative to script path."
    )


def configure_plot_style() -> None:
    """Configure English-only serif academic figure style."""
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["Times New Roman", "DejaVu Serif"],
            "axes.edgecolor": "#333333",
            "axes.linewidth": 0.9,
            "axes.titlesize": 10.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 9.5,
            "xtick.labelsize": 8.5,
            "ytick.labelsize": 8.5,
            "legend.fontsize": 8.5,
            "figure.dpi": 300,
            "savefig.dpi": 300,
            "savefig.bbox": "tight",
            "axes.grid": True,
            "grid.alpha": 0.25,
            "grid.linestyle": "--",
        }
    )


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    work_dir = script_dir.parent
    tables_dir = work_dir / "tables"
    figures_dir = work_dir / "figures"
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    data_dir = find_data_dir(script_dir)
    configure_plot_style()

    # Load all 9 matrices and verify exact row-wise NaN alignment per call type
    loaded = {}
    rows = []
    for ct, metric, fname in FILE_MAP:
        df = pd.read_csv(data_dir / fname)
        assert df.shape == (300, 7), f"Unexpected shape in {fname}: {df.shape}"
        assert list(df.columns) == DIST_COLS, f"Unexpected columns in {fname}"
        loaded[(ct, metric)] = df

        mean_4m = float(df["4m"].mean())
        for col, dist in zip(DIST_COLS, DIST_VALS):
            s = df[col]
            n_total = len(s)
            n_valid = int(s.notna().sum())
            n_miss = int(s.isna().sum())
            mn = float(s.mean())
            sd = float(s.std(ddof=1))
            med = float(s.median())
            q1 = float(s.quantile(0.25))
            q3 = float(s.quantile(0.75))
            rows.append(
                {
                    "CallType": ct,
                    "Metric": metric,
                    "File": fname,
                    "Distance_m": dist,
                    "N_Total": n_total,
                    "N_Valid": n_valid,
                    "N_Missing": n_miss,
                    "Missing_Pct": round(100.0 * n_miss / n_total, 2),
                    "Mean": round(mn, 4),
                    "SD": round(sd, 4),
                    "Median": round(med, 4),
                    "Q1": round(q1, 4),
                    "Q3": round(q3, 4),
                    "Min": round(float(s.min()), 4),
                    "Max": round(float(s.max()), 4),
                    "NormMean_4m": round(mn / mean_4m, 4),
                }
            )

    for ct in ["flat", "mod", "tv"]:
        m_spec = loaded[(ct, "Spectrogram")].isna()
        m_amp = loaded[(ct, "Amplitude Spectrum")].isna()
        m_env = loaded[(ct, "Envelope")].isna()
        assert m_spec.equals(m_amp) and m_spec.equals(m_env), (
            f"Missingness masks differ across metrics for call type {ct}"
        )

    out_df = pd.DataFrame(rows)
    out_df.to_csv(tables_dir / "data03_11_propagation_summary.csv", index=False)

    # Exploratory figure: Raw mean correlation (top) vs. 4 m-normalized fidelity (bottom)
    metrics = ["Spectrogram", "Amplitude Spectrum", "Envelope"]
    palette = {"flat": "#2B5C8F", "mod": "#D95F02", "tv": "#1B9E77"}
    markers = {"flat": "o", "mod": "s", "tv": "^"}
    pretty = {"flat": "Flat", "mod": "Modulated", "tv": "Two-voice"}

    fig, axes = plt.subplots(2, 3, figsize=(12.2, 6.8), sharex=True)

    for col_idx, metric in enumerate(metrics):
        ax_raw = axes[0, col_idx]
        ax_norm = axes[1, col_idx]

        for ct in ["flat", "mod", "tv"]:
            sub = out_df[(out_df["Metric"] == metric) & (out_df["CallType"] == ct)]
            d = sub["Distance_m"].values
            y_raw = sub["Mean"].values
            sd_raw = sub["SD"].values
            y_norm = sub["NormMean_4m"].values

            ax_raw.errorbar(
                d,
                y_raw,
                yerr=sd_raw,
                fmt=f"-{markers[ct]}",
                color=palette[ct],
                linewidth=1.6,
                markersize=5.5,
                capsize=2.5,
                elinewidth=0.9,
                alpha=0.9,
                label=pretty[ct],
            )
            ax_norm.plot(
                d,
                y_norm,
                f"-{markers[ct]}",
                color=palette[ct],
                linewidth=1.8,
                markersize=5.5,
                alpha=0.95,
                label=pretty[ct],
            )

        for ax in (ax_raw, ax_norm):
            ax.set_xscale("log", base=2)
            ax.set_xticks(DIST_VALS)
            ax.set_xticklabels([str(x) for x in DIST_VALS])
            ax.axhline(0.7, color="#B2182B", linestyle=":", linewidth=1.1, label="Threshold 0.7" if col_idx == 0 else None)
            ax.axhline(0.5, color="#636363", linestyle="--", linewidth=1.0, label="Threshold 0.5" if col_idx == 0 else None)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)

        ax_raw.set_title(f"({chr(97 + col_idx)}) Raw {metric}")
        ax_norm.set_title(f"({chr(100 + col_idx)}) 4 m-Normalized {metric}")
        ax_raw.set_ylim(0.0, 1.12)
        ax_norm.set_ylim(0.0, 1.22)
        ax_norm.set_xlabel("Propagation Distance (m, log2 scale)")

        if col_idx == 0:
            ax_raw.set_ylabel("Raw Correlation with 1 m Ref.")
            ax_norm.set_ylabel("Relative Fidelity, F(d) = r(d) / r(4 m)")

    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.96),
        ncol=5,
        frameon=True,
        facecolor="white",
        framealpha=0.95,
    )
    fig.suptitle(
        "Empirical Signal Propagation Degradation Across Metrics and Call Types (Data03-Data11, N = 190-300/dist)",
        fontsize=12,
        fontweight="bold",
        y=1.01,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.91])
    fig.savefig(figures_dir / "fig_B4_data03_11_raw_vs_normalized_degradation.png")
    plt.close(fig)

    print("SUCCESS: Generated Data03-11 audit CSV and exploratory degradation figure.")


if __name__ == "__main__":
    main()
