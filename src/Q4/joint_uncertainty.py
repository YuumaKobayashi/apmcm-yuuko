"""Propagate acoustic-block and playback-pair sampling variation through Q4."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
sys.path[:0] = [str(OUT.parent/"Q2"),str(OUT.parent/"Q3")]
import propagation as acoustic
import behavior as b

DRAWS = 500
rng = np.random.default_rng(1128)
data = b.read(2)
groups, pair = np.unique(data.expID,return_inverse=True)
tracks = {k:sorted(data.loc[data.CallType==k,"PlaybackTrack"].unique()) for k in b.CALLS}
x = b.design(data,tracks)
y = (data.HeadsUpYesNo+2*data.VocalYesNo+4*data.ApproachYesNo).to_numpy()
t = pd.concat([data[k+"Latency"].where(data[k+"YesNo"]==1) for k in ("HeadsUp","Vocal","Approach")],axis=1).min(axis=1).to_numpy()
scenarios = pd.read_csv(OUT/"scenarios.csv")
conditions = scenarios[["scenario","threshold","loss","width"]].drop_duplicates().reset_index(drop=True)
tau,loss,width = [conditions[k].to_numpy()[:,None] for k in ["threshold","loss","width"]]
objectives = {"equal":[1/3]*3,"contact":[.2,.6,.2],"recruit":[.2,.2,.6]}
bits = np.array([[(i>>j)&1 for j in range(3)] for i in range(8)])
utility = bits @ np.array(list(objectives.values())).T
radius_rows,prob_rows = [],[]
# Store fitted coefficients once per draw so each scenario uses the same playback sample.
models = []
for draw in range(DRAWS+1):
    weight = np.ones(len(data)) if draw==0 else np.bincount(rng.integers(len(groups),size=len(groups)),minlength=len(groups))[pair]
    models.append(b.fit_models(x,y,t,weight))
for j,call in enumerate(b.CALLS):
    arrays = [acoustic.read(3+j+k).to_numpy() for k in (0,3,6)]
    a = np.mean(arrays,axis=0).reshape(30,10,7)
    sums,counts = np.nansum(a,axis=1),np.isfinite(a).sum(axis=1)
    sample = data.loc[data.CallType==call,"Distance"]
    dist = np.arange(sample.min(),sample.max()+1)
    pick = np.searchsorted(dist,[50,100,150])
    curves = []
    for draw in range(DRAWS+1):
        idx = np.arange(30) if draw==0 else rng.integers(30,size=30)
        n = counts[idx].sum(axis=0)
        assert (n>0).all()
        fit = acoustic.decreasing(sums[idx].sum(axis=0)/n,n)
        curves.append(np.interp(np.log2(dist),np.log2(acoustic.DIST),fit))
    for context in b.CONTEXT:
        grid = pd.DataFrame(dict(CallType=call,Distance=dist,Context=context,Npenguins=8,PlaybackTrack=None))
        xc = b.design(grid,tracks)
        x0 = b.design(grid.assign(CallType="control"),tracks)
        radii,probs = [],[]
        for model,f in zip(models,curves):
            pc,_ = b.predict(model,xc)
            p0,_ = b.predict(model,x0)
            ret = (1+np.exp((.5-f)/width))/(1+np.exp((tau-(1-loss)*f)/width))
            benefit = p0@utility + ret[:,:,None]*((pc-p0)@utility)
            eligible = ((1-loss)*f>=tau)[:,:,None,None] & (benefit[:,:,:,None]>=np.array([.15,.25]))
            radii.append(np.where(eligible,dist[None,:,None,None],0).max(axis=1))
            probs.append(1-(p0[:,0]+ret*(pc[:,0]-p0[:,0]))[:,pick])
        radii,probs = np.array(radii),np.array(probs)
        for i,c in conditions.iterrows():
            base = conditions.index[(conditions.scenario=="normal") & (conditions.width==c.width)][0]
            key = [call,context,c.scenario,c.width]
            for k,d in enumerate(dist[pick]):
                v = probs[:,i,k]
                delta = v-probs[:,base,k]
                prob_rows.append(key+[d,v[0],*np.quantile(v[1:],[.025,.975]),delta[0],*np.quantile(delta[1:],[.025,.975])])
            for o,name in enumerate(objectives):
                for u,cut in enumerate([.15,.25]):
                    v = radii[:,i,o,u]
                    delta = v-radii[:,base,o,u]
                    radius_rows.append(key+[name,cut,v[0],*np.quantile(v[1:],[.025,.975],method="nearest"),np.mean(v[1:]==0),np.mean(v[1:]==dist[-1]),delta[0],*np.quantile(delta[1:],[.025,.975],method="nearest")])
key = ["call","context","scenario","width"]
p = pd.DataFrame(prob_rows,columns=key+["distance_m","p_any","low","high","change","change_low","change_high"])
r = pd.DataFrame(radius_rows,columns=key+["objective","cutoff","radius_m","low_m","high_m","no_radius_fraction","at_limit_fraction","change_m","change_low_m","change_high_m"])
old = pd.read_csv(OUT/"radii.csv")
cmp = r.merge(old,on=key+["objective","cutoff"],validate="one_to_one")
assert len(cmp)==len(r)==len(old)==648 and np.array_equal(cmp.radius_m_x,cmp.radius_m_y.fillna(0))
cmp = p.merge(scenarios.query("objective=='equal'"),on=key+["distance_m"],validate="one_to_one")
assert len(cmp)==len(p)==324 and np.allclose(cmp.p_any_x,cmp.p_any_y,atol=1e-6)
assert p.low.between(0,1).all() and p.high.between(0,1).all()
r.to_csv(OUT/"joint_radius.csv",index=False)
p.to_csv(OUT/"joint_response.csv",index=False)
# Conditional fractions are explicit assumptions. Even the smallest responding group has one responder.
counts = pd.concat([p.assign(response_fraction=f,conditional_individuals=8*f,expected_individuals=p.p_any*8*f,low_individuals=p.low*8*f,high_individuals=p.high*8*f) for f in [.125,.25,.5,1]],ignore_index=True)
counts.to_csv(OUT/"individual_sensitivity.csv",index=False)
