# Results

All figures are PVGIS 5.3 PVcalc answers (PVGIS-ERA5 weather, 2005-2023) for 1 kWp of
crystalline silicon panels with 14% system losses, fetched on 1 December 2026 by
`python scripts/build_site_data.py` and tabulated by `python scripts/results.py`. Raw data:
[data.json](data.json). CO2 uses the CEA grid average of 0.727 kg per kWh.

## Ten cities at the best orientation

| City | kWh per kWp a year | Year-to-year SD | Best tilt | Best month | Weakest month | Weakest / best | kg CO2 avoided per kWp |
|---|---|---|---|---|---|---|---|
| Jaipur | 1,640 | 26 | 31° | Mar | Aug | 59% | 1,192 |
| Delhi | 1,623 | 30 | 32° | Mar | Jul | 62% | 1,180 |
| Lucknow | 1,581 | 36 | 31° | Mar | Jul | 54% | 1,149 |
| Ahmedabad | 1,580 | 26 | 28° | Mar | Jul | 47% | 1,148 |
| Mumbai | 1,525 | 37 | 25° | Mar | Jul | 42% | 1,109 |
| Bengaluru | 1,519 | 43 | 17° | Mar | Jul | 61% | 1,104 |
| Pune | 1,514 | 45 | 24° | Jan | Jul | 48% | 1,100 |
| Hyderabad | 1,508 | 43 | 23° | Mar | Jul | 56% | 1,097 |
| Chennai | 1,494 | 30 | 15° | Mar | Nov | 68% | 1,086 |
| Kolkata | 1,417 | 31 | 28° | Mar | Jul | 55% | 1,030 |

- One kWp of panels makes between 1,417 kWh (Kolkata) and 1,640 kWh (Jaipur) a year at the
  best tilt, so city alone changes the yield by about 16%.
- The monsoon is the main seasonal effect: in Mumbai, July gives 42% of the March output.
  Chennai's weakest month is November, during its north-east monsoon.
- Year-to-year variation is small: one standard deviation is 26 to 45 kWh per kWp, under 3%
  of the yearly total in every city.

## What a less-than-ideal roof costs

Share of the best yearly yield, across the ten cities:

| Orientation | Lowest share of best | Median | Highest |
|---|---|---|---|
| 0° tilt, facing south | 87.5% | 92.0% | 97.6% |
| 20° tilt, facing south | 98.2% | 99.5% | 99.8% |
| 20° tilt, facing east | 85.5% | 89.2% | 94.7% |
| 20° tilt, facing west | 84.0% | 87.9% | 94.8% |
| 40° tilt, facing east | 78.9% | 81.6% | 86.9% |
| 40° tilt, facing west | 76.4% | 79.1% | 86.4% |

A flat roof keeps about 92% of the best yield and an east- or west-facing roof at 20° about
88-89%, so orientation matters less than shade, which this tool does not model.

## Checks

- The 12 monthly figures add up to the yearly figure within 1 kWh for every city (PVGIS
  rounds each month); `pytest` checks this.
- PVGIS's optimum is at least as good as every fixed orientation on the page for every city;
  `pytest` checks this too.
- Yield scales linearly with panel power in PVGIS: a 5.4 kWp Delhi system returns
  8,765 kWh, 5.4 times the 1,623 kWh of 1 kWp, which is why the page can scale stored
  per-kWp figures.

## Limits

- No shading from nearby buildings, trees or water tanks. Real rooftops often lose more to
  shade than to orientation.
- PVGIS's free-standing mount assumes air can cool the back of the panels; flush-mounted
  panels run hotter and make a little less.
- Avoided CO2 uses the grid average. Using the CEA combined margin (0.757) instead gives 4%
  more; `sunroof estimate --grid india-combined` shows it.
- The page covers ten cities and 0-40° tilts in five directions. The command line tool works
  for any location, tilt and direction PVGIS covers.
