import geopandas as gpd
import pandas as pd
import json
from shapely.geometry import Point

# Load the checkpoint from the previous node
with open('/tmp/checkpoint.json', 'r') as f:
    checkpoint = json.load(f)

# Retrieve paths from previous outputs
prepared_geo_path = checkpoint.get('prepared_geodataframes.json')
plate_counts_path = checkpoint.get('plate_counts.json')
target_boundaries_path_info = checkpoint.get('target_boundaries.json')

if not prepared_geo_path or not plate_counts_path or not target_boundaries_path_info:
    raise ValueError("Missing required previous checkpoint data")

earthquakes_path = prepared_geo_path['earthquakes_path']
boundaries_path = prepared_geo_path['boundaries_path'] # Not strictly needed if we have unified geometry, but good for CRS ref
filtered_earthquakes_path = plate_counts_path['filtered_earthquakes_path']
unified_boundary_geojson_path = target_boundaries_path_info['target_boundaries.json']

# 1. Load the filtered earthquakes (Sunda plate events)
# The previous node saved this as a pickle
gdf_earthquakes = pd.read_pickle(filtered_earthquakes_path)
if not isinstance(gdf_earthquakes, gpd.GeoDataFrame):
    gdf_earthquakes = gpd.GeoDataFrame(gdf_earthquakes, geometry='geometry', crs="EPSG:4326")

# Ensure we have the 'mag' column and it's numeric
if 'mag' not in gdf_earthquakes.columns:
    # Try to find it in properties if structure is nested (unlikely given previous node logic, but safe check)
    # Assuming previous node flattened properties based on standard workflow
    raise ValueError("Magnitude column 'mag' not found in earthquake data")

gdf_earthquakes['mag'] = pd.to_numeric(gdf_earthquakes['mag'], errors='coerce')

# 2. Load the unified boundary geometry
# The previous node saved this as a GeoJSON file containing the unified geometry
gdf_boundaries = gpd.read_file(unified_boundary_geojson_path)

# Extract the single unified geometry
if len(gdf_boundaries) == 0:
    raise ValueError("No boundary geometry found in target_boundaries.json")
unified_geometry = gdf_boundaries.iloc[0]['geometry']

# 3. Project to metric coordinate system (EPSG:4087)
METRIC_CRS = "EPSG:4087"

# Project earthquakes
gdf_earthquakes_proj = gdf_earthquakes.to_crs(METRIC_CRS)

# The unified geometry needs to be projected too. 
# We create a temporary GeoSeries/DataFrame for it to project easily
gdf_boundary_temp = gpd.GeoDataFrame([{'geometry': unified_geometry}], crs=gdf_boundaries.crs)
gdf_boundary_proj = gdf_boundary_temp.to_crs(METRIC_CRS)
projected_unified_geometry = gdf_boundary_proj.iloc[0]['geometry']

# 4. Calculate distances
# Calculate distance from each projected earthquake point to the projected unified boundary
# The .distance() method returns meters when using a metric CRS
gdf_earthquakes_proj['distance_m'] = gdf_earthquakes_proj.geometry.distance(projected_unified_geometry)
gdf_earthquakes_proj['distance_km'] = gdf_earthquakes_proj['distance_m'] / 1000.0

# 5. Select the single earthquake with the highest magnitude
# Criterion: maximum 'mag' value
if gdf_earthquakes_proj['mag'].isna().all():
    raise ValueError("No valid magnitude values found")

max_mag_row = gdf_earthquakes_proj.loc[gdf_earthquakes_proj['mag'].idxmax()]

# 6. Extract details of this specific event
# Convert the row to a dictionary, handling geometry serialization if needed
result_dict = max_mag_row.to_dict()

# Serialize geometry to GeoJSON format for JSON compatibility
if 'geometry' in result_dict:
    result_dict['geometry'] = {
        'type': result_dict['geometry'].geom_type,
        'coordinates': list(result_dict['geometry'].coords)[0] # Point has one coordinate tuple
    }

# Also include the original CRS coordinates for reference if needed, 
# but the task asks for details. The projected coordinates are in the row now.
# Let's add the original lat/lon from the unprojected dataframe for clarity
original_row = gdf_earthquakes.loc[max_mag_row.name]
result_dict['original_latitude'] = original_row.geometry.y
result_dict['original_longitude'] = original_row.geometry.x

# Prepare the output payload
# The task says: "Extract the details of this specific highest-magnitude event."
# And "Output: distances_calculated.json". 
# It implies saving the calculated dataset or just the result? 
# "Calculate the distance... From this set, select... Extract the details..."
# Usually, "distances_calculated.json" implies the dataset with distances.
# But the specific instruction "Extract the details of this specific..." suggests the final output might be just that event.
# However, the output name is "distances_calculated.json", which sounds like the full dataset with distances.
# Let's re-read carefully: "Calculate the distance... From this set, select... Extract the details..."
# If the output artifact is named "distances_calculated.json", it likely refers to the dataset with distances added.
# BUT the prompt says "Return executable Python source... Print exactly one nonempty JSON object or array."
# And "If this node produces a dataset, save it under /tmp... Print the payload directly... For a saved artifact print a JSON object with its path."
# So we should save the full dataset with distances to /tmp/distances_calculated.json (or .pkl/.geojson) and print the path.
# Wait, the instruction also says "Extract the details of this specific highest-magnitude event."
# This might mean the final printed JSON should contain the details of that event, OR the saved file should contain the dataset and we report the path.
# Given the pattern "Output: distances_calculated.json", I will save the full GeoDataFrame with distances to a file.
# And since the node description ends with "Extract the details...", I will also include the details of the max mag event in the printed checkpoint JSON alongside the path, or just the path if the file contains everything.
# Let's look at the phrasing: "From this set, select the single earthquake... Extract the details..."
# This sounds like the *result* of the node is the details of that event.
# However, the output filename is "distances_calculated.json".
# Let's compromise: Save the full dataset with distances to a file (as implied by the output name), and print a JSON object containing the path to that file AND the details of the selected event.
# Actually, looking at similar tasks, usually the output name dictates the file content.
# If the output is "distances_calculated.json", the file should contain the distances.
# The "Extract the details..." part might be an intermediate step to verify or the final answer if the output name was different.
# Let's assume the primary deliverable is the file with distances, and the "extraction" is the logical step to ensure we can identify the max mag one if needed later, or perhaps the user wants the details in the stdout?
# "Print exactly one nonempty JSON object or array."
# "For a saved artifact print a JSON object with its path."
# If I save the dataset, I print {"distances_calculated.json": "/tmp/..."}.
# If I also need to return the extracted details, I can add them as keys.
# Let's save the full dataset with distances as a GeoJSON (since it's .json) and print the path + the max event details.

output_file_path = '/tmp/distances_calculated.geojson' # Saving as GeoJSON for compatibility with .json extension requirement effectively
gdf_earthquakes_proj.to_file(output_file_path, driver='GeoJSON')

# Construct the response
response = {
    "distances_calculated.json": output_file_path,
    "highest_magnitude_event": result_dict
}

print(json.dumps(response))