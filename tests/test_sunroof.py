import json
import urllib.request
from pathlib import Path

import pytest

from sunroof import cli
from sunroof.estimate import (GRID_FACTORS, bill_share, from_pvgis, kwp_for_use, kwp_from_area)
from sunroof.pvgis import System, fetch, url_for

FIX = Path(__file__).parent / "fixtures" / "delhi-1kwp-optimal.json"
DATA = json.loads(FIX.read_text(encoding="utf-8"))  # a real PVGIS 5.3 answer for Delhi, 1 kWp


def test_optimal_angles_when_no_orientation_given():
    p = System(28.61, 77.21).params()
    assert p["optimalangles"] == 1 and "angle" not in p


def test_fixed_orientation_params():
    p = System(19.08, 72.88, 3, tilt=15, azimuth=90).params()
    assert p["angle"] == 15 and p["aspect"] == 90 and "optimalangles" not in p


def test_direction_only_asks_for_best_tilt():
    p = System(19.08, 72.88, azimuth=-90).params()
    assert p["optimalinclination"] == 1 and p["aspect"] == -90 and "angle" not in p


@pytest.mark.parametrize("kw", [dict(lat=91, lon=0), dict(lat=0, lon=0, kwp=0),
                                dict(lat=0, lon=0, loss=100), dict(lat=0, lon=0, tilt=95)])
def test_bad_input_is_rejected(kw):
    with pytest.raises(ValueError):
        System(**kw).params()


def test_parse_real_answer():
    e = from_pvgis(DATA)
    assert len(e.monthly_kwh) == 12
    assert e.annual_kwh == pytest.approx(DATA["outputs"]["totals"]["fixed"]["E_y"])
    # the twelve monthly figures add up to the yearly one (PVGIS rounds each month)
    assert sum(e.monthly_kwh) == pytest.approx(e.annual_kwh, abs=1.0)
    assert e.co2_kg == pytest.approx(e.annual_kwh * GRID_FACTORS["india-average"])
    assert e.best_month != e.worst_month


def test_sizes():
    assert kwp_from_area(10) == pytest.approx(1.8)
    assert kwp_for_use(100, 1500) == pytest.approx(0.8)
    assert bill_share(6000, 250) == 1.0
    assert bill_share(1500, 250) == pytest.approx(0.5)
    with pytest.raises(ValueError):
        kwp_from_area(-1)


def test_cache_avoids_the_network(tmp_path, monkeypatch):
    s = System(28.61, 77.21)
    calls = []

    class Resp:
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def read(self): return json.dumps(DATA).encode()

    def fake(url, timeout=0):
        calls.append(url)
        return Resp()

    monkeypatch.setattr(urllib.request, "urlopen", fake)
    assert fetch(s, tmp_path) == DATA
    assert fetch(s, tmp_path) == DATA
    assert calls == [url_for(s)]


def test_cli_estimate_json(monkeypatch, capsys):
    monkeypatch.setattr(cli, "fetch", lambda system, cache: DATA)
    assert cli.main(["estimate", "--city", "delhi", "--kwp", "1", "--use", "100", "--json"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["kwh_per_kwp"] == pytest.approx(DATA["outputs"]["totals"]["fixed"]["E_y"], abs=0.1)
    assert out["kwp_to_match_use"] == pytest.approx(1200 / out["kwh_per_kwp"], abs=0.01)


def test_cli_text_output(monkeypatch, capsys):
    monkeypatch.setattr(cli, "fetch", lambda system, cache: DATA)
    assert cli.main(["estimate", "--lat", "28.61", "--lon", "77.21", "--area", "20"]) == 0
    text = capsys.readouterr().out
    assert "Grid CO2" in text and "Jul" in text and "PVGIS-ERA5" in text


def test_cli_unknown_city():
    with pytest.raises(SystemExit):
        cli.main(["estimate", "--city", "atlantis", "--kwp", "1"])


def test_site_data_is_consistent():
    d = json.loads((Path(__file__).parents[1] / "docs" / "data.json").read_text(encoding="utf-8"))
    assert len(d["cities"]) == 10
    for name, c in d["cities"].items():
        assert len(c["grid"]) == len(d["tilts"]) * len(d["faces"]) == 25
        assert sum(c["best"]["monthly"]) == pytest.approx(c["best"]["annual"], abs=1.0)
        # PVGIS's optimum is at least as good as every fixed orientation on the page
        assert all(g["annual"] <= c["best"]["annual"] + 0.5 for g in c["grid"].values()), name
