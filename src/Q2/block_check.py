"""Check sensitivity to the three putative 100-row exemplar blocks."""
from pathlib import Path
import numpy as np
import pandas as pd
from propagation import decreasing, DIST, GRID, CALLS, read

out = Path(__file__).resolve().parent
rows = []
for j,call in enumerate(CALLS):
    composite = np.mean([read(3+j+k).to_numpy() for k in (0,3,6)],axis=0)
    for block in range(3):
        data = composite[np.arange(300)//100 != block]
        n = np.isfinite(data).sum(axis=0)
        valid = n>0
        means = np.nanmean(data[:,valid],axis=0)
        curve = np.interp(np.log2(GRID),np.log2(DIST[valid]),decreasing(means,n[valid]))
        for tau in [.5,.6,.7]:
            passing = GRID[curve>=tau]
            rows.append([call,block+1,tau,passing[-1] if len(passing) else np.nan])
pd.DataFrame(rows,columns=["call","omitted_block","threshold","radius_m"]).to_csv(out/"block_sensitivity.csv",index=False)
