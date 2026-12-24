# Miami business map

**Where is each type of business in Miami-Dade, and where are the businesses with no website?**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="reports/figures/map-dark.png">
  <img src="reports/figures/map-light.png" width="600" alt="Hexagon map of Miami-Dade County. Darker cells have more businesses. Most are between Miami, Hialeah, Doral, Coral Gables and Miami Beach.">
</picture>

**[Open the live dashboard](https://bot-tesla369.github.io/miami-business-map/)** · [Read the notebook](notebooks/01_miami_business_map.ipynb)

## Key results

- **39.7%** of 71,006 businesses have no website in the source data (28,221).
- **Beauty salons and spas** have the highest share of all types: **51.7%** (95% interval 50.7% to 52.7%). In Hialeah it is 69.2%.
- **Restaurants in Miami** are the largest single group for a web agency: **2,531** with no website.

For web agencies, suppliers and anyone who wants to open or sell to local businesses.

## How it works

```mermaid
flowchart LR
  A[Overture Maps and county data] --> B[(Private database)]
  B -->|SQL totals, small groups hidden| C[data/processed]
  C --> D[Notebook and figures]
  C --> E[Dashboard]
```

## Method

- **Data:** a private database built from Overture Maps Places. County data was used to check records and to draw city borders.
- **Cleaning:** 241,257 rows in, then only selected kinds of business, closed and low-confidence records removed, duplicates merged.
- **SQL:** totals by type, by city and by hexagon about 1 km wide ([sql/totals.sql](sql/totals.sql)).
- **Privacy:** only totals are published. Groups with fewer than 5 businesses are hidden.
- **Statistics:** Wilson 95% intervals, chi-square test, Cramér's V, and a check without chains.

<details>
<summary>More results</summary>

- Cities with 200 businesses or more: the highest shares are Opa-locka (51.7%), Hialeah Gardens (50.1%) and Hialeah (49.7%).
- Type and place are linked to having no website, but the link is weak (Cramér's V 0.15 and 0.10).
- Only 9.3% of chain businesses have no website. Without chains the share is 43.6% (in the 12 types where the split can be shown).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="reports/figures/opportunity-dark.png">
  <img src="reports/figures/opportunity-light.png" width="700" alt="Bar chart of the type and city pairs with the most businesses with no website. Restaurants in Miami are first.">
</picture>

</details>

## Limits

- "No website" means no website was found in the source record. The business can still have one.
- Only selected kinds of business are included, so this is not every business in the county.
- One snapshot (December 2026). Closed businesses and duplicates can remain.
- The results show links, not causes.

## How to run

```bash
pip install -r requirements.txt
jupyter notebook notebooks/01_miami_business_map.ipynb
python3 src/build_dashboard.py   # rebuilds docs/index.html and docs/hero.json
```

<details>
<summary>Other scripts</summary>

- `DATALOOM_DB=path/to/master.db python3 src/build_totals.py` rebuilds the totals. It needs the private database, which is not in this repository.
- `python3 src/screenshots.py` saves the dashboard previews. It needs `pillow`, `playwright` and `playwright install chromium`.

</details>

## Data source and license

- [Overture Maps Foundation](https://docs.overturemaps.org/guides/places/): CDLA-Permissive-2.0. It includes Foursquare data under Apache-2.0.
- Miami-Dade County open data (business tax registry and city borders).

The MIT license covers the code only. The data keeps the license of its source.

## Authors

**Daniel Venancio Romero** ([@Bot-tesla369](https://github.com/Bot-tesla369)): author. Directed the project and reviews the result. **Claude** (Anthropic, through Claude Code): AI assistant. Wrote code and documentation and checked the results.
