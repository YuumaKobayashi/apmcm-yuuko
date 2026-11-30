from pathlib import Path
from math import comb
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent
DATA = OUT.parent / "problemC" / "date"
CALLS = ["flat", "mod", "tv"]
SEED = 1127

def read(num):
    return pd.read_csv(next(DATA.glob(f"Data{num:02d}_*.csv")))


def save(rows, name):
    pd.DataFrame(rows).to_csv(OUT / name, index=False, float_format="%.6g")


TYPES = ["control", *CALLS]
CONTEXT = ["commuting","searching","after"]
LABELS = ["none","H","V","HV","A","HA","VA","HVA"]


def design(frame, tracks):
    cols = [np.ones(len(frame))]
    cols.extend((frame.CallType == t).to_numpy() for t in CALLS)
    cols.extend((frame.Context == c).to_numpy() for c in CONTEXT[1:])
    cols.extend([np.log2(frame.Distance/100), np.log2(frame.Npenguins/8)])
    for t in CALLS:
        subset = tracks[t]
        for track in subset:
            deviation = (frame.PlaybackTrack == track).astype(float) - (frame.CallType == t)/len(subset)
            cols.append(deviation.where(frame.PlaybackTrack.notna(), 0))
    return np.column_stack(cols)


def fit_models(x, y, time, weights):
    # Ridge multinomial logistic regression. The step uses a global curvature bound.
    penalty = np.r_[0., np.ones(7), np.full(x.shape[1]-8,4.)]
    beta = np.zeros((x.shape[1],8))
    target = np.eye(8)[y]
    lipschitz = .5*np.linalg.norm(x.T @ (weights[:,None]*x),2)+penalty.max()
    z = beta.copy()
    for i in range(350):
        logits = x @ z
        probs = np.exp(logits-logits.max(axis=1,keepdims=True))
        probs /= probs.sum(axis=1,keepdims=True)
        grad = x.T @ ((probs-target)*weights[:,None]) + penalty[:,None]*z
        new = z-grad/lipschitz
        z = new + (i/(i+3))*(new-beta)
        beta = new
        if np.max(np.abs(grad)) < 1e-5:
            break
    valid = y > 0
    weighted = x[valid].T * weights[valid]
    coef = np.linalg.solve(weighted @ x[valid]+np.diag(penalty), weighted @ np.log1p(time[valid]))
    return beta,coef


def predict(fit,x):
    beta,coef = fit
    logits = x @ beta
    p = np.exp(logits-logits.max(axis=1,keepdims=True))
    p /= p.sum(axis=1,keepdims=True)
    return p, np.clip(np.expm1(x @ coef),0,60)


def behavior():
    rng = np.random.default_rng(SEED)
    d = read(2)
    tracks = {t:sorted(d.loc[d.CallType==t,"PlaybackTrack"].unique()) for t in CALLS}
    x = design(d, tracks)
    y = (d.HeadsUpYesNo+2*d.VocalYesNo+4*d.ApproachYesNo).to_numpy()
    lat = pd.concat([d[b+"Latency"].where(d[b+"YesNo"]==1) for b in ["HeadsUp","Vocal","Approach"]],axis=1).min(axis=1).to_numpy()
    assert np.array_equal(y>0, np.isfinite(lat)) and np.array_equal(y>0,d.ResponseYesNo==1)
    groups, ix = np.unique(d.expID,return_inverse=True)
    grid = pd.DataFrame([(t,c,m,8) for t in TYPES for c in CONTEXT for m in (50,100,150)],
                        columns=["CallType","Context","Distance","Npenguins"])
    grid["PlaybackTrack"] = None
    gx = design(grid,tracks)
    model = fit_models(x,y,lat,np.ones(len(d)))
    # Vary group size at a common distance within each context and call type.
    size_grid = pd.concat([grid.loc[grid.Distance.eq(100)].assign(Npenguins=n)
                           for n in (4, 8, 16)], ignore_index=True)
    size_probs, size_times = predict(model, design(size_grid, tracks))
    size_table = size_grid.drop(columns="PlaybackTrack").assign(
        p_response=1-size_probs[:, 0], conditional_time_s=size_times)
    save(size_table, "group_size_contrast.csv")
    probs, times = predict(model,gx)
    pred = grid.drop(columns="PlaybackTrack").copy()
    for j,label in enumerate(LABELS):
        pred["p_"+label] = probs[:,j]
    pred["p_response"] = 1-probs[:,0]
    pred["conditional_time_s"] = times
    boot = []
    for _ in range(200):
        w = np.bincount(rng.integers(len(groups),size=len(groups)),minlength=len(groups))[ix]
        bp, bt = predict(fit_models(x,y,lat,w),gx)
        boot.append(np.column_stack([1-bp[:,0],bt]))
    for j,field in enumerate(["p_response","time_s"]):
        pred[field+"_low"],pred[field+"_high"] = np.quantile(np.array(boot)[:,:,j],[.025,.975],axis=0)
    obs = d.groupby(["CallType","Context","Distance","Npenguins"]).ResponseYesNo.agg(["size","sum"])
    pred = pred.join(obs,on=["CallType","Context","Distance","Npenguins"])
    pred[["size","sum"]] = pred[["size","sum"]].fillna(0).astype(int)
    pred["observation"] = np.select([pred["size"]==0,pred["sum"]==0],["no matching trial","no response observed"],default="response observed")
    assert np.allclose(probs.sum(axis=1),1)
    save(pred,"q3_predictions.csv")
    fold_prob = np.empty(len(d))
    fold_time = np.empty(len(d))
    for ids in np.array_split(rng.permutation(groups),5):
        test = d.expID.isin(ids).to_numpy()
        p,t = predict(fit_models(x,y,lat,(~test).astype(float)),x[test])
        fold_prob[test],fold_time[test] = 1-p[:,0],t
    pairs = d.pivot(index="expID",columns="Type",values="ResponseYesNo")
    a = sum((pairs.call==1)&(pairs.control==0))
    b = sum((pairs.call==0)&(pairs.control==1))
    exact = min(1,2*sum(comb(a+b,i) for i in range(min(a,b)+1))/2**(a+b))
    print("discordant pairs, exact McNemar p:",a,b,exact)
    print("grouped CV Brier, responder MAE (s):",np.mean((fold_prob-(y>0))**2),np.mean(np.abs(fold_time[y>0]-lat[y>0])))
    save(d.groupby("Type")[["HeadsUpDuration","ApproachDuration","VocalNcalls","VocalNcallsBefore"]].mean().reset_index(),"q3_intensity.csv")
    fig, ax = plt.subplots()
    for t in TYPES:
        subset = pred[(pred.CallType==t)&(pred.Context=="commuting")]
        ax.plot(subset.Distance,subset.p_response,marker="o",label=t)
    ax.set(xlabel="Distance (m)",ylabel="Response probability",ylim=(0,1),title="Commuting groups of eight")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUT/"q3_response.png",dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    behavior()
