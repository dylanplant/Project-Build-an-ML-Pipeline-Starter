"""Clean rental prices, dates and geographic coordinates."""
import argparse
import csv
import os
import pandas as pd
import wandb


def go(args: argparse.Namespace) -> None:
    """Clean the input listings and upload a versioned CSV artifact to W&B.

    Args:
        args (argparse.Namespace): Parsed command-line arguments with these fields:
            input_artifact (str): Raw CSV artifact name and version or alias.
            output_artifact (str): Destination artifact collection name.
            output_type (str): W&B artifact type for the cleaned dataset.
            output_description (str): Description attached to the new version.
            min_price (float): Minimum nightly price in USD, inclusive.
            max_price (float): Maximum nightly price in USD, inclusive.

    Returns:
        None. Writes clean_sample.csv and logs it to the active W&B project.
    """
    with wandb.init(job_type="basic_cleaning", config=vars(args)) as run:
        df = pd.read_csv(run.use_artifact(args.input_artifact).file())
        priced = df.loc[df.price.between(args.min_price, args.max_price)]
        in_bounds = (priced.longitude.between(-74.25, -73.50)
                     & priced.latitude.between(40.5, 41.2))
        rejected = priced.loc[~in_bounds, ["id", "latitude", "longitude"]]
        audit = {
            "input_rows": len(df),
            "price_eligible_rows": len(priced),
            "outside_bounds": len(rejected),
            "clean_rows": int(in_bounds.sum()),
            "csv_format": "UTF-8, all fields quoted, ISO calendar dates",
        }
        print("Cleaning audit:", audit, flush=True)
        print("Excluded coordinates:", rejected.head(10).to_dict("records"), flush=True)
        df = priced.loc[in_bounds].copy()
        df["last_review"] = pd.to_datetime(df.last_review)
        # Quote every field consistently, including titles with commas and newlines.
        df.to_csv("clean_sample.csv", index=False, quoting=csv.QUOTE_ALL,
                  date_format="%Y-%m-%d", encoding="utf-8", lineterminator="\n")
        restored = pd.read_csv("clean_sample.csv")
        if restored.id.tolist() != df.id.tolist() or list(restored) != list(df):
            raise ValueError("CSV round trip changed listing IDs, order or schema")
        run.summary.update(audit)
        artifact = wandb.Artifact(args.output_artifact, type=args.output_type,
                                  description=args.output_description, metadata=audit)
        artifact.add_file("clean_sample.csv")
        aliases = ["latest"]
        if os.getenv("NYC_REFERENCE") == "1":
            aliases.append("reference")
        run.log_artifact(artifact, aliases=aliases).wait()
        print("W&B run:", run.url)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input_artifact", type=str, required=True, help="Raw CSV artifact and alias")
    parser.add_argument("--output_artifact", type=str, required=True, help="Clean artifact name")
    parser.add_argument("--output_type", type=str, required=True, help="W&B artifact type")
    parser.add_argument("--output_description", type=str, required=True, help="Description of the cleaned sample")
    parser.add_argument("--min_price", type=float, required=True, help="Inclusive nightly minimum in dollars")
    parser.add_argument("--max_price", type=float, required=True, help="Inclusive nightly maximum in dollars")
    go(parser.parse_args())