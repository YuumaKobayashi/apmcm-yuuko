"""
Reference sensitivity table and figure for Problem 4 ambient-noise scenarios:
(1) Raising recognition threshold T from 0.50 to 0.60 and 0.70;
(2) Global correlation reduction delta in {0%, 5%, 10%, 15%, 20%} across all distances.

Alternative acoustic-only sensitivity model.
Computed from Data03-Data11 using 4 m-normalized equal-weight geometric-mean fidelity
fitted with the monotonic 3-parameter logistic curve F(d) = a / (1 + (d / d50)^p).

Usage (from repository root):
    python Q4/scripts/generate_q4_noise_reference.py
"""

from pathlib import Path
import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


DIST_COLS = ["4m", "8m", "16m", "32m", "64m", "128m", "256m"]
DIST_VALS = np.array([4.0, 8.0, 16.0, 32.0, 64.0, 128.0, 256.0])

CALL_FILES = {
    "flat": (
        "Data03_correlation1m_flat_call_spectrogram.csv",
        "Data06_correlation1m_flat_call_amplitude_spectrum.csv",
        "Data09_correlation1m_flat_call_envelope.csv",
    ),
    "mod": (
        "Data04_correlation1m_modulated_call_spectrogram.csv",
        "Data07_correlation1m_modulated_call_amplitude_spectrum.csv",
        "Data10_correlation1m_modulated_call_envelope.csv",
    ),
    "tv": (
        "Data05_correlation1m_twovoice_call_spectrogram.csv",
        "Data08_correlation1m_twovoice_call_amplitude_spectrum.csv",
        "Data11_correlation1m_twovoice_call_envelope.csv",
    ),
}


def find_data_dir(start_dir: Path) -> Path:
    candidates = [
        start_dir.parent.parent / "problemC" / "date",
        start_dir.parent.parent / "date",
        start_dir.parent / "date",
    ]
    for cand in candidates:
        if (cand / "Data03_correlation1m_flat_call_spectrogram.csv").exists():
            return cand
    raise FileNotFoundError("Could not locate Problem C 'date' directory.")


def logistic_decay(d: np.ndarray, a: float, d50: float, p: float) -> np.ndarray:
    return a / (1.0 + np.power(d / d50, p))


def fit_reference(values):
    """Profile the amplitude analytically and refine the two bounded shape parameters."""
    lower = np.array([10., 0.5])
    upper = np.array([500., 10.])
    lo, hi = lower.copy(), upper.copy()
    for _ in range(7):
        distances = np.linspace(lo[0], hi[0], 65)
        exponents = np.linspace(lo[1], hi[1], 65)
        shape = 1 / (1 + (DIST_VALS / distances[:, None, None]) ** exponents[None, :, None])
        amp = np.clip((shape * values).sum(axis=2) / (shape**2).sum(axis=2), 0.8, 1.2)
        loss = ((shape * amp[:, :, None] - values)**2).sum(axis=2)
        i, j = np.unravel_index(loss.argmin(), loss.shape)
        center = np.array([distances[i], exponents[j]])
        step = (hi - lo) / 64
        lo, hi = np.maximum(lower, center - 2*step), np.minimum(upper, center + 2*step)
    return amp[i,j], distances[i], exponents[j]


def invert_logistic(a: float, d50: float, p: float, target: float) -> float:
    if target <= 0.0:
        return np.inf
    if target >= a:
        return 0.0
    return float(d50 * np.power(a / target - 1.0, 1.0 / p))


