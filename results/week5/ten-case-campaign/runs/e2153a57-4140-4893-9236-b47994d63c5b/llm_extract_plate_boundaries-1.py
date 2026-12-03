import geopandas as gpd
import json
import pandas as pd

# Load the checkpoint from the previous node to get the target plate name
with open('/tmp/checkpoint.json', 'r') as f:
    checkpoint = json.load(f)

plate_counts_info = checkpoint.get('plate_counts.json')
if not plate_counts_info:
    raise ValueError("Could not find plate_counts.json in checkpoint")

target_plate_name = plate_counts_info['plate_name']

# Load the prepared boundaries GeoDataFrame
boundaries_path = '/tmp/boundaries_prepared.pkl'
gdf_boundaries = pd.read_pickle(boundaries_path)

# Ensure it is a GeoDataFrame
if not isinstance(gdf_boundaries, gpd.GeoDataFrame):
    # Reconstruct if necessary, assuming geometry column exists
    gdf_boundaries = gpd.GeoDataFrame(gdf_boundaries, geometry='geometry', crs="EPSG:4326")

# Filter boundaries where either PlateA or PlateB matches the target plate name
# Note: The schema indicates 'PlateA' and 'PlateB' contain plate codes/names.
# We check both columns for the target plate name.
mask = (gdf_boundaries['PlateA'] == target_plate_name) | (gdf_boundaries['PlateB'] == target_plate_name)
filtered_boundaries = gdf_boundaries[mask].copy()

if filtered_boundaries.empty:
    # If no boundaries found by name, try matching by code if available, 
    # but based on previous node output, 'plate_name' is used directly.
    # Fallback: Check if 'Code' column exists and map name to code? 
    # The previous node used 'PlateName' column to identify the max plate.
    # The boundaries file has 'PlateA' and 'PlateB'. In PB2002, these are usually short codes (e.g., 'SU' for Sunda).
    # However, the previous node output 'plate_name': 'Sunda'. 
    # Let's check the unique values in PlateA/PlateB to see if they are full names or codes.
    # If they are codes, we need the code for 'Sunda'. 
    # But without a lookup table here, we must rely on the data content.
    # Let's inspect the first few rows of PlateA/PlateB if empty.
    # Actually, in PB2002, PlateA/PlateB are typically 2-letter codes.
    # The plates file has 'Code' and 'PlateName'.
    # We need to load the plates file to map 'Sunda' to its code.
    
    plates_path = '/tmp/plates_prepared.pkl'
    gdf_plates = pd.read_pickle(plates_path)
    if not isinstance(gdf_plates, gpd.GeoDataFrame):
        gdf_plates = gpd.GeoDataFrame(gdf_plates, geometry='geometry', crs="EPSG:4326")
    
    # Find the code for the target plate name
    plate_row = gdf_plates[gdf_plates['PlateName'] == target_plate_name]
    if plate_row.empty:
        raise ValueError(f"Target plate '{target_plate_name}' not found in plates data.")
    
    target_plate_code = plate_row.iloc[0]['Code']
    
    # Retry filtering with the code
    mask = (gdf_boundaries['PlateA'] == target_plate_code) | (gdf_boundaries['PlateB'] == target_plate_code)
    filtered_boundaries = gdf_boundaries[mask].copy()

# Combine the filtered boundary segments into a single unified geometry
if not filtered_boundaries.empty:
    unified_geometry = filtered_boundaries.geometry.unary_union
else:
    unified_geometry = None

# Create a result GeoDataFrame with the unified geometry
# We'll store it as a single-row GeoDataFrame to save as pickle/GeoJSON easily
result_data = {
    'plate_name': target_plate_name,
    'geometry': [unified_geometry]
}
result_gdf = gpd.GeoDataFrame(result_data, crs=gdf_boundaries.crs)

# Save the result to a pickle file
output_path = '/tmp/target_boundaries.pkl'
result_gdf.to_pickle(output_path)

# Also save as GeoJSON for the .json output requirement if needed, 
# but the instruction says "save it under /tmp using JSON, GeoJSON, or GeoDataFrame.to_pickle".
# And "Print the payload directly with print(json.dumps(dict_or_list))".
# The output name is target_boundaries.json, so we should probably provide a path to a JSON/GeoJSON file or the pickle.
# Given the constraint "Treat output names as dictionary keys even if they end in .json", 
# and "If this node produces a dataset, save it under /tmp...", we will save the GeoJSON.
geojson_path = '/tmp/target_boundaries.geojson'
result_gdf.to_file(geojson_path, driver='GeoJSON')

# Prepare the checkpoint output
result = {
    "target_boundaries.json": geojson_path,
    "unified_geometry_type": str(type(unified_geometry).__name__) if unified_geometry else "None",
    "segment_count": len(filtered_boundaries)
}

print(json.dumps(result))