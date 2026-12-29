"""Clean rental prices, dates and geographic coordinates."""
import argparse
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
        keep = (df.price.between(args.min_price, args.max_price)
                & df.longitude.between(-74.25, -73.50)
                & df.latitude.between(40.5, 41.2))
        df = df.loc[keep].copy()
        df["last_review"] = pd.to_datetime(df.last_review)
        df.to_csv("clean_sample.csv", index=False)
        artifact = wandb.Artifact(args.output_artifact, type=args.output_type,
                                  description=args.output_description)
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