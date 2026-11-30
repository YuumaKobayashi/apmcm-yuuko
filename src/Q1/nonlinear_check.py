"""Cross-date nonlinear benchmark with inner date folds for covariance shrinkage."""
from pathlib import Path
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent
d = pd.read_csv(out/"out_of_fold.csv")
features = ["Duration","F01","Fpeak","Q25","Q50","Q75"]
x = d[features].to_numpy()
classes = np.array(["flat","mod","tv"])
y = pd.Categorical(d.CallType,categories=classes).codes.astype(int)

def classify(train,test,shrink):
    mean = x[train].mean(axis=0)
    scale = x[train].std(axis=0)
    z = (x-mean)/np.where(scale>0,scale,1)
    scores = []
    for c in range(3):
        group = z[train & (y==c)]
        assert len(group)>1
        cov = (1-shrink)*np.cov(group,rowvar=False)+shrink*np.eye(len(features))
        diff = z[test]-group.mean(axis=0)
        mahal = np.sum(diff*np.linalg.solve(cov,diff.T).T,axis=1)
        scores.append(np.log(len(group)/train.sum())-.5*(np.linalg.slogdet(cov)[1]+mahal))
    return np.argmax(scores,axis=0)

def metrics(truth,pred):
    cm = np.bincount(3*truth+pred,minlength=9).reshape(3,3)
    f1 = 2*cm.diagonal()/np.maximum(1,cm.sum(axis=0)+cm.sum(axis=1))
    return (pred==truth).mean(),f1.mean(),*list(cm.diagonal()/cm.sum(axis=1))

pred = np.zeros(len(d),dtype=int)
parameters = []
for fold in sorted(d.fold.unique()):
    test = d.fold.eq(fold).to_numpy()
    train = ~test
    best = -1
    for shrink in [.15,.5,.85]:
        inner = np.zeros(len(d),dtype=int)
        for date in d.loc[train,"Date"].unique():
            valid = train & d.Date.eq(date).to_numpy()
            inner[valid] = classify(train & ~valid,valid,shrink)
        score = metrics(y[train],inner[train])[1]
        if score>best:
            best,chosen = score,shrink
    pred[test] = classify(train,test,chosen)
    parameters.append([fold,chosen,best])
linear = pd.Categorical(d.predicted,categories=classes).codes
pd.DataFrame([["logistic",*metrics(y,linear)],["nested_QDA",*metrics(y,pred)]],columns=["model","accuracy","macro_F1","recall_flat","recall_mod","recall_tv"]).to_csv(out/"nonlinear_validation.csv",index=False)
pd.DataFrame(parameters,columns=["fold","shrinkage","inner_macro_F1"]).to_csv(out/"nonlinear_folds.csv",index=False)
d[["Date","CallType","fold","predicted"]].assign(QDA=classes[pred]).to_csv(out/"nonlinear_predictions.csv",index=False)
