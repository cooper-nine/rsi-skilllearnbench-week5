import geopandas as gpd
import pandas as pd
import json
from datetime import datetime, timezone
from shapely.geometry import Point

# Load the previous checkpoint to get file paths and context
checkpoint_path = "/tmp/checkpoint.json"
with open(checkpoint_path, "r") as f:
    prev_checkpoint = json.load(f)

# Retrieve the path to the prepared geodataframes pickle
input_pkl_path = prev_checkpoint["prepared_geodataframes"]["prepared_geodataframes"]
data_dict = pd.read_pickle(input_pkl_path)

gdf_earthquakes = data_dict["earthquakes"]
gdf_boundaries = data_dict["boundaries"]
gdf_plates = data_dict["plates"]

# Get the target plate name from the previous stage
target_plate_name = prev_checkpoint["target_plate_name"]["target_plate_name"]

# Identify the target plate code if possible, otherwise use name
plate_name_col = None
plate_code_col = None

if "PlateName" in gdf_plates.columns:
    plate_name_col = "PlateName"
if "Code" in gdf_plates.columns:
    plate_code_col = "Code"

if not plate_name_col:
    non_geom_cols = [c for c in gdf_plates.columns if c != 'geometry']
    if non_geom_cols:
        plate_name_col = non_geom_cols[0]

target_plate_row = gdf_plates[gdf_plates[plate_name_col] == target_plate_name]
if len(target_plate_row) == 0:
    raise ValueError(f"Target plate '{target_plate_name}' not found in plates dataset.")

target_plate_code = None
if plate_code_col and plate_code_col in target_plate_row.columns:
    target_plate_code = target_plate_row.iloc[0][plate_code_col]

# Filter boundary segments where PlateA or PlateB matches the target plate
mask = pd.Series([False] * len(gdf_boundaries))

if target_plate_code:
    mask |= (gdf_boundaries["PlateA"] == target_plate_code)
    mask |= (gdf_boundaries["PlateB"] == target_plate_code)

if mask.sum() == 0:
    mask |= (gdf_boundaries["PlateA"] == target_plate_name)
    mask |= (gdf_boundaries["PlateB"] == target_plate_name)

selected_boundaries = gdf_boundaries[mask].copy()

if len(selected_boundaries) == 0:
    if target_plate_code:
        mask_fuzzy = gdf_boundaries["PlateA"].str.contains(target_plate_code, na=False) | \
                     gdf_boundaries["PlateB"].str.contains(target_plate_code, na=False)
        selected_boundaries = gdf_boundaries[mask_fuzzy].copy()
    
    if len(selected_boundaries) == 0:
        raise ValueError(f"No boundary segments found for target plate '{target_plate_name}'.")

# Combine boundary segments into a single geometry
combined_boundary_geom = selected_boundaries.geometry.unary_union

# Get the highest magnitude event details from the previous checkpoint
event_id = prev_checkpoint["highest_magnitude_event"]["id"]

# Find the specific earthquake row in the original dataframe
eq_row = gdf_earthquakes[gdf_earthquakes["id"] == event_id]
if len(eq_row) == 0:
    if "code" in gdf_earthquakes.columns:
        eq_row = gdf_earthquakes[gdf_earthquakes["code"] == event_id]
    
    if len(eq_row) == 0:
        raise ValueError(f"Earthquake event with ID '{event_id}' not found in dataset.")

selected_eq = eq_row.iloc[0]

# Extract required fields
lat = float(selected_eq.geometry.y)
lon = float(selected_eq.geometry.x)
magnitude = float(selected_eq["magnitude"])
place = str(selected_eq["place"])

# Validate latitude and longitude ranges
if not (-90 <= lat <= 90):
    raise ValueError(f"Invalid latitude: {lat}")
if not (-180 <= lon <= 180):
    raise ValueError(f"Invalid longitude: {lon}")

# Convert time from Unix milliseconds to ISO 8601
raw_time = selected_eq["time"]
# Handle potential numpy types by converting to float first
time_seconds = float(raw_time) / 1000.0
dt_utc = datetime.fromtimestamp(time_seconds, tz=timezone.utc)
time_iso = dt_utc.strftime("%Y-%m-%dT%H:%M:%SZ")

# Calculate distance using projected coordinates
METRIC_CRS = "EPSG:4087"

# Ensure CRS is set
if gdf_earthquakes.crs is None:
    gdf_earthquakes.crs = "EPSG:4326"
if gdf_boundaries.crs is None:
    gdf_boundaries.crs = "EPSG:4326"

# Project the point and the combined boundary to the metric CRS
point_gs = gpd.GeoSeries([selected_eq.geometry], crs=gdf_earthquakes.crs)
point_proj = point_gs.to_crs(METRIC_CRS).iloc[0]

boundary_gs = gpd.GeoSeries([combined_boundary_geom], crs=gdf_boundaries.crs)
boundary_proj = boundary_gs.to_crs(METRIC_CRS).iloc[0]

# Calculate distance in meters then convert to km
distance_meters = point_proj.distance(boundary_proj)
distance_km = round(distance_meters / 1000.0, 2)

# Construct the final JSON object
final_result = {
    "id": event_id,
    "place": place,
    "time": time_iso,
    "magnitude": magnitude,
    "latitude": lat,
    "longitude": lon,
    "distance_km": distance_km
}

# Write to /root/answer.json
output_path = "/root/answer.json"
with open(output_path, "w") as f:
    json.dump(final_result, f, indent=2)

# Print final JSON checkpoint confirming file creation and summarizing output
checkpoint_output = {
    "file_created": output_path,
    "summary": final_result
}
print(json.dumps(checkpoint_output))