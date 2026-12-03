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

# Extract GeoDataFrames
gdf_earthquakes = data_dict["earthquakes"]
gdf_plates = data_dict["plates"]

# Get the target plate name from the previous stage
target_plate_name = prev_checkpoint["target_plate_name"]["target_plate_name"]

# Ensure CRS alignment (should both be EPSG:4326, but safe to enforce)
if gdf_earthquakes.crs != gdf_plates.crs:
    gdf_earthquakes = gdf_earthquakes.to_crs(gdf_plates.crs)

# Identify the column containing the plate name in the plates GeoDataFrame
# Based on schema: PB2002_plates.json has ["Code", "LAYER", "PlateName"]
plate_name_col = None
if "PlateName" in gdf_plates.columns:
    plate_name_col = "PlateName"
elif "Code" in gdf_plates.columns:
    plate_name_col = "Code"
else:
    # Fallback if standard columns are missing
    raise ValueError("Could not identify plate name column in plates GeoDataFrame")

# Filter the plates GeoDataFrame to get the geometry of the target plate
target_plate_gdf = gdf_plates[gdf_plates[plate_name_col] == target_plate_name]

if len(target_plate_gdf) == 0:
    raise ValueError(f"Target plate '{target_plate_name}' not found in plates dataset.")

# Combine geometries of the target plate (in case it consists of multiple polygons)
target_geometry = target_plate_gdf.geometry.unary_union

# Filter earthquakes to include only those within the target plate
# Using .within() on the earthquake points against the target plate geometry
mask = gdf_earthquakes.within(target_geometry)
earthquakes_in_target = gdf_earthquakes[mask].copy()

if len(earthquakes_in_target) == 0:
    # If no earthquakes are found, we cannot select a highest magnitude event.
    # However, the problem implies there will be matches based on previous counts.
    # We'll handle gracefully by returning nulls or raising an error depending on strictness.
    # Given the context, we assume there are matches.
    result = {
        "highest_magnitude_event": {
            "id": None,
            "magnitude": None
        }
    }
else:
    # Select the single earthquake with the highest magnitude value
    # The magnitude column is typically 'mag' based on the input schema (properties.mag)
    # Check for 'mag' column existence
    mag_col = "mag"
    if mag_col not in earthquakes_in_target.columns:
        # Fallback search for magnitude column
        possible_cols = [c for c in earthquakes_in_target.columns if 'mag' in c.lower()]
        if possible_cols:
            mag_col = possible_cols[0]
        else:
            raise ValueError("Magnitude column not found in earthquake dataset.")

    # Sort by magnitude descending, then by index ascending to ensure stable "first one" selection in case of ties
    # Actually, nlargest(1, ...) handles ties by keeping the first occurrence if sort is stable, 
    # but explicit sorting ensures determinism.
    # We sort by magnitude desc, and then by the original index asc to pick the first one in original order for ties.
    earthquakes_sorted = earthquakes_in_target.sort_values(by=[mag_col, earthquakes_in_target.index.name or 'index'], 
                                                           ascending=[False, True])
    
    # Select the top row
    highest_mag_event = earthquakes_sorted.iloc[0]
    
    # Extract ID and Magnitude
    # The ID is a top-level feature key in the original GeoJSON, preserved as 'id' column in GeoDataFrame
    event_id = highest_mag_event.get('id')
    event_magnitude = float(highest_mag_event[mag_col])
    
    result = {
        "highest_magnitude_event": {
            "id": event_id,
            "magnitude": event_magnitude
        }
    }

# Print the result as JSON
print(json.dumps(result))