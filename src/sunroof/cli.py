"""Command line interface: `sunroof estimate`, `sunroof orient`."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .estimate import (DEFAULT_COVERAGE, DEFAULT_EFFICIENCY, GRID_FACTORS, MONTHS, bill_share,
                       from_pvgis, kwp_from_area, kwp_for_use)
from .places import CITIES, FACING
from .pvgis import System, fetch

DEFAULT_CACHE = Path(".sunroof-cache")


def _location(a) -> tuple[float, float]:
    if a.city:
        key = a.city.lower()
        if key not in CITIES:
            raise SystemExit(f"unknown city {a.city!r}; known: {', '.join(sorted(CITIES))}, or use --lat/--lon")
        return CITIES[key]
    if a.lat is None or a.lon is None:
        raise SystemExit("give --city, or both --lat and --lon")
    return a.lat, a.lon


def _grid(value: str) -> float:
    if value in GRID_FACTORS:
        return GRID_FACTORS[value]
    try:
        v = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"use {', '.join(GRID_FACTORS)} or a number in kg CO2/kWh")
    if not 0 <= v <= 2:
        raise argparse.ArgumentTypeError("grid factor should be between 0 and 2 kg CO2/kWh")
    return v


def _azimuth(a):
    if a.facing:
        return FACING[a.facing]
    return a.azimuth


def bar(value: float, top: float, width: int = 28) -> str:
    n = 0 if top <= 0 else round(width * value / top)
    return "#" * n


def cmd_estimate(a) -> int:
    lat, lon = _location(a)
    kwp = a.kwp if a.kwp else kwp_from_area(a.area)
    sysm = System(lat, lon, kwp, a.tilt, _azimuth(a), a.loss)
    est = from_pvgis(fetch(sysm, None if a.no_cache else a.cache), a.grid)
    if a.json:
        d = est.as_dict()
        if a.use:
            d["share_of_use"] = round(bill_share(est.annual_kwh, a.use), 3)
            d["kwp_to_match_use"] = round(kwp_for_use(a.use, est.kwh_per_kwp), 2)
        print(json.dumps(d, indent=2))
        return 0
    print(f"Location     {lat:.2f}, {lon:.2f}" + (f"  ({a.city})" if a.city else ""))
    src = f"{a.area:g} m2 of roof x {DEFAULT_EFFICIENCY:.0%} module efficiency x {DEFAULT_COVERAGE:.0%} coverage" if a.area and not a.kwp else "given"
    print(f"System       {kwp:.2f} kWp ({src}), tilt {est.tilt:g} deg, azimuth {est.azimuth:g} deg, losses {est.loss:g}%")
    print(f"Weather      PVGIS 5.3, {est.radiation_db} {est.years}")
    print()
    top = max(est.monthly_kwh)
    for m, v in zip(MONTHS, est.monthly_kwh):
        print(f"  {m}  {v:7.0f} kWh  {bar(v, top)}")
    print()
    print(f"Per year     {est.annual_kwh:,.0f} kWh  (+/- {est.annual_sd_kwh:,.0f} kWh year to year), {est.kwh_per_kwp:,.0f} kWh per kWp")
    print(f"Best month   {est.best_month}; weakest {est.worst_month}")
    print(f"Grid CO2     {est.co2_kg:,.0f} kg avoided per year at {est.grid_factor} kg CO2/kWh")
    if a.use:
        share = bill_share(est.annual_kwh, a.use)
        print(f"Your use     {a.use:g} kWh a month ({12 * a.use:,.0f} a year): these panels match {share:.0%} of it over a year")
        print(f"             About {kwp_for_use(a.use, est.kwh_per_kwp):.1f} kWp at this orientation would match it")
    return 0


def cmd_orient(a) -> int:
    lat, lon = _location(a)
    cache = None if a.no_cache else a.cache
    best = from_pvgis(fetch(System(lat, lon, 1.0, None, None, a.loss), cache))
    faces = ["east", "south-east", "south", "south-west", "west"]
    tilts = [0, 10, 20, 30, 40]
    print(f"Yield as a share of the best orientation (tilt {best.tilt:g} deg, azimuth {best.azimuth:g} deg, "
          f"{best.kwh_per_kwp:,.0f} kWh/kWp/yr) at {lat:.2f}, {lon:.2f}")
    print("tilt  " + "".join(f"{f:>12}" for f in faces))
    rows = []
    for t in tilts:
        row = []
        for f in faces:
            e = from_pvgis(fetch(System(lat, lon, 1.0, t, FACING[f], a.loss), cache))
            row.append(e.kwh_per_kwp / best.kwh_per_kwp)
        rows.append(row)
        print(f"{t:>3}   " + "".join(f"{v:>12.0%}" for v in row))
    return 0


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="sunroof", description="Rooftop solar yield and avoided grid CO2, from PVGIS data.")
    p.add_argument("--version", action="version", version=f"sunroof {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    def where(s):
        s.add_argument("--city", help="one of: " + ", ".join(sorted(CITIES)))
        s.add_argument("--lat", type=float)
        s.add_argument("--lon", type=float)
        s.add_argument("--loss", type=float, default=14.0, help="system losses in %% (default 14)")
        s.add_argument("--cache", type=Path, default=DEFAULT_CACHE, help="folder for cached PVGIS answers")
        s.add_argument("--no-cache", action="store_true")

    e = sub.add_parser("estimate", help="monthly and yearly yield for one roof")
    where(e)
    size = e.add_mutually_exclusive_group(required=True)
    size.add_argument("--kwp", type=float, help="peak power of the panels in kW")
    size.add_argument("--area", type=float, help="usable roof area in m2")
    e.add_argument("--tilt", type=float, help="panel tilt in degrees (default: best)")
    d = e.add_mutually_exclusive_group()
    d.add_argument("--facing", choices=sorted(FACING), help="direction the panels face")
    d.add_argument("--azimuth", type=float, help="PVGIS azimuth: 0 south, -90 east, 90 west")
    e.add_argument("--grid", type=_grid, default=GRID_FACTORS["india-average"],
                   help="kg CO2 per kWh: india-average (0.727, default), india-combined (0.757) or a number")
    e.add_argument("--use", type=float, help="your electricity use in kWh per month")
    e.add_argument("--json", action="store_true")
    e.set_defaults(func=cmd_estimate)

    o = sub.add_parser("orient", help="how much each tilt and direction loses against the best")
    where(o)
    o.set_defaults(func=cmd_orient)
    return p


def main(argv=None) -> int:
    a = parser().parse_args(argv)
    try:
        return a.func(a)
    except (ValueError, ConnectionError) as err:
        print(f"sunroof: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
