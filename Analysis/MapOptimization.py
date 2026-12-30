import geopandas as gpd
from pathlib import Path
from shapely.validation import explain_validity

BASE_DIR = Path(__file__).resolve().parent.parent

source = BASE_DIR / "Dataset" / "custom_world_map.geojson"
output = BASE_DIR / "Dataset" / "optimized_world_map.geojson"

world = gpd.read_file(source)

world["geometry"] = world.geometry.make_valid()

world["geometry"] = world.geometry.simplify(
    tolerance=0.005,
    preserve_topology=True
)

world["geometry"] = world.geometry.make_valid()

invalid = world[~world.geometry.is_valid]

for index, row in invalid.iterrows():
    print("Invalid Country:", row["country"])
    print("Reason:", explain_validity(row.geometry))

    world.at[index, "geometry"] = row.geometry.buffer(0)

world.to_file(output, driver="GeoJSON")

verified = gpd.read_file(output)

original_size = source.stat().st_size / 1024**2
optimized_size = output.stat().st_size / 1024**2

print("\nMAP REPAIR RESULTS")
print("Original Size (MB):", round(original_size, 2))
print("Optimized Size (MB):", round(optimized_size, 2))
print("Total Features:", len(verified))
print("Valid Geometry:", verified.is_valid.all())
print("Invalid Features:", int((~verified.is_valid).sum()))
print("Empty Features:", int(verified.geometry.is_empty.sum()))
print("Output:", output)

for index, row in verified[~verified.geometry.is_valid].iterrows():
    print(row["country"], explain_validity(row.geometry))