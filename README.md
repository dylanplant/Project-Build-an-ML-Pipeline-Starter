# NYC short-term rentals | Nightly price estimation
 
[GitHub repository](https://github.com/dylanplant/Project-Build-an-ML-Pipeline-Starter)

[Public W&B project](https://wandb.ai/dplantfootball-wgu/nyc_airbnb) · [Verified MLflow run on release 1.0.1](https://github.com/dylanplant/Project-Build-an-ML-Pipeline-Starter/actions/runs/52368420810/attempts/2)

## Tracked results

All six data checks passed for each sample. The 18 W&B runs include four training configurations and a separate test evaluation per sample. Both validation comparisons favored 200 trees and a maximum depth of 50.

|Sample|Selected export|Validation MAE|Held-out MAE|
|---|---|---:|---:|
|1|v3|$34.18|[$33.85](https://wandb.ai/dplantfootball-wgu/nyc_airbnb/runs/yjh14duh)|
|2|v7|$32.43|[$33.67](https://wandb.ai/dplantfootball-wgu/nyc_airbnb/runs/6td82p9w)|

Release 1.0.0 included the geographic filter. Version 1.0.1 automated tracking, reference assignment, selection and testing. The first cleaned sample is the reference and the second sample's winning export carries the prod alias.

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

The workflow logs the raw and cleaned artifacts to nyc_airbnb. It assigns the reference alias only on the first sample, validates each sample, trains four candidates and assigns prod using the lowest validation MAE before testing. The second sample refreshes the model while retaining the initial reference distribution. Hosted metrics should be checked separately from the local results above.

Starter and datasets: https://github.com/udacity/Project-Build-an-ML-Pipeline-Starter

AI assistance: ChatGPT (Codex) implemented the pipeline and analysis using the Udacity starter, configured the workflows, executed validation and drafted the documentation.
