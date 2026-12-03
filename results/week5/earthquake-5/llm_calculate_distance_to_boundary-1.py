import geopandas as gpd
import pandas as pd
import json

# Load the previous checkpoint to get file paths and context
checkpoint_path = "/tmp/checkpoint.json"
with open(checkpoint_path, "r") as f:
    prev_checkpoint = json.load(f)

# Retrieve the path to the prepared geodataframes pickle
input_pkl_path = prev_checkpoint["prepared_geodataframes"]["prepared_geodataframes"]
data_dict = pd.read_pickle(input_pkl_path)

gdf_boundaries = data_dict["boundaries"]
gdf_earthquakes = data_dict["earthquakes"]

# Get the target plate name from the previous stage
target_plate_name = prev_checkpoint["target_plate_name"]["target_plate_name"]
highest_mag_event_id = prev_checkpoint["highest_magnitude_event"]["id"]

# 1. Extract boundary segments associated with the target plate
# Filter where PlateA or PlateB matches the target plate name
# Note: Based on schema, boundaries have 'PlateA' and 'PlateB' columns containing codes/names.
# We assume the target_plate_name matches these values directly.
boundary_mask = (gdf_boundaries["PlateA"] == target_plate_name) | (gdf_boundaries["PlateB"] == target_plate_name)
target_boundaries = gdf_boundaries[boundary_mask].copy()

if len(target_boundaries) == 0:
    raise ValueError(f"No boundary segments found for target plate '{target_plate_name}'.")

# Combine these boundary segments into a single geometry using unary_union
combined_boundary_geom = target_boundaries.geometry.unary_union

# 2. Select the highest-magnitude earthquake point
# Filter the earthquakes GeoDataFrame to find the specific event by ID
event_mask = gdf_earthquakes["id"] == highest_mag_event_id
selected_event_gdf = gdf_earthquakes[event_mask]

if len(selected_event_gdf) == 0:
    raise ValueError(f"Earthquake event with ID '{highest_mag_event_id}' not found.")

# Get the geometry of the selected event
selected_event_geom = selected_event_gdf.geometry.iloc[0]

# 3. Project both geometries to a metric coordinate system (EPSG:4087)
METRIC_CRS = "EPSG:4087"

# Create temporary GeoDataFrames for projection to ensure CRS is set correctly
# Assuming input data is in EPSG:4326 based on standard GeoJSON practices and previous node logic
if gdf_boundaries.crs is None:
    gdf_boundaries.crs = "EPSG:4326"
if gdf_earthquakes.crs is None:
    gdf_earthquakes.crs = "EPSG:4326"

# Project the combined boundary geometry
# We create a small GeoSeries to project
boundary_series = gpd.GeoSeries([combined_boundary_geom], crs=gdf_boundaries.crs)
boundary_proj = boundary_series.to_crs(METRIC_CRS).iloc[0]

# Project the selected earthquake point
event_series = gpd.GeoSeries([selected_event_geom], crs=gdf_earthquakes.crs)
event_proj = event_series.to_crs(METRIC_CRS).iloc[0]

# 4. Calculate the distance in meters
distance_meters = event_proj.distance(boundary_proj)

# 5. Convert to kilometers and round to 2 decimal places
distance_km = distance_meters / 1000.0
distance_km_rounded = round(distance_km, 2)

# 6. Report the calculated distance in the checkpoint
result = {
    "distance_result": distance_km_rounded
}

print(json.dumps(result))