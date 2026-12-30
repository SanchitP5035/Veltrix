import geopandas as gpd
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

world_folder = BASE_DIR / "Dataset" / "World_Boundaries"

files = list(world_folder.rglob("*.shp"))

if not files:
    raise FileNotFoundError("World boundary shapefile not found.")

world = gpd.read_file(files[0]).to_crs(epsg=4326)

india = gpd.read_file(
    BASE_DIR / "Dataset" / "india_boundary.geojson"
).to_crs(epsg=4326)

india_geometry = india.geometry.union_all()

world = world[["ADMIN", "ISO_A3", "geometry"]].copy()

world = world.rename(columns={
    "ADMIN": "country",
    "ISO_A3": "iso_alpha"
})

world = world[world["country"] != "India"].copy()

world["geometry"] = world.geometry.make_valid()

world["geometry"] = world.geometry.difference(
    india_geometry
)

world = world[~world.geometry.is_empty]

world = gpd.GeoDataFrame(
    pd.concat([world, india], ignore_index=True),
    geometry="geometry",
    crs="EPSG:4326"
)

world["geometry"] = world.geometry.make_valid()

output = BASE_DIR / "Dataset" / "custom_world_map.geojson"

world.to_file(output, driver="GeoJSON")

print("CUSTOM WORLD MAP CREATED SUCCESSFULLY")
print("Total Features:", len(world))
print("Valid Geometry:", world.is_valid.all())
print("Coordinate System:", world.crs)
print("File Size (MB):", round(output.stat().st_size / 1024**2, 2))
print("Output:", output)