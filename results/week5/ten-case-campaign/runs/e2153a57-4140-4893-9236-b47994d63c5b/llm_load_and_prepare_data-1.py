import json
import geopandas as gpd
from shapely.geometry import shape, Point
import pandas as pd

def load_geojson_as_gdf(filepath, geom_col='geometry', id_col=None):
    """
    Load a GeoJSON file into a GeoDataFrame.
    Handles FeatureCollections where 'id' might be at the feature level.
    """
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    if data['type'] != 'FeatureCollection':
        raise ValueError(f"Expected FeatureCollection in {filepath}")
    
    features = data['features']
    if not features:
        raise ValueError(f"No features found in {filepath}")
    
    rows = []
    for feat in features:
        props = feat.get('properties', {}) or {}
        geom_raw = feat.get('geometry')
        
        # Construct row from properties
        row = dict(props)
        
        # Handle top-level 'id' if present and requested
        if id_col and 'id' in feat:
            row[id_col] = feat['id']
            
        # Handle geometry
        if geom_raw:
            geom = shape(geom_raw)
            # Special handling for earthquake points if coordinates have depth
            if geom.geom_type == 'Point' and len(geom.coords[0]) > 2:
                lon, lat, *rest = geom.coords[0]
                geom = Point(lon, lat)
            row[geom_col] = geom
        else:
            row[geom_col] = None
            
        rows.append(row)
    
    gdf = gpd.GeoDataFrame(rows, geometry=geom_col)
    return gdf

# File paths
eq_path = '/root/earthquakes_2024.json'
bound_path = '/root/PB2002_boundaries.json'
plates_path = '/root/PB2002_plates.json'

# 1. Load Earthquakes
# The schema says 'id' is a top-level feature key, not in properties.
gdf_eq = load_geojson_as_gdf(eq_path, geom_col='geometry', id_col='id')

# 2. Load Boundaries
gdf_bound = load_geojson_as_gdf(bound_path, geom_col='geometry')

# 3. Load Plates
gdf_plates = load_geojson_as_gdf(plates_path, geom_col='geometry')

# Verify row counts
count_eq = len(gdf_eq)
count_bound = len(gdf_bound)
count_plates = len(gdf_plates)

if count_eq == 0 or count_bound == 0 or count_plates == 0:
    raise ValueError("One or more datasets are empty after loading.")

print(f"Loaded: Earthquakes={count_eq}, Boundaries={count_bound}, Plates={count_plates}")

# Ensure geometries are valid
# Filter out any null or invalid geometries
gdf_eq = gdf_eq[gdf_eq.geometry.notna() & gdf_eq.geometry.is_valid]
gdf_bound = gdf_bound[gdf_bound.geometry.notna() & gdf_bound.geometry.is_valid]
gdf_plates = gdf_plates[gdf_plates.geometry.notna() & gdf_plates.geometry.is_valid]

# Set CRS to EPSG:4326 if not already set
target_crs = "EPSG:4326"

if gdf_eq.crs is None:
    gdf_eq.set_crs(target_crs, inplace=True)
elif gdf_eq.crs != target_crs:
    gdf_eq = gdf_eq.to_crs(target_crs)

if gdf_bound.crs is None:
    gdf_bound.set_crs(target_crs, inplace=True)
elif gdf_bound.crs != target_crs:
    gdf_bound = gdf_bound.to_crs(target_crs)

if gdf_plates.crs is None:
    gdf_plates.set_crs(target_crs, inplace=True)
elif gdf_plates.crs != target_crs:
    gdf_plates = gdf_plates.to_crs(target_crs)

# Save the prepared GeoDataFrames
# Since we need to output a single JSON file listing the artifacts, 
# and the instruction says "save it under /tmp using JSON, GeoJSON, or GeoDataFrame.to_pickle",
# and "Print the payload directly with print(json.dumps(dict_or_list))".
# We will save each GDF as a pickle file (since GeoJSON might lose some pandas specific types or be verbose)
# Actually, the prompt says "Read pickle with pandas.read_pickle, since geopandas has no read_pickle".
# So saving as pickle is the robust way to preserve the GDF structure including CRS and geometry types.

output_paths = {
    "earthquakes": "/tmp/earthquakes_prepared.pkl",
    "boundaries": "/tmp/boundaries_prepared.pkl",
    "plates": "/tmp/plates_prepared.pkl"
}

gdf_eq.to_pickle(output_paths["earthquakes"])
gdf_bound.to_pickle(output_paths["boundaries"])
gdf_plates.to_pickle(output_paths["plates"])

# The output required is prepared_geodataframes.json
# But the runner expects us to print a JSON object with the path(s) of the saved artifact(s).
# The task output name is "prepared_geodataframes.json".
# We print a dictionary mapping the logical names to the physical paths.
result = {
    "earthquakes_path": output_paths["earthquakes"],
    "boundaries_path": output_paths["boundaries"],
    "plates_path": output_paths["plates"],
    "counts": {
        "earthquakes": int(count_eq),
        "boundaries": int(count_bound),
        "plates": int(count_plates)
    },
    "crs": target_crs
}

print(json.dumps(result))