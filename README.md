# NYC short-term rentals | Nightly price estimation
 
[GitHub repository](https://github.com/dylanplant/Project-Build-an-ML-Pipeline-Starter)

[Public W&B project](https://wandb.ai/dplantfootball-wgu/nyc_airbnb)

## Why v1 was used instead of v2, and what changed

**[clean_sample.csv:v3](https://wandb.ai/dplantfootball-wgu/nyc_airbnb/artifacts/clean_data/clean_sample.csv/v3) is the highest numbered version and carries both `latest` and `reference`.** It also has the separate `reference` tag.

![W&B version overview showing v3 with latest and reference](evidence/reference-v3.jpg)

A version number records creation order. An alias points to a particular version and can move. The reference is a trusted dataset for comparing the next delivery against a known distribution. Using a failed delivery as the reference would make that comparison unreliable.

|Version|Rows|What happened|
|---|---:|---|
|v1|46,427|The original filtered second sample passed validation.|
|v2|46,428|A later baseline replay omitted coordinate filtering. Listing 10830083 at latitude 40.49979 failed the minimum latitude of 40.5.|
|v3|46,427|Release 2.0.2 wrote a consistently quoted CSV with an audit of excluded records. All six checks passed, and the test MAE was $33.67.|

As described in Section 2, W&B reuses an existing artifact when the filename and content are identical. Restoring the filter in 2.0.1 produced the same file as v1, so the aliases returned to v1 even though v2 had a higher number. Release 2.0.2 changed the CSV serialization while preserving all validated field values and row order. It checked the incoming data against the previous reference before promoting v3. On the next delivery, compare the new sample against v3 before updating the reference.

The [version audit](audit_versions.py) downloaded the saved versions and verified that v3 equals v1 and the valid subset of v2. Both aliases resolved to the same v3 digest. [GitHub Actions job](https://github.com/dylanplant/Project-Build-an-ML-Pipeline-Starter/actions/runs/52574018598/job/162673275139) · [Log excerpt](evidence/reference-v3.txt)

## Reviewer evidence for sample2.csv

The original 1.x releases already filtered coordinates. The 2.x series replays the two stages on the same unmodified Udacity CSV. This is a new reproduction. No failure is claimed for 1.0.0.

1. [Baseline release 2.0.0](https://github.com/dylanplant/Project-Build-an-ML-Pipeline-Starter/releases/tag/2.0.0) applies price and date cleaning. [Open the failed GitHub Actions job](https://github.com/dylanplant/Project-Build-an-ML-Pipeline-Starter/actions/runs/52567346620/job/162650017302) and expand **Run released pipeline on sample2.csv**. Search for **test_proper_boundaries FAILED**. Listing 10830083 has latitude 40.49979, below 40.5, and longitude −74.24084. The test caught one outlier among 46,428 price-filtered rows before training.
2. The corrected cleaning component filters both coordinates and retains 46,427 listings. The boundary test and source data are unchanged. The [cleaning function](src/basic_cleaning/run.py) documents all six fields of its typed argparse namespace.

3. [Corrected release 2.0.1 job](https://github.com/dylanplant/Project-Build-an-ML-Pipeline-Starter/actions/runs/52567834300/job/162651736125) passed all six checks, retrained the model and achieved $33.67 test MAE. [Timestamped excerpts from both jobs](evidence/sample2-actions.txt) preserve the failing assertion and passing result.

## Original tracked results

All six data checks passed for each sample. The 18 W&B runs include four training configurations and a separate test evaluation per sample. Both validation comparisons favored 200 trees and a maximum depth of 50.

|Sample|Selected export|Validation MAE|Held-out MAE|
|---|---|---:|---:|
|1|v3|$34.18|[$33.85](https://wandb.ai/dplantfootball-wgu/nyc_airbnb/runs/yjh14duh)|
|2|v7|$32.43|[$33.67](https://wandb.ai/dplantfootball-wgu/nyc_airbnb/runs/6td82p9w)|

Release 1.0.0 included the geographic filter. Version 1.0.1 automated tracking, reference assignment, selection and testing. For 1.0.1 the first sample served as the reference during validation.

## Results from local runs
The first sample retained 19,001 of 20,000 listings. The second retained 46,427 of 48,895. Both passed six local assertions, including the distribution comparison against sample 1. The price window is $10 to $350 inclusive. Longitude is restricted to −74.25 through −73.50 and latitude to 40.5 through 41.2.

![Six panels comparing location and property characteristics](exploration.png)

Median asking prices were $137 in Manhattan and $65 in the Bronx. Entire homes had a $150 median versus $70 for private rooms. Comparing properties within the same borough and room type would help separate these effects. The sample excludes extreme prices, so these estimates are unsuitable for luxury listings. Availability cannot establish occupancy. Review dates and monthly review rates were missing for 4,123 raw rows. The model imputes missing values instead of dropping these listings.

## Selection and evaluation
The split reserves 20% for testing and 20% of the remaining rows for validation, stratified by borough with seed 42. Mean absolute error measures the typical dollar magnitude of prediction errors without regard to direction.

|Depth|Trees|Sample 1 validation MAE|
|---:|---:|---:|
|10|100|$34.43|
|10|200|$34.40|
|50|100|$34.20|
|50|200|$34.18|

The final setting achieved $33.85 on the first test split. On sample 2, validation MAE was $32.43 and test MAE was $33.67. The validation advantage over 100 trees at depth 50 was about one cent. Consider the smaller model if latency matters. The supplied samples can overlap, so the second run checks pipeline reuse and does not establish performance on future weeks.

## Reproduce locally
Install requirements-local.txt in a Python 3.12 environment. Run python verify.py, python explore.py and python local_eval.py from the project root. The local evaluation uses the training component's scikit-learn pipeline. It does not create hosted artifacts.

## Tracked release workflow

[Release history](https://github.com/dylanplant/Project-Build-an-ML-Pipeline-Starter/releases)

Run **Tracked NYC release** from GitHub Actions on the desired release tag with WANDB_API_KEY configured as an Actions secret. The job uses a shared Python environment for MLflow components. The standalone main.py entry point defaults to Conda. No key belongs in source control.

The 2.x release workflow processes sample2.csv. It checks the data against the previous reference before performing model selection. From 2.0.1 onward, after the held-out evaluation succeeds, the latest cleaned artifact becomes the reference for the next run. The workflow verifies that both aliases resolve to the same artifact.

Starter and datasets: https://github.com/udacity/Project-Build-an-ML-Pipeline-Starter

AI assistance: ChatGPT (Codex) implemented the pipeline and analysis using the Udacity starter, configured the workflows, executed validation and drafted the documentation.
