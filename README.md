# Aqar Terminal

Free market intelligence for Saudi real estate: sales and prices for 18 cities, rents, land, building costs, a district map, comparable sales, valuation, project profitability and investment memos.

**Live site:** https://anas-khan-hub.github.io/RealEstate/

## What's in this folder
| Path | What it is |
|---|---|
| `index.html` | The whole website (one page) |
| `data3.json`, `geo.json` | Market data and district map shapes used by the site |
| `pipeline/` | Python scripts that rebuild the data from public sources |
| `.github/workflows/check-data.yml` | Monthly robot that checks for new data |

## How the data stays fresh
On the 5th of each month GitHub runs **Check for new data**. It downloads the latest public Ministry of Justice and REGA files, rebuilds the data, and:
- if nothing new was published, it stops quietly;
- if new files appeared, it opens an **Issue** in this repository and keeps the rebuilt data with the run. Ask Claude to move the site to the new quarter, check it, and publish.

You can run it any time: **Actions → Check for new data → Run workflow**.

To rebuild the data on a computer: `pip install pandas` then `bash pipeline/build.sh preview`.

## Data sources and licences
- Ministry of Justice sales and REGA indicators, via the open collection [civillizard/Saudi-Real-Estate-Data](https://github.com/civillizard/Saudi-Real-Estate-Data). See that repository for terms.
- District names and boundaries: [homaily/Saudi-Arabia-Regions-Cities-and-Districts](https://github.com/homaily/Saudi-Arabia-Regions-Cities-and-Districts) (GPL-2.0).
- GASTAT, SAMA, Tadawul announcements and published broker research, linked under each figure on the site.

Information only, not investment, legal or tax advice. Verify against primary sources before relying on any figure.
