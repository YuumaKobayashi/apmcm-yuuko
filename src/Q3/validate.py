"""Out-of-pair scores against simple training-fold references."""
from pathlib import Path
import numpy as np
import pandas as pd
import behavior as b

d=b.read(2)
tracks={t:sorted(d.loc[d.CallType==t,"PlaybackTrack"].unique()) for t in b.CALLS}
x=b.design(d,tracks)
y=(d.HeadsUpYesNo+2*d.VocalYesNo+4*d.ApproachYesNo).to_numpy()
t=pd.concat([d[k+"Latency"].where(d[k+"YesNo"]==1) for k in ("HeadsUp","Vocal","Approach")],axis=1).min(axis=1).to_numpy()
rows=[]
for ids in np.array_split(np.random.default_rng(b.SEED).permutation(np.unique(d.expID)),5):
    test=d.expID.isin(ids).to_numpy()
    model=b.fit_models(x,y,t,(~test).astype(float))
    prob,time=b.predict(model,x[test])
    for j,i in enumerate(np.flatnonzero(test)):
        train=(~test)&(d.CallType==d.CallType.iloc[i]).to_numpy()
        counts=np.bincount(y[train],minlength=8)
        baseline=(counts+.5)/(counts.sum()+4)
        rows.append([i,*(1-prob[j,0],1-baseline[0]),prob[j,y[i]],baseline[y[i]],time[j],np.nanmedian(t[train])])
o=pd.DataFrame(rows,columns=["row","main","baseline","main_observed","baseline_observed","main_time","baseline_time"]).set_index("row").sort_index()
metrics=[]
for name in ["main","baseline"]:
    metrics.append([name,np.mean((o[name]-(y>0))**2),-np.log(o[name+"_observed"]).mean(),np.nanmean(abs(o[name+"_time"]-t))])
pd.DataFrame(metrics,columns=["model","Brier","log_loss_8way","time_MAE_s"]).to_csv(Path(__file__).with_name("group_validation.csv"),index=False)
