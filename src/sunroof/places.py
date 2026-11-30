"""City centre coordinates for quick estimates (decimal degrees, rounded to 0.01)."""
CITIES = {
    "delhi": (28.61, 77.21),
    "mumbai": (19.08, 72.88),
    "bengaluru": (12.97, 77.59),
    "chennai": (13.08, 80.27),
    "kolkata": (22.57, 88.36),
    "hyderabad": (17.39, 78.49),
    "ahmedabad": (23.02, 72.57),
    "pune": (18.52, 73.86),
    "jaipur": (26.91, 75.79),
    "lucknow": (26.85, 80.95),
}

# Compass direction a roof faces -> PVGIS azimuth (0 = south, -90 = east, 90 = west).
FACING = {"south": 0, "south-east": -45, "south-west": 45, "east": -90, "west": 90,
          "north-east": -135, "north-west": 135, "north": 180}
