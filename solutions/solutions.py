"""Reference solutions. SPOILERS: try the exercise and HINTS.md first."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


# 01 Cleaning (pandas)
def ex1(df):
    out = df.copy()
    out["INSTANCE_DATE"] = pd.to_datetime(out["INSTANCE_DATE"], errors="coerce")
    for col in ["TRANS_VALUE", "ACTUAL_AREA"]:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    out["AREA_EN"] = out["AREA_EN"].str.strip().str.upper()
    return out


def ex2(df):
    mask = (df["GROUP_EN"] == "Sales") & df["PROP_SB_TYPE_EN"].isin(["Flat", "Villa"])
    return df[mask].copy()


def ex3(df):
    out = df.drop_duplicates().dropna(subset=["INSTANCE_DATE", "TRANS_VALUE", "ACTUAL_AREA"])
    out = out[(out["TRANS_VALUE"] > 0) & (out["ACTUAL_AREA"] > 0)]
    # keep=False marks every row of a repeated transaction, not just the later ones.
    return out[~out.duplicated("TRANSACTION_NUMBER", keep=False)].copy()


# 02 Features (NumPy)
def ex4(value, area):
    return value / area


def ex5(x):
    low, high = np.percentile(x, [1, 99])
    return (x >= low) & (x <= high)


def ex6(area):
    return np.select([area < 60, area < 120], ["small", "medium"], "large")


# 03 Analysis (pandas)
def ex7(df):
    out = df.groupby("AREA_EN").agg(
        sales=("PRICE_SQM", "size"),
        median_price_sqm=("PRICE_SQM", "median"),
        total_value=("TRANS_VALUE", "sum"),
    )
    return out[out["sales"] >= 100].sort_values("median_price_sqm", ascending=False)


def ex8(df):
    return df.pivot_table(index="MONTH", columns="IS_OFFPLAN_EN", values="PRICE_SQM", aggfunc="median")


def ex9(df):
    flats = df[df["PROP_SB_TYPE_EN"] == "Flat"].copy()
    flats["HALF"] = np.where(flats["MONTH"] <= 6, "H1", "H2")
    prices = flats.groupby(["AREA_EN", "HALF"])["PRICE_SQM"]
    enough = (prices.size().unstack(fill_value=0) >= 100).all(axis=1)
    out = prices.median().unstack()[enough].copy()
    out["growth_pct"] = (out["H2"] / out["H1"] - 1) * 100
    return out.sort_values("growth_pct", ascending=False)


# 04 Charts (Matplotlib and Seaborn)
def ex10(summary):
    fig, ax = plt.subplots(figsize=(9, 5))
    top = summary.nlargest(10, "median_price_sqm")
    sns.barplot(x=top["median_price_sqm"], y=top.index, ax=ax)
    ax.set(title="Top areas by median price", xlabel="AED per sqm", ylabel="")
    return ax


def ex11(df):
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.boxplot(data=df, x="IS_OFFPLAN_EN", y="PRICE_SQM", showfliers=False, ax=ax)
    ax.set(title="Off-plan versus ready", xlabel="", ylabel="AED per sqm")
    return ax


def ex12(monthly):
    fig, ax = plt.subplots(figsize=(9, 5))
    for column in monthly.columns:
        ax.plot(monthly.index, monthly[column], marker="o", label=column)
    ax.set(title="Median price by month", xlabel="Month", ylabel="AED per sqm")
    ax.legend()
    return ax
