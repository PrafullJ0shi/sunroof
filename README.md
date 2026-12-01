<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.png">
    <img alt="sunroof: rooftop solar yield and avoided grid CO2, month by month" src="docs/assets/banner-light.png" width="100%">
  </picture>
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-B5651D"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-B5651D">
  <img alt="Tests: 14 passed" src="https://img.shields.io/badge/pytest-14%20passed-B5651D">
  <img alt="Dependencies: none" src="https://img.shields.io/badge/dependencies-none-B5651D">
  <a href="https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis_en"><img alt="Data: PVGIS 5.3" src="https://img.shields.io/badge/data-PVGIS%205.3-B5651D"></a>
</p>

# sunroof: a rooftop solar panel calculator for monthly energy yield and CO2 savings, using PVGIS data

**sunroof** tells a household or a school how much electricity solar panels on their roof
would make each month, how much that varies from year to year, how much grid CO2 it avoids,
and what a flat or east-facing roof costs against the ideal. Yield figures come from PVGIS
5.3, the European Commission's photovoltaic model with 19 years of weather data; the grid
emission factor comes from India's Central Electricity Authority.

**Try it:** [prafullj0shi.github.io/sunroof](https://prafullj0shi.github.io/sunroof/) (ten
Indian cities) or the command line tool below (any location).

| Delhi, 30 m² of roof, best orientation | Mumbai, facing west at 10°, dark mode |
|---|---|
| ![Delhi: 8,765 kWh a year, monthly bars, 6,372 kg CO2 avoided](docs/assets/demo-delhi.png) | ![Mumbai west-facing: 7,567 kWh a year, 92% of the best orientation](docs/assets/demo-mumbai-west.png) |

## Why

Rooftop solar is one of the largest climate actions a household can take, but the first
question, "how much would my roof make?", usually gets answered by a seller. sunroof answers
it from public data, shows the monsoon dip month by month instead of one yearly number, and
says plainly what it does not model (shade, prices).

## Status

Version 0.1.0. From PVGIS on 1 December 2026 ([full results](docs/RESULTS.md)):

- 1 kWp of panels at the best tilt makes 1,417 kWh a year in Kolkata and 1,640 kWh in
  Jaipur, avoiding 1,030 to 1,192 kg of grid CO2.
- July (the monsoon) is the weakest month in eight of the ten cities; in Mumbai it gives 42%
  of March's output.
- A flat roof keeps a median 92% of the best yield, and a roof facing east or west at 20°
  keeps 88-89%.
- Shade is not modelled, and the web page covers ten cities; the command line covers
  anywhere PVGIS does.

## Install

Python 3.10 or newer, no other packages. On Windows (PowerShell):

```powershell
git clone https://github.com/PrafullJ0shi/sunroof
cd sunroof
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

On macOS or Linux, use `python3 -m venv .venv` and `source .venv/bin/activate` instead.

## Quick start

```powershell
sunroof estimate --city delhi --area 30 --use 250
```

```text
Location     28.61, 77.21  (delhi)
System       5.40 kWp (30 m2 of roof x 20% module efficiency x 90% coverage), tilt 32 deg, azimuth -3 deg, losses 14%
Weather      PVGIS 5.3, PVGIS-ERA5 2005-2023

  Jan      789 kWh  ##########################
  ...
  Jul      535 kWh  #################
  ...
Per year     8,765 kWh  (+/- 160 kWh year to year), 1,623 kWh per kWp
Best month   Mar; weakest Jul
Grid CO2     6,372 kg avoided per year at 0.727 kg CO2/kWh
Your use     250 kWh a month (3,000 a year): these panels match 100% of it over a year
             About 1.8 kWp at this orientation would match it
```

More:

```powershell
sunroof estimate --lat 19.08 --lon 72.88 --kwp 3 --facing west --tilt 15
sunroof estimate --city chennai --kwp 2 --grid india-combined --json
sunroof orient --city chennai     # 25 tilt/direction pairs as a share of the best
```

The first run of a location calls the PVGIS API; answers are cached in `.sunroof-cache/`.

## How it works

sunroof sends the location, panel power, tilt, direction and losses to the PVGIS `PVcalc`
API and reads back average monthly energy, the yearly total and its standard deviation.
Roof area becomes panel power at 0.18 kWp per m². Avoided CO2 is yield times the CEA grid
factor (0.727 kg per kWh, FY 2023-24). Details: [docs/METHOD.md](docs/METHOD.md).

The web page cannot call PVGIS directly (it does not allow requests from other websites), so
`scripts/build_site_data.py` stores per-kWp answers for ten cities, five tilts and five
directions in `docs/data.json`, and the page scales them by system size.

```mermaid
flowchart LR
  I["location, roof area,<br/>tilt, direction"] --> A["PVGIS 5.3 PVcalc API"]
  A --> Y["monthly kWh,<br/>yearly total and spread"]
  Y --> C["x 0.727 kg CO2/kWh<br/>(CEA grid factor)"]
  A -.->|"pre-computed for 10 cities"| W["docs/data.json<br/>web page"]
```

## Tests

```powershell
pytest                              # 14 tests, offline (a recorded PVGIS answer)
python scripts/build_site_data.py   # refresh docs/data.json (about 260 PVGIS calls)
python scripts/results.py           # the tables in docs/RESULTS.md
```

Result on 1 December 2026: 14 passed, 0 failed (offline, with a recorded PVGIS answer).

## Project layout

```text
src/sunroof/pvgis.py        PVGIS request building, fetching and caching
src/sunroof/estimate.py     yield, CO2, sizing from roof area and household use
src/sunroof/cli.py          the sunroof command
src/sunroof/places.py       ten city presets and compass directions
docs/                       web page (GitHub Pages), data.json, method, results, roadmap
scripts/                    site data builder, results tables, local server
tests/                      pytest suite and a recorded PVGIS answer
```

## Documentation

[Method](docs/METHOD.md) · [Results](docs/RESULTS.md) · [Roadmap](docs/ROADMAP.md) ·
[Changelog](CHANGELOG.md) · [Design notes](DESIGN.md)

## Roadmap

- Shade, from a user-entered horizon profile that PVGIS accepts as `userhorizon`.
- Payback time from a user-entered system cost and tariff, with no built-in prices.
- Any location on the web page through a small proxy.

Full list: [docs/ROADMAP.md](docs/ROADMAP.md).

## Limits

- Shade is not modelled, so a shaded roof will make less than shown.
- The web page covers ten Indian cities; the command line covers anywhere PVGIS does.
- The CO2 figure uses one national average grid factor (FY 2023-24), not the hour-by-hour grid mix.

## Credits

Solar data: PVGIS © European Union, 2001-2026 (reproduction authorised, source acknowledged).
Grid factor: Central Electricity Authority, CO2 Baseline Database for the Indian Power
Sector, version 20.0. Fonts: Young Serif and IBM Plex Sans (SIL Open Font License). This
project was built with AI-assisted coding. Every number in it comes from a script in this
repository and can be re-run.

## Licence

MIT. See [LICENSE](LICENSE).
