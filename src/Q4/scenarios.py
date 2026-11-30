"""Compare matched conditions for a group of eight under explicit noise assumptions."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent/"Q3"))
import behavior as b

d = b.read(2)
tracks = {t:sorted(d.loc[d.CallType==t,"PlaybackTrack"].unique()) for t in b.CALLS}
x = b.design(d,tracks)
y = (d.HeadsUpYesNo+2*d.VocalYesNo+4*d.ApproachYesNo).to_numpy()
lat = pd.concat([d[k+"Latency"].where(d[k+"YesNo"]==1) for k in ("HeadsUp","Vocal","Approach")],axis=1).min(axis=1).to_numpy()
fit = b.fit_models(x,y,lat,np.ones(len(d)))
curves = pd.read_csv(out.parent/"Q2/q2_curves.csv")
scenarios = [("normal",.5,0),("threshold60",.6,0),("threshold70",.7,0),
             ("loss05",.5,.05),("loss10",.5,.10),("loss20",.5,.20)]
weights = {"contact":[.2,.6,.2],"recruit":[.2,.2,.6],"equal":[1/3]*3}
bits = np.array([[(i>>j)&1 for j in range(3)] for i in range(8)])
rows,radii = [],[]
for call in b.CALLS:
    sample = d.loc[d.CallType==call,"Distance"]
    dist = np.arange(sample.min(),sample.max()+1)
    f = curves[curves.call==call].set_index("distance_m").loc[dist,"fidelity"].to_numpy()
    for context in b.CONTEXT:
        grid = pd.DataFrame(dict(CallType=call,Distance=dist,Npenguins=8,Context=context,PlaybackTrack=None))
        pc,_ = b.predict(fit,b.design(grid,tracks))
        p0,_ = b.predict(fit,b.design(grid.assign(CallType="control"),tracks))
        for scenario,tau,loss in scenarios:
            for width in [.05,.10]:
                # Relative retention ensures that normal conditions reproduce Q3 exactly.
                retention = (1+np.exp((.5-f)/width))/(1+np.exp((tau-(1-loss)*f)/width))
                assert np.all((retention >= 0)&(retention<=1+1e-12))
                mixed = p0+retention[:,None]*(pc-p0)
                assert np.allclose(mixed.sum(axis=1),1) and mixed.min()>=-1e-10
                for objective,w in weights.items():
                    utility = mixed @ bits @ w
                    for cutoff in [.15,.25]:
                        ok = ((1-loss)*f>=tau)&(utility>=cutoff)
                        r = dist[ok].max() if ok.any() else np.nan
                        radii.append([call,context,scenario,width,objective,cutoff,r,dist.min(),dist.max(),bool(ok[-1]),int(np.sum(np.diff(ok.astype(int))==1))])
                    for i in np.where(np.isin(dist,[50,100,150]))[0]:
                        rows.append([call,context,8,dist[i],scenario,tau,loss,width,objective,f[i],retention[i],1-mixed[i,0],utility[i]])
cols = ["call","context","N","distance_m","scenario","threshold","loss","width","objective","fidelity","retention","p_any","utility"]
pred = pd.DataFrame(rows,columns=cols)
pred.to_csv(out/"scenarios.csv",index=False)
rad = pd.DataFrame(radii,columns=["call","context","scenario","width","objective","cutoff","radius_m","support_min","support_max","at_upper_bound","entries_after_first_bin"])
rad.to_csv(out/"radii.csv",index=False)
# Sensitivity at the representative condition in the manuscript.
example = pd.DataFrame(dict(CallType=["tv"], Distance=[100], Npenguins=[8],
                            Context=["commuting"], PlaybackTrack=[None]))
call_prob, _ = b.predict(fit, b.design(example, tracks))
control_prob, _ = b.predict(fit, b.design(example.assign(CallType="control"), tracks))
fidelity = curves.loc[(curves.call == "tv") & (curves.distance_m == 100), "fidelity"].item()
widths = np.array([.025, .05, .10])
retention = (1 + np.exp((.5 - fidelity) / widths)) / (1 + np.exp((.5 - .8*fidelity) / widths))
response = 1 - (control_prob[0, 0] + retention * (call_prob[0, 0] - control_prob[0, 0]))
pd.DataFrame({"call": "tv", "context": "commuting", "N": 8, "distance_m": 100,
              "threshold": .5, "loss": .20, "width": widths,
              "p_any": response}).to_csv(out/"transition_width_sensitivity.csv", index=False)
selected = pred.query("context=='commuting' and distance_m==100 and width==0.05 and objective=='equal'")
selected.pivot(index="call",columns="scenario",values="p_any")[["normal","loss10","loss20","threshold70"]].plot.bar(rot=0)
plt.ylabel("Scenario probability of any response")
plt.xlabel("Call type (commuting, 8 penguins, 100 m)")
plt.tight_layout()
plt.savefig(out/"scenarios.png",dpi=200)
