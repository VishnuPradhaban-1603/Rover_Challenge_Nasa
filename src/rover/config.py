"""Default data file and route."""
from pathlib import Path

ROADS_FILE = Path(__file__).resolve().parents[2] / "data" / "roads" / "south_clear_creek_roads.shp"

# Map coordinates (x, y) in the shapefile's own units.
DEFAULT_START = (433722.1777999997, 4385888.024700001)
DEFAULT_GOAL = (437565.85309999995, 4392515.620100001)
