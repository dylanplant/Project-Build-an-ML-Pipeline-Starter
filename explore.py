"""Reproduce the six panels from Udacity's first NYC sample."""
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
from local_eval import clean

raw = pd.read_csv("components/get_data/data/sample1.csv")
d = clean(raw)
print(raw.shape, d.shape, raw.isna().sum().to_dict())
plt.rcParams.update({"font.size":11,"axes.spines.top":False,
                     "axes.spines.right":False,"text.color":"#153349"})
fig, axes = plt.subplots(3,2,figsize=(15,15))
fig.subplots_adjust(left=.14,right=.96,top=.88,bottom=.08,hspace=.58,wspace=.49)
fig.text(.045,.95,"NYC  /  What shapes the nightly asking price?",size=26,weight="bold")
fig.text(.045,.916,f"{len(d):,} listings within NYC bounds at $10–$350 per night   •   Udacity sample 1   •   Prices in USD",size=13)
a,b,c,e,f,g=axes.flat
for ax,title in zip(axes.flat,["Median price by borough","Median price by room type",
                               "Geographic distribution of prices","Nightly price distribution",
                               "Median price by annual availability","Highest-priced neighborhoods¹"]):
    ax.set_title(title,loc="left",pad=14,weight="bold")
def bars(ax,series):
    series=series.sort_values()
    print(series)
    rect=ax.barh(series.index.astype(str),series,color="#117e80",height=.62)
    ax.bar_label(rect,fmt="$%.0f",padding=6)
    ax.set_xlim(0,series.max()*1.24)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
bars(a,d.groupby("neighbourhood_group").price.median())
bars(b,d.groupby("room_type").price.median())
mesh=c.hexbin(d.longitude,d.latitude,C=d.price,gridsize=50,cmap="viridis")
fig.colorbar(mesh,ax=c,label="Mean USD per night")
c.set(xlabel="Longitude",ylabel="Latitude")
e.hist(d.price,bins=34,color="#225680",edgecolor="white")
e.set(xlabel="Nightly price (USD)",ylabel="Listings")
bins=pd.cut(d.availability_365,[-1,0,90,180,270,365],labels=["0","1–90","91–180","181–270","271–365"])
s=d.groupby(bins,observed=True).price.median()
f.bar(s.index.astype(str),s,color="#225680")
f.set(xlabel="Available days",ylabel="Median USD per night")
n=d.groupby("neighbourhood").price.agg(["median","size"])
bars(g,n[n["size"]>=100]["median"].nlargest(6))
fig.text(.045,.025,"¹ At least 100 retained listings per neighborhood. Asking prices do not measure booked revenue or occupancy.",size=11)
fig.savefig("exploration.png",dpi=150)
