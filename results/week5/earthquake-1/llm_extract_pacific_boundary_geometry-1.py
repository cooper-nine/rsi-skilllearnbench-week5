import json
import geopandas as gpd

# Load the PB2002_boundaries.json file
boundaries_gdf = gpd.read_file('/root/PB2002_boundaries.json')

# Filter boundaries to include only those involving the Pacific plate
# Check 'PlateA' or 'PlateB' for 'PA' OR 'Name' containing 'PA'
pacific_boundaries = boundaries_gdf[
    (boundaries_gdf['PlateA'] == 'PA') | 
    (boundaries_gdf['PlateB'] == 'PA') | 
    (boundaries_gdf['Name'].str.contains('PA', na=False))
].copy()

if len(pacific_boundaries) == 0:
    raise ValueError("No Pacific plate boundaries found")

# Project to metric coordinate system (EPSG:4087)
METRIC_CRS = "EPSG:4087"
pacific_boundaries_proj = pacific_boundaries.to_crs(METRIC_CRS)

# Combine all relevant boundary segments into a single geometry using .unary_union
unified_boundary_geom = pacific_boundaries_proj.geometry.unary_union

# Create a GeoDataFrame with the unified geometry for saving
# We store it as a single-row GeoDataFrame to preserve CRS and allow easy reloading
unified_gdf = gpd.GeoDataFrame(
    [{'id': 'pacific_boundary_union', 'geometry': unified_boundary_geom}],
    geometry='geometry',
    crs=METRIC_CRS
)

# Save the unified geometry to a pickle file
output_path = '/tmp/pacific_boundary_union.pkl'
unified_gdf.to_pickle(output_path)

# Prepare checkpoint output
checkpoint_output = {
    "path": output_path,
    "description": "Unified Pacific plate boundary geometry in EPSG:4087",
    "crs": METRIC_CRS,
    "segment_count": len(pacific_boundaries)
}

print(json.dumps(checkpoint_output))