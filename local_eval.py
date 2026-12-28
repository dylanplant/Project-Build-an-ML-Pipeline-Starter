"""Run the same sklearn pipeline without external tracking."""
import pandas as pd
import yaml
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error as mae
from src.train_random_forest.run import get_inference_pipeline

cfg = yaml.safe_load(open("config.yaml"))
m = cfg["modeling"]
def split(d, size):
    return train_test_split(d, test_size=size, stratify=d[m["stratify_by"]], random_state=m["random_seed"])

def clean(d):
    return d[d.price.between(cfg['etl']['min_price'], cfg['etl']['max_price']) &
             d.longitude.between(-74.25,-73.50) & d.latitude.between(40.5,41.2)].copy()

if __name__ == "__main__":
    for sample in (1, 2):
        raw = pd.read_csv(f"components/get_data/data/sample{sample}.csv")
        data = clean(raw)
        print("sample",sample,len(raw),len(data),flush=True)
        dev,test=split(data,m['test_size'])
        train,val=split(dev,m['val_size'])
        winner=None
        grid=[(10,100),(10,200),(50,100),(50,200)] if sample==1 else [choice]
        for depth,n in grid:
            params=dict(m['random_forest'],max_depth=depth,n_estimators=n,random_state=42,n_jobs=3)
            pipe,_=get_inference_pipeline(params,m['max_tfidf_features'])
            pipe.fit(train.drop(columns='price'),train.price)
            pred=pipe.predict(val.drop(columns='price'))
            err=mae(val.price,pred)
            print(depth,n,'validation MAE',round(err,4),flush=True)
            if winner is None or err<best:
                best,winner,choice=err,pipe,(depth,n)
        print(choice,'test MAE',mae(test.price,winner.predict(test.drop(columns='price'))),flush=True)
