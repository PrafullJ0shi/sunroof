"""Print the tables in docs/RESULTS.md from docs/data.json."""
import json
from pathlib import Path

M = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
d = json.loads((Path(__file__).resolve().parents[1] / "docs" / "data.json").read_text(encoding="utf-8"))
g = d["grid"]["india-average"]
print("| City | kWh per kWp a year | Year-to-year SD | Best tilt | Best month | Weakest month | Weakest / best | kg CO2 avoided per kWp |")
print("|---|---|---|---|---|---|---|---|")
rows = sorted(d["cities"].items(), key=lambda kv: -kv[1]["best"]["annual"])
for n, c in rows:
    b = c["best"]; m = b["monthly"]
    hi, lo = max(range(12), key=m.__getitem__), min(range(12), key=m.__getitem__)
    print(f"| {n.title()} | {b['annual']:,.0f} | {b['sd']:.0f} | {b['tilt']:g}° | {M[hi]} | {M[lo]} | {m[lo]/m[hi]:.0%} | {b['annual']*g:,.0f} |")
print()
print("| Orientation | Lowest share of best | Median | Highest |")
print("|---|---|---|---|")
for key in ["0|south", "20|south", "20|east", "20|west", "40|east", "40|west"]:
    s = sorted(c["grid"][key]["annual"] / c["best"]["annual"] for c in d["cities"].values())
    t, f = key.split("|")
    print(f"| {t}° tilt, facing {f} | {s[0]:.1%} | {(s[4]+s[5])/2:.1%} | {s[-1]:.1%} |")
