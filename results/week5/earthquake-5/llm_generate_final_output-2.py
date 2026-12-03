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

# Combine boundary segments into a single geometry using union_all (unary_union is deprecated)
combined_boundary_geom = selected_boundaries.geometry.union_all()

# Get the highest magnitude event details from the previous checkpoint
event_id = prev_checkpoint["highest_magnitude_event"]["id"]

# Find the specific earthquake row in the original dataframe
# The error log indicates 'magnitude' key was missing. In USGS GeoJSON, magnitude is often 'mag'.
# Let's inspect columns to find the correct magnitude column.
eq_row = gdf_earthquakes[gdf_earthquakes["id"] == event_id]
if len(eq_row) == 0:
    if "code" in gdf_earthquakes.columns:
        eq_row = gdf_earthquakes[gdf_earthquakes["code"] == event_id]
    
    if len(eq_row) == 0:
        raise ValueError(f"Earthquake event with ID '{event_id}' not found in dataset.")

selected_eq = eq_row.iloc[0]

# Determine magnitude column name
mag_col = None
if "magnitude" in selected_eq.index:
    mag_col = "magnitude"
elif "mag" in selected_eq.index:
    mag_col = "mag"
else:
    # Fallback: look for any column containing 'mag'
    for col in selected_eq.index:
        if 'mag' in str(col).lower():
            mag_col = col
            break
    
if mag_col is None:
    raise ValueError(f"Magnitude column not found for event {event_id}. Available: {list(selected_eq.index)}")

magnitude = float(selected_eq[mag_col])

# Determine place column
place_col = None
if "place" in selected_eq.index:
    place_col = "place"
else:
    for col in selected_eq.index:
        if 'place' in str(col).lower():
            place_col = col
            break

if place_col is None:
    place_val = "Unknown"
else:
    place_val = str(selected_eq[place_col])

# Extract coordinates
geom = selected_eq.geometry
if isinstance(geom, Point):
    longitude = geom.x
    latitude = geom.y
else:
    # If geometry is not a point, try to get from columns
    lon_col = None
    lat_col = None
    for col in selected_eq.index:
        if col.lower() in ['longitude', 'lon', 'long']:
            lon_col = col
        if col.lower() in ['latitude', 'lat']:
            lat_col = col
    
    if lon_col and lat_col:
        longitude = float(selected_eq[lon_col])
        latitude = float(selected_eq[lat_col])
    else:
        raise ValueError(f"Could not extract coordinates for event {event_id}")

# Validate latitude and longitude
if not (-90 <= latitude <= 90):
    raise ValueError(f"Invalid latitude: {latitude}")
if not (-180 <= longitude <= 180):
    raise ValueError(f"Invalid longitude: {longitude}")

# Extract time
# USGS time is Unix milliseconds. Look for 'time' column.
time_col = None
if "time" in selected_eq.index:
    time_col = "time"
else:
    for col in selected_eq.index:
        if 'time' in str(col).lower():
            time_col = col
            break

if time_col is None:
    raise ValueError(f"Time column not found for event {event_id}")

raw_time = selected_eq[time_col]
# Convert to float to handle numpy types
time_ms = float(raw_time)
time_seconds = time_ms / 1000.0
dt = datetime.fromtimestamp(time_seconds, tz=timezone.utc)
time_iso = dt.strftime("%Y-%m-%dT%H:%M:%SZ")

# Calculate distance
METRIC_CRS = "EPSG:4087"

# Ensure CRS is set
if gdf_earthquakes.crs is None:
    gdf_earthquakes.crs = "EPSG:4326"
if gdf_boundaries.crs is None:
    gdf_boundaries.crs = "EPSG:4326"

# Project the point
point_gs = gpd.GeoSeries([geom], crs=gdf_earthquakes.crs)
point_proj = point_gs.to_crs(METRIC_CRS).iloc[0]

# Project the boundary
boundary_gs = gpd.GeoSeries([combined_boundary_geom], crs=gdf_boundaries.crs)
boundary_proj = boundary_gs.to_crs(METRIC_CRS).iloc[0]

# Calculate distance in meters then convert to km
distance_meters = point_proj.distance(boundary_proj)
distance_km = round(distance_meters / 1000.0, 2)

# Construct the final JSON object
result = {
    "id": event_id,
    "place": place_val,
    "time": time_iso,
    "magnitude": magnitude,
    "latitude": latitude,
    "longitude": longitude,
    "distance_km": distance_km
}

# Write to /root/answer.json
output_path = "/root/answer.json"
with open(output_path, "w") as f:
    json.dump(result, f, indent=2)

# Print checkpoint
print(json.dumps({
    "status": "success",
    "file_created": output_path,
    "output_summary": result
}))