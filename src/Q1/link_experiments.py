"""Compare call types across experiments; match acoustic predictions to playback distances."""
from pathlib import Path
import pandas as pd

q = Path(__file__).resolve().parent
root = q.parent
data = root/"problemC/date"
acoustic = pd.read_csv(next(data.glob("Data01*")))
play = pd.read_csv(next(data.glob("Data02*"))).query("Type == 'call'")
curves = pd.read_csv(root/"Q2/q2_curves.csv").rename(columns={"call":"CallType","distance_m":"Distance"})
trials = play.merge(curves[["CallType","Distance","fidelity"]], on=["CallType","Distance"], validate="many_to_one", how="left")
assert len(trials)==139 and trials.fidelity.notna().all()
bands = trials.assign(band=pd.cut(trials.fidelity,[-float("inf"),.5,.7,float("inf")],right=False,labels=["below_0.5","0.5_to_below_0.7","at_least_0.7"]))
rates = bands.groupby(["CallType","band"], observed=True).ResponseYesNo.agg(["sum","size","mean"])
rates.to_csv(root/"Q2/tables/playback_by_fidelity.csv")
summary = acoustic.groupby("CallType")[["Fpeak","F01","Q50"]].median().add_suffix("_median_Hz")
ranges = pd.read_csv(root/"Q2/q2_ranges.csv").query("weights=='equal' and threshold in [0.5,0.7]").pivot(index="call",columns="threshold",values="radius_m")
summary = summary.join(ranges.rename(columns={.5:"possible_m",.7:"reliable_m"}))
summary = summary.join(play.groupby("CallType")[["ResponseYesNo","VocalYesNo","ApproachYesNo"]].mean()).join(play.groupby("CallType").size().rename("playbacks"))
assert len(summary)==3 and summary.notna().all().all()
summary.to_csv(q/"tables/acoustics_range_behavior.csv")
