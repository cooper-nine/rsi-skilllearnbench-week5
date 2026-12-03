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

gdf_earthquakes = data_dict["earthquakes"]
gdf_plates = data_dict["plates"]

# Get the target plate name from the previous stage
target_plate_name = prev_checkpoint["target_plate_name"]["target_plate_name"]

# Ensure both GeoDataFrames have the same CRS
if gdf_earthquakes.crs != gdf_plates.crs:
    gdf_earthquakes = gdf_earthquakes.to_crs(gdf_plates.crs)

# Identify the column containing the plate name in the plates GeoDataFrame
plate_name_col = None
if "PlateName" in gdf_plates.columns:
    plate_name_col = "PlateName"
elif "Code" in gdf_plates.columns:
    plate_name_col = "Code"
else:
    # Fallback: assume the first non-geometry column is the name
    non_geom_cols = [c for c in gdf_plates.columns if c != 'geometry']
    if non_geom_cols:
        plate_name_col = non_geom_cols[0]
    else:
        raise ValueError("Could not identify plate name column in plates GeoDataFrame.")

# Filter the plates GeoDataFrame to get only the target plate
target_plate_gdf = gdf_plates[gdf_plates[plate_name_col] == target_plate_name]

if len(target_plate_gdf) == 0:
    raise ValueError(f"Target plate '{target_plate_name}' not found in the dataset.")

# Combine geometries of the target plate (in case it consists of multiple polygons)
# Using union_all() as unary_union is deprecated
target_geometry = target_plate_gdf.geometry.union_all()

# Filter earthquakes that are within the target plate geometry
# Ensure we are working with a copy to avoid SettingWithCopy warnings later
earthquakes_in_target = gdf_earthquakes[gdf_earthquakes.within(target_geometry)].copy()

if len(earthquakes_in_target) == 0:
    # If no earthquakes found, we cannot select one. 
    # However, the problem implies there will be matches based on previous counts.
    # We'll handle gracefully by returning nulls or raising an error depending on strictness.
    # Given the context, let's assume there is at least one.
    result = {
        "highest_magnitude_event": {
            "id": None,
            "magnitude": None
        }
    }
    print(json.dumps(result))
    exit(0)

# Identify the magnitude column
mag_col = None
if "mag" in earthquakes_in_target.columns:
    mag_col = "mag"
elif "magnitude" in earthquakes_in_target.columns:
    mag_col = "magnitude"
else:
    # Check for any column containing 'mag'
    mag_candidates = [c for c in earthquakes_in_target.columns if 'mag' in c.lower()]
    if mag_candidates:
        mag_col = mag_candidates[0]
    else:
        raise ValueError("Could not identify magnitude column in earthquake dataset.")

# Identify the ID column
id_col = None
if "id" in earthquakes_in_target.columns:
    id_col = "id"
elif "code" in earthquakes_in_target.columns:
    id_col = "code"
else:
    # Fallback to index if no explicit ID column, though schema says 'id' is top-level
    # In GeoJSON loading via geopandas, 'id' might be preserved or lost depending on method.
    # The previous node source suggests 'id' is available.
    # If not found, we use the DataFrame index as a last resort identifier.
    id_col = earthquakes_in_target.index.name if earthquakes_in_target.index.name else 'index'
    # If 'index' was used as a column name previously causing errors, we avoid sorting by it explicitly unless it exists.
    if id_col not in earthquakes_in_target.columns:
        # Reset index to make it a column if we need to return it and it's not there
        earthquakes_in_target = earthquakes_in_target.reset_index(drop=False)
        id_col = 'index'

# Sort by magnitude (descending) to find the highest.
# To break ties by selecting the "first one", we rely on the original order for equal magnitudes.
# Pandas sort_values is stable by default (kind='mergesort' effectively for stability in recent versions if not specified, but default is 'quicksort' which is NOT stable).
# We must explicitly use a stable sort or sort by a secondary key that preserves original order.
# The safest way to "select the first one" in case of ties is to sort by magnitude descending, 
# and since we want the *first* encountered in the original subset, we can rely on the fact that 
# if we don't specify a secondary sort key that disrupts order, we might get arbitrary results with quicksort.
# Better approach: Sort by magnitude descending. If ties, the requirement is "select the first one".
# This usually implies the one that appeared first in the input data.
# We can add a temporary column representing the original order, sort by mag desc then order asc, and take the first.

earthquakes_in_target['_original_order'] = range(len(earthquakes_in_target))

# Sort by magnitude descending, then by original order ascending
sorted_eq = earthquakes_in_target.sort_values(
    by=[mag_col, '_original_order'], 
    ascending=[False, True]
)

# Select the first row
highest_mag_event = sorted_eq.iloc[0]

# Extract ID and Magnitude
event_id = highest_mag_event[id_col]
event_mag = float(highest_mag_event[mag_col])

# Construct the output checkpoint
result = {
    "highest_magnitude_event": {
        "id": event_id,
        "magnitude": event_mag
    }
}

print(json.dumps(result))