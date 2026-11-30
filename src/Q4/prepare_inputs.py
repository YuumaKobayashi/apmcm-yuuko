"""Prepare matched acoustic and behavioural inputs for the Q4 scenarios."""
from pathlib import Path

import pandas as pd


def main():
    output = Path(__file__).resolve().parent
    root = output.parent
    acoustic = pd.read_csv(root / "Q2/q2_curves.csv").rename(
        columns={"call": "CallType", "distance_m": "Distance", "low": "fidelity_low", "high": "fidelity_high"}
    )
    behavioral = pd.read_csv(root / "Q3/q3_predictions.csv")
    natural = behavioral.loc[behavioral.CallType != "control"]
    keys = ["CallType", "Distance"]
    merged = natural.merge(acoustic, on=keys, how="left", validate="many_to_one")
    assert len(merged) == 27 and merged.fidelity.notna().all()
    assert not merged.duplicated(keys + ["Context", "Npenguins"]).any()
    merged.to_csv(output / "scenario_inputs.csv", index=False)


if __name__ == "__main__":
    main()
