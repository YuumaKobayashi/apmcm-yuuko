"""Verify the nine counts transcribed in B's review and the paired response table."""
from pathlib import Path
import pandas as pd
root = Path(__file__).resolve().parents[2]
d = pd.read_csv(next((root/"problemC/date").glob("Data02*")))
s = d[d.Type.eq("call") & d.Distance.isin([50,100,150])]
result = s.groupby(["Distance","CallType"]).agg(
    trials=("expID","size"),response=("ResponseYesNo","sum"),H=("HeadsUpYesNo","sum"),
    V=("VocalYesNo","sum"),A=("ApproachYesNo","sum"))
expected = [[4,3,3,3,3],[8,6,6,5,3],[9,6,3,4,2],[14,9,5,9,0],[5,0,0,0,0],[11,7,4,7,1],[3,2,0,2,0],[3,2,0,2,1],[2,2,1,2,0]]
assert result.to_numpy().tolist()==expected
pairs = d.pivot(index="expID",columns="Type",values="ResponseYesNo")
assert pairs.value_counts().to_dict()=={(1,0):74,(0,1):2,(1,1):16,(0,0):47}
result.to_csv(root/"Q3/tables/observed_distance_counts.csv")
