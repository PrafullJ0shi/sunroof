# Method

## Yield

sunroof asks [PVGIS 5.3](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis_en),
the European Commission Joint Research Centre's photovoltaic model, for a grid-connected
system at the given latitude and longitude (`PVcalc` endpoint). PVGIS combines hourly
satellite and reanalysis weather (PVGIS-ERA5 for India, 2005-2023) with a model of panel
temperature, angle of incidence and spectrum, and returns the average energy for each month
and the year, plus the year-to-year standard deviation. It also accounts for the local
horizon from terrain data.

Settings sunroof sends:

| Setting | Value |
|---|---|
| Technology | crystalline silicon (PVGIS default) |
| Mounting | free-standing (open rack) |
| System losses | 14% by default (`--loss`) |
| Tilt and direction | given, or `optimalangles=1` to let PVGIS find the best pair; with a direction only, `optimalinclination=1` |

Direction uses the PVGIS convention: 0° is south, -90° east, 90° west.

## Size from roof area

```text
kWp = area (m2) x module efficiency (0.20) x share of the roof covered (0.90)
```

One square metre of 20% efficient modules produces 0.2 kW under standard test conditions
(1,000 W/m2 of sunlight), so 30 m2 of usable roof becomes 5.4 kWp. Give `--kwp` directly
when you know the system size.

## Avoided CO2

```text
CO2 avoided (kg) = yearly yield (kWh) x grid emission factor (kg CO2/kWh)
```

The default factor is 0.727 kg per kWh, the weighted average emission rate of the Indian grid
for FY 2023-24 including renewables, from the Central Electricity Authority's
[CO2 Baseline Database for the Indian Power Sector](https://cea.nic.in/cdm-co2-baseline-database/),
version 20.0 (December 2024), Table S. `--grid india-combined` uses the combined margin
(0.757) from the same table, which some carbon accounting methods prefer, and `--grid 0.5`
accepts any number for another country.

## Matching household use

`--use` takes monthly consumption in kWh. sunroof compares yearly totals (as under net
metering) and reports the share covered and the system size whose yearly yield equals the
yearly use:

```text
kWp needed = 12 x monthly use / yearly yield per kWp
```

## Caching

Each PVGIS answer is stored in `.sunroof-cache/` under a hash of the request URL, so repeat
runs and the tests work offline. PVGIS limits clients to 30 calls per second; the tool makes
one call per estimate and 26 for `orient`.
