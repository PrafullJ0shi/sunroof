"""Minimal client for the PVGIS 5.3 PVcalc API (European Commission Joint Research Centre).

PVGIS models a grid-connected PV system from satellite and reanalysis weather data and
returns average monthly and annual energy. Docs:
https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis/getting-started-pvgis/api-non-interactive-service_en
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

API = "https://re.jrc.ec.europa.eu/api/v5_3/PVcalc"


@dataclass(frozen=True)
class System:
    lat: float
    lon: float
    kwp: float = 1.0
    tilt: float | None = None      # degrees from horizontal; None = let PVGIS pick the optimum
    azimuth: float | None = None   # PVGIS convention: 0 = south, -90 = east, 90 = west
    loss: float = 14.0             # system losses in % (cables, inverter, dirt); PVGIS default

    def params(self) -> dict:
        if not -90 <= self.lat <= 90 or not -180 <= self.lon <= 180:
            raise ValueError("latitude must be in [-90, 90] and longitude in [-180, 180]")
        if self.kwp <= 0:
            raise ValueError("peak power must be positive")
        if not 0 <= self.loss < 100:
            raise ValueError("loss must be between 0 and 100 %")
        p = {"lat": self.lat, "lon": self.lon, "peakpower": self.kwp, "loss": self.loss,
             "outputformat": "json"}
        if self.tilt is None and self.azimuth is None:
            p["optimalangles"] = 1
        else:
            if self.tilt is not None and not 0 <= self.tilt <= 90:
                raise ValueError("tilt must be between 0 and 90 degrees")
            if self.azimuth is not None and not -180 <= self.azimuth <= 180:
                raise ValueError("azimuth must be between -180 and 180 degrees")
            if self.tilt is None:
                p["optimalinclination"] = 1      # best tilt for the given direction
            else:
                p["angle"] = self.tilt
            p["aspect"] = 0 if self.azimuth is None else self.azimuth
        return p


def url_for(system: System) -> str:
    return API + "?" + urllib.parse.urlencode(system.params())


def fetch(system: System, cache_dir: Path | None = None, retries: int = 3) -> dict:
    """Return the PVGIS JSON for this system, using an on-disk cache when given."""
    url = url_for(system)
    path = None
    if cache_dir is not None:
        path = Path(cache_dir) / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".json")
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    last = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                data = json.loads(r.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:  # PVGIS explains bad input in the body
            body = e.read().decode("utf-8", "replace")
            try:
                msg = json.loads(body).get("message", body)
            except ValueError:
                msg = body
            if e.code == 400:
                raise ValueError("PVGIS rejected the request: " + str(msg)) from None
            last = e
        except (urllib.error.URLError, TimeoutError) as e:
            last = e
        time.sleep(1.5 * (attempt + 1))
    else:
        raise ConnectionError(f"could not reach PVGIS ({last})")
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")
    return data
