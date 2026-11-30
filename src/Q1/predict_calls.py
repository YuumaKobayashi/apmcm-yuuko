"""Predict call types for a CSV containing the six acoustic features."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("input", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
model = np.load(Path(__file__).with_name("classifier.npz"))
data = pd.read_csv(args.input)
x = data[model["features"].tolist()].to_numpy(dtype=float)
if not np.isfinite(x).all():
    parser.error("All six common acoustic features must have finite measurements.")
z = (x-model["mean"])/model["scale"]
logits = np.column_stack([np.ones(len(z)),z])@model["weights"]
p = np.exp(logits-logits.max(axis=1,keepdims=True))
p /= p.sum(axis=1,keepdims=True)
for i,label in enumerate(model["labels"]):
    data["p_"+label] = p[:,i]
data["predicted"] = model["labels"][p.argmax(axis=1)]
with args.output.open("x",encoding="utf-8",newline="") as stream:
    data.to_csv(stream,index=False)
