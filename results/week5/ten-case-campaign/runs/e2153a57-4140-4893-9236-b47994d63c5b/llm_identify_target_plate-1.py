import geopandas as gpd
import json
import pandas as pd

# Load prepared GeoDataFrames from pickle files
eq_path = "/tmp/earthquakes_prepared.pkl"
plates_path = "/tmp/plates_prepared.pkl"

gdf_eq = pd.read_pickle(eq_path)
gdf_plates = pd.read_pickle(plates_path)

# Ensure they are GeoDataFrames (read_pickle returns DataFrame, need to reconstruct if geometry column exists)
if not isinstance(gdf_eq, gpd.GeoDataFrame):
    gdf_eq = gpd.GeoDataFrame(gdf_eq, geometry='geometry', crs="EPSG:4326")
    
if not isinstance(gdf_plates, gpd.GeoDataFrame):
    gdf_plates = gpd.GeoDataFrame(gdf_plates, geometry='geometry', crs="EPSG:4326")

# Perform spatial join: associate each earthquake with its containing plate
# Using 'within' logic: earthquake points (left) within plate polygons (right)
# gpd.sjoin with how='left' and predicate='within' will attach plate info to earthquakes
joined_gdf = gpd.sjoin(gdf_eq, gdf_plates, how='left', predicate='within')

# Identify the column name for the plate name in the plates dataframe
# Based on schema: "PlateName" is the property key for the name
plate_name_col = 'PlateName'
if plate_name_col not in joined_gdf.columns:
    # Fallback if column naming differs after join (e.g., PlateName_right)
    possible_cols = [c for c in joined_gdf.columns if 'PlateName' in c]
    if possible_cols:
        plate_name_col = possible_cols[0]
    else:
        raise ValueError("Could not find PlateName column in joined data")

# Count earthquakes per plate
# Group by plate name and count non-null entries (an earthquake outside any plate will have NaN)
counts_series = joined_gdf.groupby(plate_name_col).size()

# Filter out plates with 0 counts (though groupby.size() usually only returns existing groups)
# Ensure we only consider valid plate names (not NaN from earthquakes outside any plate)
counts_series = counts_series[counts_series.index.notna()]

# Identify the plate with the highest number of earthquakes
if counts_series.empty:
    raise ValueError("No earthquakes found within any plate boundaries.")

max_plate_name = counts_series.idxmax()
max_count = int(counts_series.max())

# Filter the earthquake dataset to include only those within this specific plate
# We use the original joined_gdf or re-filter gdf_eq based on the plate name
# Using the joined_gdf ensures we use the same spatial assignment logic
filtered_earthquakes = joined_gdf[joined_gdf[plate_name_col] == max_plate_name].copy()

# Save the filtered earthquake dataset to a pickle file
filtered_path = "/tmp/earthquakes_max_plate.pkl"
filtered_earthquakes.to_pickle(filtered_path)

# Prepare the checkpoint output
result = {
    "plate_name": max_plate_name,
    "event_count": max_count,
    "filtered_earthquakes_path": filtered_path
}

print(json.dumps(result))