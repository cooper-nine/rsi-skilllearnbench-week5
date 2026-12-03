import json
import geopandas as gpd
import pandas as pd

# Load the filtered Pacific earthquakes from the previous checkpoint
earthquakes_path = "/tmp/pacific_earthquakes.pkl"
earthquakes_gdf = pd.read_pickle(earthquakes_path)

# Ensure it is a GeoDataFrame
if not isinstance(earthquakes_gdf, gpd.GeoDataFrame):
    # If loaded as a regular DataFrame but has geometry, convert it
    if 'geometry' in earthquakes_gdf.columns:
        earthquakes_gdf = gpd.GeoDataFrame(earthquakes_gdf, geometry='geometry')
    else:
        raise ValueError("Loaded earthquakes data is not a GeoDataFrame and lacks geometry column.")

# Load the unified Pacific plate boundary geometry from the previous checkpoint
boundary_path = "/tmp/pacific_boundary_union.pkl"
boundary_gdf = pd.read_pickle(boundary_path)

# Extract the unified boundary geometry (should be a single geometry object)
# The previous node saved it as a single-row GeoDataFrame
unified_boundary_geom = boundary_gdf.geometry.unary_union

# Define the metric coordinate system
METRIC_CRS = "EPSG:4087"

# Project the earthquake geometries to the metric coordinate system
# Note: The input earthquakes are likely in EPSG:4326 (WGS84) as per standard practice
if earthquakes_gdf.crs is None:
    earthquakes_gdf.set_crs("EPSG:4326", inplace=True)

earthquakes_proj = earthquakes_gdf.to_crs(METRIC_CRS)

# Calculate the distance from each earthquake point to the unified boundary geometry
# The .distance() method returns distances in the units of the CRS (meters for EPSG:4087)
distances_meters = earthquakes_proj.geometry.distance(unified_boundary_geom)

# Convert distances from meters to kilometers
distances_km = distances_meters / 1000.0

# Add the new column to the original (non-projected) GeoDataFrame to preserve original coordinates
# We align by index since we didn't change the order of rows
earthquakes_gdf['distance_km'] = distances_km.values

# Save the updated GeoDataFrame to a pickle file
output_path = "/tmp/earthquakes_with_distances.pkl"
earthquakes_gdf.to_pickle(output_path)

# Prepare checkpoint output
checkpoint_output = {
    "path": output_path,
    "description": "Pacific earthquakes with calculated distances to plate boundary in km",
    "count": len(earthquakes_gdf),
    "crs": str(earthquakes_gdf.crs),
    "columns": list(earthquakes_gdf.columns)
}

print(json.dumps(checkpoint_output))