import geopandas as gpd
import pandas as pd
import json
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
# The boundaries usually refer to plates by Code (e.g., 'SU' for Sunda) or Name.
# We need to find the code associated with the target_plate_name first.
plate_name_col = None
plate_code_col = None

if "PlateName" in gdf_plates.columns:
    plate_name_col = "PlateName"
if "Code" in gdf_plates.columns:
    plate_code_col = "Code"

if not plate_name_col:
    # Fallback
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
# Matches can be by Code or by Name. We try Code first as it's standard in PB2002.
mask = pd.Series([False] * len(gdf_boundaries))

if target_plate_code:
    mask |= (gdf_boundaries["PlateA"] == target_plate_code)
    mask |= (gdf_boundaries["PlateB"] == target_plate_code)

# Also check by name if code didn't yield results or if columns are names
if mask.sum() == 0:
    mask |= (gdf_boundaries["PlateA"] == target_plate_name)
    mask |= (gdf_boundaries["PlateB"] == target_plate_name)

selected_boundaries = gdf_boundaries[mask].copy()

if len(selected_boundaries) == 0:
    # Try partial match or case-insensitive if strict match failed
    # Sometimes codes are substrings or names vary slightly
    if target_plate_code:
        mask_fuzzy = gdf_boundaries["PlateA"].str.contains(target_plate_code, na=False) | \
                     gdf_boundaries["PlateB"].str.contains(target_plate_code, na=False)
        selected_boundaries = gdf_boundaries[mask_fuzzy].copy()
    
    if len(selected_boundaries) == 0:
        raise ValueError(f"No boundary segments found for target plate '{target_plate_name}' (Code: {target_plate_code}).")

# Combine boundary segments into a single geometry
combined_boundary_geom = selected_boundaries.geometry.unary_union

# Get the highest magnitude event details from the previous checkpoint
# The previous node output 'highest_magnitude_event' contains id and magnitude.
# However, we need the actual geometry (coordinates) of this event to calculate distance.
# We must retrieve it from the original earthquake data using the ID.
event_id = prev_checkpoint["highest_magnitude_event"]["id"]

# Find the specific earthquake row in the original dataframe
eq_row = gdf_earthquakes[gdf_earthquakes["id"] == event_id]
if len(eq_row) == 0:
    # Fallback: maybe the ID is stored in a different column or index
    # Check if 'code' matches
    if "code" in gdf_earthquakes.columns:
        eq_row = gdf_earthquakes[gdf_earthquakes["code"] == event_id]
    
    if len(eq_row) == 0:
        raise ValueError(f"Earthquake event with ID '{event_id}' not found in dataset.")

selected_eq_point = eq_row.iloc[0].geometry

# Define metric CRS
METRIC_CRS = "EPSG:4087"

# Ensure the geometries have a CRS before projecting
if gdf_earthquakes.crs is None:
    gdf_earthquakes.crs = "EPSG:4326"
if gdf_boundaries.crs is None:
    gdf_boundaries.crs = "EPSG:4326"

# Project the point and the combined boundary to the metric CRS
# Create a temporary GeoSeries for the point to project easily
point_gs = gpd.GeoSeries([selected_eq_point], crs=gdf_earthquakes.crs)
point_proj = point_gs.to_crs(METRIC_CRS).iloc[0]

# For the boundary, we create a GeoSeries from the combined geometry
# Note: unary_union returns a Shapely geometry, not a GeoSeries.
# We wrap it to project.
boundary_gs = gpd.GeoSeries([combined_boundary_geom], crs=gdf_boundaries.crs)
boundary_proj = boundary_gs.to_crs(METRIC_CRS).iloc[0]

# Calculate distance in meters
distance_meters = point_proj.distance(boundary_proj)

# Convert to kilometers and round to 2 decimal places
distance_km = round(distance_meters / 1000.0, 2)

# Prepare the result
result = {
    "distance_result": distance_km
}

print(json.dumps(result))