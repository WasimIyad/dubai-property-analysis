# Dubai Property Market Analysis (2026)

Which areas of Dubai are dearest, what does buying off-plan really cost, and can you trust a headline like
"prices in this area rose 13%"? This project answers those questions with 211,401 Dubai Land Department (DLD)
records from 2026, using pandas, NumPy, Matplotlib and Seaborn.

It is also the first step towards the **VIEHOUSE Apartment Investment Predictor** ([why it matters](#how-this-connects-to-viehouse)).

## Findings

Based on 117,432 flat sales left after cleaning. Prices are medians in AED per square metre.

### 1. Much of an area's "price change" comes from what was sold

Flats in DAMAC Hills look 13% dearer in the second half of the year. Compare the same projects and sale types,
and the typical change is **-5%**. Al Yelayiss 2 looks 15% cheaper, but its matched projects barely moved.
Across the 44 areas with enough matched projects, the typical change shrinks from 4.0% to 2.4%.

![Area price change versus matched projects](reports/figures/growth_check.png)

### 2. Prices were flat to slightly down

Of 688 matched projects, 34% had a higher median in July to December than in January to June.
The typical change was -2.3%.

### 3. Off-plan flats cost more than ready ones, even in the same area

The median is 18,922 for off-plan and 15,143 for ready flats. In the 35 areas with at least 100 sales of each,
off-plan was dearer in 33, typically by 30%. Off-plan homes are new and ready ones can be decades old,
so this is not a like-for-like premium.

![Monthly prices, off-plan and ready](reports/figures/monthly_prices.png)

### 4. The three dearest areas cost over twice the citywide median

Marsa Dubai leads at about 40,200, followed by Business Park and Palm Jabal Ali at about 38,000. The citywide median is 18,299.

![Dearest areas for flats](reports/figures/top_areas.png)

## How this connects to VIEHOUSE

VIEHOUSE is my startup. One of its planned products is an **Apartment Investment Predictor**, which will help
buyers judge whether a specific apartment is a good investment. This repository covers its first stage:
getting real transaction data, cleaning it and learning how it behaves.

| What the analysis showed | What it means for the predictor |
|---|---|
| Area medians move when the mix of sales changes | Compare within a project; never use raw area growth as a price trend |
| Off-plan and ready flats are priced differently | Sale status must be an input |
| Prices vary widely by area | Location must be an input, with a minimum number of sales behind each estimate |
| Some recorded prices are clearly not market prices | Filter outliers before training |

**Next steps:** add earlier years for real trends, add rents to estimate yield, then train a first model of price per sqm.

## Run it

```powershell
pip install -r requirements.txt
```

Get the data:

1. Open the [DLD open data page](https://dubailand.gov.ae/en/open-data/real-estate-data/) and choose **Transactions**.
2. Pick the dates, complete the CAPTCHA, search and download the CSV.
3. Put the file in `data/raw/`.

The page serves the current year and points to [Data Dubai](https://data.dubai) for earlier ones.
The raw file is not included here. Without one, the code runs on **synthetic data** whose results mean nothing.

Recreate the figures and the numbers above:

```powershell
python -m src.report
```

Work through the notebooks:

```powershell
jupyter notebook notebooks
```

## What's inside

| Path | What it holds |
|------|---------------|
| `notebooks/` | Practice exercises: cleaning, NumPy features, analysis, charts |
| `src/report.py` | The analysis behind the findings |
| `src/data.py`, `src/checks.py` | Data loading and automatic answer checking |
| `solutions/`, `HINTS.md` | Reference answers and hints |
| `reports/figures/` | The charts above |

## How the data was cleaned

- Kept sales of flats and villas. `USAGE_EN` is empty in the export, so homes are identified by `PROP_SB_TYPE_EN`.
- Merged six areas spelled two ways, such as `BUSINESS BAY` and `Business Bay`.
- Removed 24 sales that cover two homes and repeat the full price on both rows.
- Removed the lowest and highest 1% of prices per sqm.

## Limits

- One year shows movement within 2026, not a long-term trend. December stops at the 24th.
- "Matched" compares the same project and sale type with at least 10 sales in each half. Unit size, floor and view still differ.
- Registration can lag the date a deal was agreed, especially off-plan.
- This is a study project, not investment advice.

Source: Dubai Land Department open data, downloaded 24 December 2026.
The exercises, checks and report script were built with the help of Claude Code.
