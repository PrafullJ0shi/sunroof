"""Turn a PVGIS answer into a household-level estimate."""
from __future__ import annotations

from dataclasses import dataclass, field

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Central Electricity Authority, CO2 Baseline Database for the Indian Power Sector,
# version 20.0 (December 2024), Table S, FY 2023-24, tCO2/MWh = kg CO2 per kWh.
GRID_FACTORS = {
    "india-average": 0.727,   # weighted average of all grid generation, including renewables
    "india-combined": 0.757,  # combined margin (50% operating, 50% build margin)
}

# Peak power per square metre of roof: module efficiency x 1 kW/m2 (standard test
# conditions) x the share of the roof the modules can cover. 20% modules on 90% of the area.
DEFAULT_EFFICIENCY = 0.20
DEFAULT_COVERAGE = 0.90


def kwp_from_area(area_m2: float, efficiency: float = DEFAULT_EFFICIENCY,
                  coverage: float = DEFAULT_COVERAGE) -> float:
    if area_m2 <= 0:
        raise ValueError("roof area must be positive")
    if not 0 < efficiency <= 0.5 or not 0 < coverage <= 1:
        raise ValueError("efficiency must be in (0, 0.5] and coverage in (0, 1]")
    return area_m2 * efficiency * coverage


@dataclass
class Estimate:
    lat: float
    lon: float
    kwp: float
    tilt: float
    azimuth: float
    loss: float
    annual_kwh: float
    annual_sd_kwh: float
    monthly_kwh: list[float]
    radiation_db: str
    years: str
    grid_factor: float
    notes: list[str] = field(default_factory=list)

    @property
    def kwh_per_kwp(self) -> float:
        return self.annual_kwh / self.kwp

    @property
    def co2_kg(self) -> float:
        return self.annual_kwh * self.grid_factor

    @property
    def best_month(self) -> str:
        return MONTHS[max(range(12), key=lambda i: self.monthly_kwh[i])]

    @property
    def worst_month(self) -> str:
        return MONTHS[min(range(12), key=lambda i: self.monthly_kwh[i])]

    def as_dict(self) -> dict:
        return {"lat": self.lat, "lon": self.lon, "kwp": round(self.kwp, 3), "tilt": self.tilt,
                "azimuth": self.azimuth, "loss_pct": self.loss,
                "annual_kwh": round(self.annual_kwh, 1), "annual_sd_kwh": round(self.annual_sd_kwh, 1),
                "kwh_per_kwp": round(self.kwh_per_kwp, 1),
                "monthly_kwh": [round(x, 1) for x in self.monthly_kwh],
                "grid_kg_per_kwh": self.grid_factor, "co2_avoided_kg": round(self.co2_kg, 1),
                "weather_data": f"{self.radiation_db} {self.years}"}


def from_pvgis(data: dict, grid_factor: float = GRID_FACTORS["india-average"]) -> Estimate:
    inp, out = data["inputs"], data["outputs"]
    fixed = inp["mounting_system"]["fixed"]
    monthly = sorted(out["monthly"]["fixed"], key=lambda m: m["month"])
    if len(monthly) != 12:
        raise ValueError("PVGIS answer does not have 12 months")
    tot = out["totals"]["fixed"]
    met = inp["meteo_data"]
    return Estimate(
        lat=inp["location"]["latitude"], lon=inp["location"]["longitude"],
        kwp=float(inp["pv_module"]["peak_power"]),
        tilt=float(fixed["slope"]["value"]), azimuth=float(fixed["azimuth"]["value"]),
        loss=float(inp["pv_module"]["system_loss"]),
        annual_kwh=float(tot["E_y"]), annual_sd_kwh=float(tot["SD_y"]),
        monthly_kwh=[float(m["E_m"]) for m in monthly],
        radiation_db=met["radiation_db"], years=f"{met['year_min']}-{met['year_max']}",
        grid_factor=grid_factor,
    )


def bill_share(annual_kwh: float, monthly_use_kwh: float) -> float:
    """Share of a household's yearly use the panels could cover (capped at 1)."""
    if monthly_use_kwh <= 0:
        raise ValueError("monthly use must be positive")
    return min(1.0, annual_kwh / (12 * monthly_use_kwh))


def kwp_for_use(monthly_use_kwh: float, kwh_per_kwp: float) -> float:
    """Peak power whose yearly yield equals a household's yearly use."""
    if monthly_use_kwh <= 0 or kwh_per_kwp <= 0:
        raise ValueError("use and yield must be positive")
    return 12 * monthly_use_kwh / kwh_per_kwp
