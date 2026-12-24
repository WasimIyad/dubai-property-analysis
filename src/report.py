"""Recreate the README figures and print the numbers behind the findings.

Run from the project folder:  python -m src.report
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.checks import prepared
from src.data import ROOT

BLUE, ORANGE, GREY, INK = "#2a78d6", "#eb6834", "#b9b8b3", "#3d3d3a"
FIGURES = ROOT / "reports" / "figures"


def half_growth(flats, keys, min_sales):
    """Percentage change in median price per sqm from January-June to July-December."""
    prices = flats.groupby(keys + ["HALF"])["PRICE_SQM"]
    enough = (prices.size().unstack(fill_value=0) >= min_sales).all(axis=1)
    medians = prices.median().unstack()[enough]
    return (medians["H2"] / medians["H1"] - 1) * 100


def new_chart(title, height=4.6):
    fig, ax = plt.subplots(figsize=(8.5, height))
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INK, pad=12)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(colors=INK, length=0)
    ax.set_axisbelow(True)
    return fig, ax


def save(fig, name):
    fig.savefig(FIGURES / name, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    df = prepared("features")
    flats = df[df["PROP_SB_TYPE_EN"] == "Flat"].copy()
    flats["HALF"] = np.where(flats["MONTH"] <= 6, "H1", "H2")
    print(f"Home sales analysed: {len(df):,}, of which flats: {len(flats):,}")

    # 1. Dearest areas, flats only
    areas = flats.groupby("AREA_EN")["PRICE_SQM"].agg(["size", "median"])
    top = areas[areas["size"] >= 100].nlargest(10, "median").iloc[::-1]
    print("\nDearest areas (flats)\n", top.iloc[::-1].round(0))
    fig, ax = new_chart("Dearest areas for flats, 2026")
    ax.barh(top.index.str.title(), top["median"], color=BLUE, height=0.65)
    for y, value in enumerate(top["median"]):
        ax.text(value + 400, y, f"{value:,.0f}", va="center", fontsize=9, color=INK)
    ax.set_xlabel("Median AED per sqm")
    ax.xaxis.set_major_formatter("{x:,.0f}")
    save(fig, "top_areas.png")

    # 2. Off-plan versus ready
    status = flats.groupby("IS_OFFPLAN_EN")["PRICE_SQM"].agg(["size", "median"])
    print("\nOff-plan versus ready (flats)\n", status.round(0))
    both = flats.groupby(["AREA_EN", "IS_OFFPLAN_EN"])["PRICE_SQM"].agg(["size", "median"]).unstack()
    both = both[(both["size"] >= 100).all(axis=1)]["median"]
    premium = (both["Off-Plan"] / both["Ready"] - 1) * 100
    print(f"Within the same area: off-plan dearer in {(premium > 0).sum()} of {len(premium)}, "
          f"median premium {premium.median():.1f}%")

    monthly = flats.pivot_table(index="MONTH", columns="IS_OFFPLAN_EN", values="PRICE_SQM", aggfunc="median")
    print("\nMonthly medians (flats)\n", monthly.round(0))
    fig, ax = new_chart("Off-plan flats cost more per sqm all year")
    for column, color in {"Off-Plan": ORANGE, "Ready": BLUE}.items():
        ax.plot(monthly.index, monthly[column], color=color, linewidth=2, marker="o", markersize=5)
        ax.text(12.2, monthly[column].iloc[-1], column, color=INK, va="center", fontsize=10)
    ax.set_ylim(0)
    ax.set_xticks(range(1, 13), list("JFMAMJJASOND"))
    ax.set_ylabel("Median AED per sqm")
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.grid(axis="y", color="#e8e7e3")
    save(fig, "monthly_prices.png")

    # 3. Area growth, then the same comparison within a project and sale type
    growth = half_growth(flats, ["AREA_EN"], 100)
    print(f"\nAreas compared: {len(growth)}, rising: {(growth > 0).sum()}, median change {growth.median():.1f}%")
    matched = half_growth(flats, ["AREA_EN", "PROJECT_EN", "IS_OFFPLAN_EN"], 10)
    print(f"Matched projects: {len(matched)}, median change {matched.median():.1f}%, "
          f"rising {(matched > 0).mean() * 100:.0f}%")
    compare = pd.DataFrame({
        "area": growth,
        "matched": matched.groupby("AREA_EN").median(),
        "projects": matched.groupby("AREA_EN").size(),
    }).dropna()
    compare = compare[compare["projects"] >= 5]
    print(f"Areas with 5+ matched projects: {len(compare)}; typical size of change "
          f"{compare['area'].abs().median():.1f}% by area, {compare['matched'].abs().median():.1f}% matched")
    ordered = compare.sort_values("area")
    shown = pd.concat([ordered.head(5), ordered.tail(5)])
    print(shown.round(1))

    fig, ax = new_chart("Big area swings shrink when the same projects are compared", 5)
    y = np.arange(len(shown))
    ax.hlines(y, shown["area"], shown["matched"], color=GREY, linewidth=2, zorder=1)
    ax.scatter(shown["area"], y, color=ORANGE, s=55, label="All flats in the area", zorder=2)
    ax.scatter(shown["matched"], y, color=BLUE, s=55, label="Same project and sale type", zorder=2)
    ax.axvline(0, color=INK, linewidth=0.8)
    ax.set_yticks(y, shown.index.str.title())
    ax.set_xlabel("Change in median AED per sqm, Jan-Jun to Jul-Dec 2026 (%)")
    ax.grid(axis="x", color="#e8e7e3")
    ax.legend(frameon=False, loc="lower right")
    save(fig, "growth_check.png")


if __name__ == "__main__":
    main()
