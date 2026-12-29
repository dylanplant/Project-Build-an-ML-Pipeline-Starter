"""Verify the review history using the actual versioned W&B files."""
from tempfile import TemporaryDirectory
from pathlib import Path

import pandas as pd
import wandb


def main() -> None:
    api = wandb.Api()
    collection = "dplantfootball-wgu/nyc_airbnb/clean_sample.csv"
    with TemporaryDirectory() as tmp:
        def read(alias: str) -> pd.DataFrame:
            artifact = api.artifact(f"{collection}:{alias}", type="clean_data")
            folder = Path(tmp) / alias
            folder.mkdir()
            data = pd.read_csv(artifact.file(root=str(folder)))
            print(alias, artifact.version, len(data), "rows", artifact.digest)
            return data

        prior = read("v1")
        baseline = read("v2")
        current = read("latest")
        valid = (baseline.latitude.between(40.5, 41.2)
                 & baseline.longitude.between(-74.25, -73.50))
        excluded = baseline.loc[~valid, ["id", "latitude", "longitude"]]
        print("v2 rejected rows:", excluded.to_dict("records"))
        assert excluded.id.tolist() == [10830083]
        pd.testing.assert_frame_equal(prior, baseline.loc[valid].reset_index(drop=True),
                                      check_exact=True)
        pd.testing.assert_frame_equal(prior, current, check_exact=True)
        pd.testing.assert_frame_equal(current, read("reference"), check_exact=True)
        print("Verified: all values and row order match v1 and the valid subset of v2.")


if __name__ == "__main__":
    main()
