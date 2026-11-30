"""Compare two call types using the main ten-row block bootstrap."""

import numpy as np

from propagation import CALLS, DIST, GRID, SEED, decreasing, read


def strict_distance(block_sum, count, indices):
    totals = count[indices].sum(axis=0)
    valid = totals > 0
    means = block_sum[indices].sum(axis=0)[valid] / totals[valid]
    fitted = decreasing(means, totals[valid])
    curve = np.interp(np.log2(GRID), np.log2(DIST[valid]), fitted)
    return GRID[curve >= 0.7].max(initial=GRID[0] - 1)


def main():
    rng = np.random.default_rng(SEED)
    results = {}
    for index, call in enumerate(CALLS):
        # Advance the RNG exactly as in the primary analysis.
        draws = rng.integers(30, size=(500, 30))
        if call == "flat":
            continue
        matrices = [read(3 + index + k).to_numpy() for k in (0, 3, 6)]
        raw = np.mean(matrices, axis=0).reshape(30, 10, 7)
        block_sum = np.nansum(raw, axis=1)
        count = np.isfinite(raw).sum(axis=1)
        point = strict_distance(block_sum, count, np.arange(30))
        samples = np.array([strict_distance(block_sum, count, row) for row in draws])
        results[call] = point, samples

    mod, mod_draws = results["mod"]
    tv, tv_draws = results["tv"]
    low, high = np.quantile(tv_draws - mod_draws, [0.025, 0.975], method="nearest")
    print(f"Two-voice minus modulated: {tv - mod:+d} m, conditional 95% interval [{low:+d}, {high:+d}] m.")


if __name__ == "__main__":
    main()
