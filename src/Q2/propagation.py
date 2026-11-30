from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent
DATA = OUT.parent / "problemC" / "date"
CALLS = ["flat", "mod", "tv"]
DIST = np.array([4, 8, 16, 32, 64, 128, 256])
GRID = np.arange(4, 257)
SEED = 1127


def read(num):
    return pd.read_csv(next(DATA.glob(f"Data{num:02d}_*.csv")))


def save(rows, name):
    pd.DataFrame(rows).to_csv(OUT / name, index=False, float_format="%.6g")


def decreasing(values, weights):
    blocks = []
    for value, weight in zip(values, weights):
        blocks.append((value, weight, 1))
        while len(blocks) > 1 and blocks[-2][0] < blocks[-1][0]:
            b, wb, nb = blocks.pop()
            a, wa, na = blocks.pop()
            blocks.append(((a*wa+b*wb)/(wa+wb), wa+wb, na+nb))
    return np.repeat([b[0] for b in blocks], [b[2] for b in blocks])


def propagation():
    rng = np.random.default_rng(SEED)
    ranges, curves = [], []
    fig, ax = plt.subplots()
    for j, call in enumerate(CALLS):
        arrays = [read(3+j+k).to_numpy() for k in (0, 3, 6)]
        for arr in arrays:
            assert arr.shape == (300, 7)
            assert np.array_equal(np.isnan(arr), np.isnan(arrays[0]))
        draws = rng.integers(30, size=(500, 30))
        for label, weights in [('equal', [1/3]*3), ('spectral', [.4,.4,.2]), ('envelope', [.25,.25,.5])]:
            raw = np.average(arrays, axis=0, weights=weights).reshape(30, 10, 7)
            block_sum = np.nansum(raw, axis=1)
            count = np.isfinite(raw).sum(axis=1)
            def fit(indices):
                n = count[indices].sum(axis=0)
                valid = n > 0
                means = block_sum[indices].sum(axis=0)[valid]/n[valid]
                return np.interp(np.log2(GRID), np.log2(DIST[valid]), decreasing(means, n[valid]))
            baseline = fit(np.arange(30))
            boots = np.array([fit(idx) for idx in draws])
            if label == 'equal':
                lo, hi = np.quantile(boots, [.025,.975], axis=0)
                ax.plot(GRID, baseline, label=call)
                ax.fill_between(GRID, lo, hi, alpha=.13)
                curves.extend(dict(call=call, distance_m=d, fidelity=f, low=l, high=h)
                              for d,f,l,h in zip(GRID, baseline, lo, hi))
            for threshold in (.4,.5,.6,.7):
                def radius(curve):
                    passing = GRID[curve >= threshold]
                    return passing[-1] if len(passing) else 3
                radii = [radius(curve) for curve in boots]
                low, high = np.quantile(radii, [.025,.975], method="nearest")
                ranges.append(dict(call=call, weights=label, threshold=threshold, radius_m=radius(baseline),
                                   low_m=low, high_m=high, fraction_at_upper_limit=np.mean(np.array(radii)==256)))
    ax.set(xlabel="Distance (m)", ylabel="Composite fidelity", ylim=(0,1))
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUT/"q2_fidelity.png", dpi=200)
    plt.close(fig)
    save(ranges,"q2_ranges.csv")
    save(curves,"q2_curves.csv")


if __name__ == "__main__":
    propagation()
