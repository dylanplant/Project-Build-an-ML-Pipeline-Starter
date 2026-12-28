"""Exercise every data assertion locally using sample 1 as the reference."""
from local_eval import clean, pd, cfg
from src.data_check import test_data as checks

for number in (1, 2):
    data = clean(pd.read_csv(f"components/get_data/data/sample{number}.csv"))
    if number == 1:
        ref = data
    checks.test_column_names(data)
    checks.test_neighborhood_names(data)
    checks.test_proper_boundaries(data)
    checks.test_row_count(data)
    checks.test_price_range(data,cfg["etl"]["min_price"],cfg["etl"]["max_price"])
    checks.test_similar_neigh_distrib(data,ref,cfg["data_check"]["kl_threshold"])
    print(f"Sample {number}: all six checks passed for {len(data):,} rows.")
