import geopandas as gpd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

folder = BASE_DIR / "Dataset" / "Outline_of_India"

files = list(folder.rglob("*.shp"))

if not files:
    raise FileNotFoundError("Indian boundary shapefile not found.")

india = gpd.read_file(files[0])

print("Shapefile:", files[0].name)
print("Total Features:", len(india))
print("Original CRS:", india.crs)
print("Geometry Types:", india.geom_type.unique())
print("Valid Geometry:", india.is_valid.all())

india = india.to_crs(epsg=4326)

india = india[["geometry"]].dissolve().reset_index(drop=True)

india["country"] = "India"
india["iso_alpha"] = "IND"

output = BASE_DIR / "Dataset" / "india_boundary.geojson"

india.to_file(output, driver="GeoJSON")

print("\nGEOJSON CONVERSION SUCCESSFUL")
print("Output:", output)
print("Final CRS:", india.crs)
print("Valid Geometry:", india.is_valid.all())
print("Boundary Coordinates:", india.total_bounds)