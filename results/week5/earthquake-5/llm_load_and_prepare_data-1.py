import geopandas as gpd
import json
from shapely.geometry import Point

# Load GeoJSON files
gdf_earthquakes_raw = gpd.read_file("/root/earthquakes_2024.json")
gdf_boundaries = gpd.read_file("/root/PB2002_boundaries.json")
gdf_plates = gpd.read_file("/root/PB2002_plates.json")

# Process earthquakes: ensure geometry is valid and CRS is set
# The input is a FeatureCollection, so read_file should handle geometry automatically.
# However, we must ensure the 'id' from the top-level feature is preserved.
# GeoPandas usually puts the 'id' in an 'id' column if present in the Feature.

# Ensure all have valid geometries
gdf_earthquakes = gdf_earthquakes_raw[gdf_earthquakes_raw.geometry.notna()].copy()
gdf_boundaries = gdf_boundaries[gdf_boundaries.geometry.notna()].copy()
gdf_plates = gdf_plates[gdf_plates.geometry.notna()].copy()

# Set CRS to EPSG:4326 if not already set
if gdf_earthquakes.crs is None:
    gdf_earthquakes.set_crs(epsg=4326, inplace=True)
else:
    gdf_earthquakes.to_crs(epsg=4326, inplace=True)

if gdf_boundaries.crs is None:
    gdf_boundaries.set_crs(epsg=4326, inplace=True)
else:
    gdf_boundaries.to_crs(epsg=4326, inplace=True)

if gdf_plates.crs is None:
    gdf_plates.set_crs(epsg=4326, inplace=True)
else:
    gdf_plates.to_crs(epsg=4326, inplace=True)

# Count records
eq_count = len(gdf_earthquakes)
bound_count = len(gdf_boundaries)
plate_count = len(gdf_plates)

# Save the GeoDataFrames to a pickle file (as a dictionary)
output_path = "/tmp/prepared_geodataframes.pkl"
data_dict = {
    "earthquakes": gdf_earthquakes,
    "boundaries": gdf_boundaries,
    "plates": gdf_plates
}
# Using pandas to pickle since geopandas doesn't have read_pickle directly for gdf, 
# but we can pickle a dict of gdfs and load with pandas.read_pickle then access values.
import pandas as pd
pd.to_pickle(data_dict, output_path)

# Prepare checkpoint output
checkpoint_output = {
    "prepared_geodataframes": output_path,
    "counts": {
        "earthquakes": eq_count,
        "boundaries": bound_count,
        "plates": plate_count
    }
}

print(json.dumps(checkpoint_output))