def configure_plot_style() -> None:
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


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    work_dir = script_dir.parent
    tables_dir = work_dir / "tables"
    figures_dir = work_dir / "figures"
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    data_dir = find_data_dir(script_dir)
    configure_plot_style()

    params_by_call = {}
    for ct, fnames in CALL_FILES.items():
        norm_means = []
        for fn in fnames:
            df = pd.read_csv(data_dir / fn)
            means = df[DIST_COLS].mean(axis=0).values
            norm_means.append(means / means[0])
        geom_fid = np.cbrt(norm_means[0] * norm_means[1] * norm_means[2])
        params_by_call[ct] = fit_reference(geom_fid)

    rows = []
    # Scenario Group A: Raising recognition threshold T in {0.5, 0.6, 0.7} at 0% attenuation
    for ct in ["flat", "mod", "tv"]:
        a, d50, p = params_by_call[ct]
        r_base = invert_logistic(a, d50, p, 0.50)
        area_base = np.pi * (r_base ** 2) / 1e4  # hectares (1 ha = 10,000 m^2)
        for thresh in [0.50, 0.60, 0.70]:
            r_eff = invert_logistic(a, d50, p, thresh)
            area_ha = np.pi * (r_eff ** 2) / 1e4
            rows.append(
                {
                    "ScenarioGroup": "Threshold_Elevation",
                    "CallType": ct,
                    "Threshold_T": thresh,
                    "Attenuation_Pct": 0,
                    "EffectiveRadius_m": round(r_eff, 1),
                    "CoverageArea_ha": round(area_ha, 2),
                    "RadiusChange_vs_Baseline_Pct": round(100.0 * (r_eff - r_base) / r_base, 1),
                    "AreaChange_vs_Baseline_Pct": round(100.0 * (area_ha - area_base) / area_base, 1),
                }
            )

    # Scenario Group B: Global correlation reduction 0%-20% under T = 0.50 and T = 0.70
    for thresh in [0.50, 0.70]:
        for ct in ["flat", "mod", "tv"]:
            a, d50, p = params_by_call[ct]
            r_base = invert_logistic(a, d50, p, thresh)
            area_base = np.pi * (r_base ** 2) / 1e4
            for att_pct in [0, 5, 10, 15, 20]:
                factor = 1.0 - att_pct / 100.0
                # (1 - delta) * F(d) >= T  <=>  F(d) >= T / (1 - delta)
                eff_target = thresh / factor
                r_eff = invert_logistic(a, d50, p, eff_target)
                area_ha = np.pi * (r_eff ** 2) / 1e4
                rows.append(
                    {
                        "ScenarioGroup": f"Global_Attenuation_T{thresh:.2f}",
                        "CallType": ct,
                        "Threshold_T": thresh,
                        "Attenuation_Pct": att_pct,
                        "EffectiveRadius_m": round(r_eff, 1),
                        "CoverageArea_ha": round(area_ha, 2),
                        "RadiusChange_vs_Baseline_Pct": round(100.0 * (r_eff - r_base) / r_base, 1),
                        "AreaChange_vs_Baseline_Pct": round(100.0 * (area_ha - area_base) / area_base, 1),
                    }
                )

    scen_df = pd.DataFrame(rows)
    scen_df.to_csv(tables_dir / "q4_noise_scenario_reference.csv", index=False)

    # Generate Figure B5: 2-panel range & area compression under ambient noise scenarios
    palette = {"flat": "#2B5C8F", "mod": "#D95F02", "tv": "#1B9E77"}
    markers = {"flat": "o", "mod": "s", "tv": "^"}
    pretty = {"flat": "Flat", "mod": "Modulated", "tv": "Two-voice"}

    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.5))

    # Panel (a): Threshold elevation T = 0.50, 0.60, 0.70
    ax1 = axes[0]
    thresh_vals = [0.50, 0.60, 0.70]
    x = np.arange(len(thresh_vals))
    w = 0.25
    offsets = {"flat": -w, "mod": 0.0, "tv": w}
    for ct in ["flat", "mod", "tv"]:
        sub = scen_df[
            (scen_df["ScenarioGroup"] == "Threshold_Elevation")
            & (scen_df["CallType"] == ct)
        ]
        bars = ax1.bar(
            x + offsets[ct],
            sub["EffectiveRadius_m"],
            width=w,
            color=palette[ct],
            edgecolor="#1A1A1A",
            linewidth=0.6,
            label=pretty[ct],
        )
        for b in bars:
            h = b.get_height()
            ax1.text(
                b.get_x() + b.get_width() / 2,
                h + 3.0,
                f"{h:.0f} m",
                ha="center",
                va="bottom",
                fontsize=8,
                fontweight="bold",
                color=palette[ct],
            )
    ax1.set_xticks(x)
    ax1.set_xticklabels(["T = 0.50\n(Potential)", "T = 0.60\n(Moderate)", "T = 0.70\n(Reliable)"])
    ax1.set_ylabel("Acoustic threshold radius (m)")
    ax1.set_xlabel("Recognition Fidelity Threshold")
    ax1.set_title("(a) Range Compression Under Stricter Thresholds")
    ax1.set_ylim(0, 245)
    ax1.legend(frameon=True, facecolor="white", framealpha=0.95, loc="upper right")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel (b): Global correlation attenuation 0%-20% (solid: T=0.50, dashed: T=0.70)
    ax2 = axes[1]
    att_grid = np.array([0, 5, 10, 15, 20])
    for ct in ["flat", "mod", "tv"]:
        sub50 = scen_df[
            (scen_df["ScenarioGroup"] == "Global_Attenuation_T0.50")
            & (scen_df["CallType"] == ct)
        ]
        sub70 = scen_df[
            (scen_df["ScenarioGroup"] == "Global_Attenuation_T0.70")
            & (scen_df["CallType"] == ct)
        ]
        ax2.plot(
            att_grid,
            sub50["EffectiveRadius_m"],
            f"-{markers[ct]}",
            color=palette[ct],
            linewidth=1.8,
            markersize=6,
            label=f"{pretty[ct]} (T=0.50)",
        )
        ax2.plot(
            att_grid,
            sub70["EffectiveRadius_m"],
            f"--{markers[ct]}",
            color=palette[ct],
            linewidth=1.4,
            markersize=5,
            alpha=0.85,
            label=f"{pretty[ct]} (T=0.70)",
        )
    ax2.set_xticks(att_grid)
    ax2.set_xticklabels([f"{v}%" for v in att_grid])
    ax2.set_ylabel("Acoustic threshold radius (m)")
    ax2.set_xlabel("Global Signal Correlation Reduction Across All Distances (%)")
    ax2.set_title("(b) Range Compression Under Ambient Noise Attenuation")
    ax2.set_ylim(0, 285)
    ax2.legend(ncol=2, frameon=True, facecolor="white", framealpha=0.95, loc="upper right", fontsize=8)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle(
        "Problem 4 Reference Sensitivity: Marine Ambient Noise and Sea-State Scenarios",
        fontsize=12,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    fig.savefig(figures_dir / "fig_B5_q4_noise_range_compression.png")
    plt.close(fig)

    print("Fitted parameters (a, d50, p):", params_by_call)
    print(scen_df.to_string(index=False))


if __name__ == "__main__":
    main()
