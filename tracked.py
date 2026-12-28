"""Replay both samples through MLflow and retain tracked validation results."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import wandb


def execute(sample, steps, *options, **flags):
    env = dict(os.environ, **flags)
    subprocess.run([sys.executable, "main.py", f"etl.sample=sample{sample}.csv",
                    f"main.steps='{steps}'", f"main.experiment_name=sample{sample}",
                    *options], env=env, check=True)


def evaluate(sample):
    execute(sample, "download,basic_cleaning", NYC_REFERENCE=str(int(sample == 1)))
    execute(sample, "data_check,data_split")
    scores = []
    with tempfile.TemporaryDirectory() as temp:
        for depth in [10, 50]:
            for trees in [100, 200]:
                path = Path(temp) / f"{depth}-{trees}.json"
                execute(sample, "train_random_forest",
                        f"modeling.random_forest.max_depth={depth}",
                        f"modeling.random_forest.n_estimators={trees}",
                        NYC_SCORE_FILE=str(path))
                scores.append(json.loads(path.read_text()))
    winner = min(scores, key=lambda entry: entry["mae"])
    print("Lowest validation MAE:", winner, flush=True)
    artifact = wandb.Api().artifact(winner["artifact"])
    if "prod" not in artifact.aliases:
        artifact.aliases.append("prod")
        artifact.save()
    execute(sample, "test_regression_model")


if __name__ == "__main__":
    for number in (1, 2):
        evaluate(number)
