"""Fetch PVGIS yields per kWp for every preset city, tilt and direction, for the web page.

python scripts/build_site_data.py  ->  docs/data.json  (about 260 PVGIS requests, cached)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sunroof.estimate import GRID_FACTORS, from_pvgis  # noqa: E402
from sunroof.places import CITIES, FACING  # noqa: E402
from sunroof.pvgis import System, fetch  # noqa: E402

TILTS = [0, 10, 20, 30, 40]
FACES = ["east", "south-east", "south", "south-west", "west"]
cache = Path(".sunroof-cache")
out = {"source": "PVGIS 5.3 PVcalc, crystalline silicon, free-standing, 14% system losses",
       "grid": GRID_FACTORS, "tilts": TILTS, "faces": FACES, "cities": {}}
for name, (lat, lon) in CITIES.items():
    best = from_pvgis(fetch(System(lat, lon), cache))
    c = {"lat": lat, "lon": lon, "weather": f"{best.radiation_db} {best.years}",
         "best": {"tilt": best.tilt, "azimuth": best.azimuth, "monthly": best.monthly_kwh,
                  "annual": best.annual_kwh, "sd": best.annual_sd_kwh},
         "grid": {}}
    for t in TILTS:
        for f in FACES:
            e = from_pvgis(fetch(System(lat, lon, 1.0, t, FACING[f]), cache))
            c["grid"][f"{t}|{f}"] = {"monthly": e.monthly_kwh, "annual": e.annual_kwh, "sd": e.annual_sd_kwh}
    out["cities"][name] = c
    print(f"{name:10s} best {best.annual_kwh:7.1f} kWh/kWp  tilt {best.tilt:g} az {best.azimuth:g}")
Path("docs/data.json").write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8")
