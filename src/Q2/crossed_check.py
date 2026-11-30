"""Compare dependence assumptions for paired correlations, conditional on three exemplars."""
from pathlib import Path
import numpy as np
import pandas as pd
import propagation as q

rng = np.random.default_rng(1128)
rows = []
for j,call in enumerate(q.CALLS):
    raw = np.mean([q.read(j+3+k).to_numpy() for k in (0,3,6)],axis=0).reshape(3,10,10,7)
    draws = []
    for rep in range(501):
        pieces = []
        for example in raw:
            refs,recordings = (rng.integers(10,size=(2,10)) if rep else (np.arange(10),np.arange(10)))
            pieces.append(example[refs[:,None],recordings[None,:]])
        cells = np.concatenate(pieces).reshape(-1,7)
        n = np.isfinite(cells).sum(axis=0)
        valid = n>0
        fit = q.decreasing(np.nanmean(cells[:,valid],axis=0),n[valid])
        assert valid[0] and valid[-1]
        curve = np.interp(np.log2(q.GRID),np.log2(q.DIST[valid]),fit)
        draws.append([max(q.GRID[curve>=tau],default=0) for tau in (.5,.6,.7)])
    draws = np.array(draws)
    for i,tau in enumerate((.5,.6,.7)):
        rows.append([call,tau,draws[0,i],*np.quantile(draws[1:,i],[.025,.975],method="nearest")])
out = Path(__file__).resolve().parent
df = pd.DataFrame(rows,columns=["call","threshold","radius_m","low_m","high_m"])
ref = pd.read_csv(out/"q2_ranges.csv").query("weights=='equal'")
check = df.merge(ref,on=["call","threshold"],validate="one_to_one")
assert len(check)==9 and (check.radius_m_x==check.radius_m_y).all()
df.to_csv(out/"crossed_recordings.csv",index=False)
