"""Q1 tests and out-of-date generalization using only NumPy and pandas."""
from pathlib import Path
from itertools import combinations
from math import erfc, exp, sqrt
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent
d = pd.read_csv(next((OUT.parent/"problemC/date").glob("Data01*")))
features = ["Duration","F01","Fpeak","Q25","Q50","Q75"]
labels = ["flat","mod","tv"]
y = pd.Categorical(d.CallType, categories=labels).codes
rows = []
for feature in features+["PulseRate"]:
    groups = labels if feature in features else labels[1:]
    for subset in ([groups] if len(groups)==3 else []) + list(combinations(groups,2)):
        s = d.loc[d.CallType.isin(subset),[feature,"CallType"]].dropna()
        ranks = s[feature].rank()
        n = len(s)
        ties = s[feature].value_counts().to_numpy()
        correction = 1-(ties**3-ties).sum()/(n**3-n)
        sizes = s.CallType.value_counts()
        sums = ranks.groupby(s.CallType).sum()
        if len(subset)==3:
            stat = (12/(n*(n+1))*(sums**2/sizes).sum()-3*(n+1))/correction
            p = exp(-stat/2)  # chi-square, two degrees of freedom
            test = "Kruskal-Wallis"
        else:
            a,b = sizes[subset[0]],sizes[subset[1]]
            stat = sums[subset[0]]-a*(a+1)/2
            sd = sqrt(a*b*(n+1)*correction/12)
            p = erfc(max(0,abs(stat-a*b/2)-.5)/(sd*sqrt(2)))
            test = "Mann-Whitney"
        rows.append(dict(feature=feature,groups="/".join(subset),n=n,test=test,stat=stat,p=p))
tests = pd.DataFrame(rows)
for _, group in tests.groupby("test"):
    ordered = group.sort_values("p")
    tests.loc[ordered.index,"p_holm"] = np.minimum(1,np.maximum.accumulate(ordered.p.to_numpy()*np.arange(len(group),0,-1)))
tests.to_csv(OUT/"tests.csv",index=False)

def fit(x, target):
    mean,scale = x.mean(axis=0),x.std(axis=0)
    scale[scale==0] = 1
    z = np.column_stack([np.ones(len(x)),(x-mean)/scale])
    w = np.zeros((z.shape[1],3))
    step = 1/(.5*np.linalg.norm(z,2)**2+1)
    for _ in range(3000):
        logits = z@w
        probs = np.exp(logits-logits.max(axis=1,keepdims=True))
        probs /= probs.sum(axis=1,keepdims=True)
        grad = z.T@(probs-np.eye(3)[target])
        grad[1:] += w[1:]
        w -= step*grad
        if abs(grad).max()<1e-7:
            break
    return mean,scale,w

def scores(truth,pred):
    cm = np.bincount(3*truth.astype(int)+pred,minlength=9).reshape(3,3)
    recall = cm.diagonal()/cm.sum(axis=1)
    f1 = 2*cm.diagonal()/np.maximum(cm.sum(axis=0)+cm.sum(axis=1),1)
    return cm, [np.mean(truth==pred),f1.mean(),*recall]

# Greedy balancing by recording count, independent of acoustic features and labels.
folds = [[] for _ in range(5)]
sizes = np.zeros(5)
for date,count in d.Date.value_counts().items():
    k = np.argmin(sizes)
    folds[k].append(date)
    sizes[k] += count
x = d[features].to_numpy()
models = {"majority":None,"six_features":x}
for j,name in enumerate(features):
    models["omit_"+name] = np.delete(x,j,axis=1)
models["with_availability"] = np.column_stack([x,d.F02.notna(),d.PulseRate.notna()])
metrics = []
for name,data in models.items():
    pred = np.full(len(y),-1)
    for fold,dates in enumerate(folds):
        mask = d.Date.isin(dates)
        assert not set(d.Date[mask]) & set(d.Date[~mask])
        if data is None:
            pred[mask] = np.bincount(y[~mask]).argmax()
        else:
            mean,scale,w = fit(data[~mask],y[~mask])
            pred[mask] = (np.column_stack([np.ones(mask.sum()),(data[mask]-mean)/scale])@w).argmax(axis=1)
    assert (pred>=0).all()
    cm,m = scores(y,pred)
    metrics.append([name,*m])
    if name=="six_features":
        pd.DataFrame(cm,index=labels,columns=labels).to_csv(OUT/"confusion.csv",index_label="true")
        d.assign(predicted=np.array(labels)[pred],fold=d.Date.map({v:i+1 for i,dates in enumerate(folds) for v in dates})).to_csv(OUT/"out_of_fold.csv",index=False)
mean,scale,w = fit(x,y)
np.savez(OUT/"classifier.npz",mean=mean,scale=scale,weights=w,labels=labels,features=features)
pd.DataFrame(metrics,columns=["model","accuracy","macro_F1",*["recall_"+t for t in labels]]).to_csv(OUT/"validation.csv",index=False)
