# NYC short-term rentals | Nightly price estimation
 
[GitHub repository](https://github.com/dylanplant/Project-Build-an-ML-Pipeline-Starter)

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

## Tracked workflow still required
Use the supplied environment.yml with Conda and log in to W&B. Run the initial stages using the starter project's MLflow entry point.

    mlflow run . -P steps=download,basic_cleaning

Assign reference to the initial clean_sample.csv artifact. Then run

    mlflow run . -P steps=data_check,data_split
    mlflow run . -P steps=train_random_forest -P hydra_options="modeling.random_forest.max_depth=10,50 modeling.random_forest.n_estimators=100,200 -m"

Compare validation MAE in W&B, assign prod to the winning random_forest_export and run

    mlflow run . -P steps=test_regression_model

This working copy already contains the final coordinate filter. The required GitHub release history and hosted runs have not been created. Follow the course release sequence using the initial cleaning version before introducing that filter in the update. Verify the release against sample2.csv. Include the actual public nyc_airbnb and repository links here and in the submission details.

Starter and datasets: https://github.com/udacity/Project-Build-an-ML-Pipeline-Starter
