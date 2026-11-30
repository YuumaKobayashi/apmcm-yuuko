"""Sensitivity of the six omnibus comparisons to date-specific recording conditions."""
from pathlib import Path
import numpy as np
import pandas as pd
out = Path(__file__).resolve().parent
d = pd.read_csv(next((out.parent/"problemC/date").glob("Data01*")))
features = ["Duration","F01","Fpeak","Q25","Q50","Q75"]
ranks = d[features].rank().to_numpy()
y = pd.Categorical(d.CallType).codes
blocks = [g.index.to_numpy() for _,g in d.groupby("Date")]
def statistic(labels):
    return sum(ranks[labels==k].sum(axis=0)**2 / (labels==k).sum() for k in range(3))
obs = statistic(y)
rng = np.random.default_rng(1128)
hits = np.zeros(len(features))
for repeat in range(4999):
    yp = y.copy()
    for idx in blocks:
        yp[idx] = rng.permutation(y[idx])
    hits += statistic(yp)>=obs-1e-8
p = (1+hits)/5000
order = np.argsort(p)
adj = np.empty_like(p)
adj[order] = np.minimum(1,np.maximum.accumulate(p[order]*np.arange(len(p),0,-1)))
pd.DataFrame(dict(feature=features,p_within_date=p,p_holm=adj)).to_csv(out/"within_date.csv",index=False)
