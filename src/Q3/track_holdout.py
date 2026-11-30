"""Hold out one natural track and both exposures of every associated experiment."""
from pathlib import Path
import numpy as np
import pandas as pd
import behavior as b

d = b.read(2)
call = d.Type.eq("call")
pair_track = d.expID.map(d.loc[call].set_index("expID").PlaybackTrack)
assert pair_track.notna().all() and d.groupby("expID").size().eq(2).all()
y = (d.HeadsUpYesNo + 2*d.VocalYesNo + 4*d.ApproachYesNo).to_numpy()
t = pd.concat([d[k+"Latency"].where(d[k+"YesNo"]==1)
               for k in ("HeadsUp","Vocal","Approach")],axis=1).min(axis=1).to_numpy()
rows = []
for track in pair_track.unique():
    held = (pair_track==track).to_numpy()
    train = d.loc[~held]
    assert set(train.expID).isdisjoint(d.loc[held,"expID"])
    tracks = {k: sorted(train.loc[train.CallType==k,"PlaybackTrack"].unique()) for k in b.CALLS}
    xt = b.design(train,tracks)
    model = b.fit_models(xt,y[~held],t[~held],np.ones(len(train)))
    test = d.loc[held].copy()
    test.loc[test.Type=="call","PlaybackTrack"] = None
    prob, time = b.predict(model,b.design(test,tracks))
    for j,i in enumerate(test.index):
        same = (~held) & d.CallType.eq(d.at[i,"CallType"]).to_numpy()
        count = np.bincount(y[same],minlength=8)
        ref = (count+.5)/(sum(count)+4)
        for label,p,lat in [("model",prob[j],time[j]),("type_baseline",ref,np.nanmedian(t[same]))]:
            rows.append([i+2,track,d.at[i,"expID"],d.at[i,"Type"],label,1-p[0],int(y[i]>0),
                         (1-p[0]-int(y[i]>0))**2,-np.log(p[y[i]]),abs(lat-t[i])])
out = Path(__file__).resolve().parent
df = pd.DataFrame(rows,columns=["csv_line","held_track","expID","type","method","p_response","observed","brier","logloss8","abs_error_s"])
df.to_csv(out/"track_holdout_predictions.csv",index=False)
assert len(df)==556 and df.held_track.nunique()==28 and df.groupby(["csv_line","method"]).size().eq(1).all()
stats = []
for group,sub in [("all",df),("natural",df[df.type=="call"]),("control",df[df.type=="control"])]:
    for method,part in sub.groupby("method"):
        stats.append([group,method,len(part),part.brier.mean(),part.logloss8.mean(),part.abs_error_s.mean(),part.p_response.mean(),part.observed.mean()])
pd.DataFrame(stats,columns=["subset","method","n","brier","logloss8","mae_s","mean_probability","observed_rate"]).to_csv(out/"track_holdout.csv",index=False)
