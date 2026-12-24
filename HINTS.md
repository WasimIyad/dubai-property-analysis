# Hints

Read one hint, try again, and only then open `solutions/solutions.py`.

| Ex | Hint |
|----|------|
| 1 | `pd.to_datetime` and `pd.to_numeric` both accept `errors="coerce"`. Text columns have `.str.strip()` and `.str.upper()`. |
| 2 | Combine conditions with `&`, each in parentheses. `isin` tests several values. |
| 3 | `drop_duplicates`, then `dropna(subset=[...])`, then a boolean filter. Last, `duplicated("TRANSACTION_NUMBER", keep=False)` and `~`. |
| 4 | Arrays divide element by element. |
| 5 | `np.percentile(x, [1, 99])` returns two numbers. |
| 6 | `np.select(list_of_conditions, list_of_labels, default)`. The first true condition wins. |
| 7 | Named aggregation: `groupby(...).agg(sales=("PRICE_SQM", "size"), ...)`. |
| 8 | `pivot_table(index=, columns=, values=, aggfunc=)`. |
| 9 | Make a `HALF` column with `np.where`, group by two keys, then `unstack()`. Do it once with `size()` and once with `median()`. |
| 10 | `sns.barplot(x=numbers, y=names, ax=ax)` draws horizontal bars. |
| 11 | `sns.boxplot(data=df, x=..., y=..., ax=ax)`. `showfliers=False` hides extreme points. |
| 12 | Loop over `monthly.columns` and call `ax.plot(..., label=column)`, then `ax.legend()`. |
