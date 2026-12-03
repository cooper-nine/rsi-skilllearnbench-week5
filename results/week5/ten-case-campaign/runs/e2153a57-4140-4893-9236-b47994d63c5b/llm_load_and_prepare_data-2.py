import geopandas as gpd
import json
from shapely.geometry import Point, shape

# Load earthquakes GeoJSON manually to preserve top-level 'id'
with open('/root/earthquakes_2024.json', 'r') as f:
    eq_data = json.load(f)

eq_rows = []
for feature in eq_data.get('features', []):
    row = {}
    # Preserve top-level id
    if 'id' in feature:
        row['id'] = feature['id']
    # Add properties
    props = feature.get('properties', {})
    for k, v in props.items():
        row[k] = v
    # Extract geometry
    geom_dict = feature.get('geometry')
    if geom_dict:
        geom = shape(geom_dict)
        # Handle Point with possible depth (3 coords)
        if geom.geom_type == 'Point':
            coords = list(geom.coords)[0]
            if len(coords) >= 2:
                lon, lat = coords[0], coords[1]
                geom = Point(lon, lat)
        row['geometry'] = geom
    else:
        row['geometry'] = None
    eq_rows.append(row)

gdf_eq = gpd.GeoDataFrame(eq_rows, geometry='geometry')
if gdf_eq.crs is None:
    gdf_eq.set_crs(epsg=4326, inplace=True)
else:
    gdf_eq = gdf_eq.to_crs(epsg=4326)

# Remove invalid geometries
gdf_eq = gdf_eq[gdf_eq.geometry.notna() & gdf_eq.geometry.is_valid]

# Load boundaries
gdf_boundaries = gpd.read_file('/root/PB2002_boundaries.json')
if gdf_boundaries.crs is None:
    gdf_boundaries.set_crs(epsg=4326, inplace=True)
else:
    gdf_boundaries = gdf_boundaries.to_crs(epsg=4326)
gdf_boundaries = gdf_boundaries[gdf_boundaries.geometry.notna() & gdf_boundaries.geometry.is_valid]

# Load plates
gdf_plates = gpd.read_file('/root/PB2002_plates.json')
if gdf_plates.crs is None:
    gdf_plates.set_crs(epsg=4326, inplace=True)
else:
    gdf_plates = gdf_plates.to_crs(epsg=4326)
gdf_plates = gdf_plates[gdf_plates.geometry.notna() & gdf_plates.geometry.is_valid]

# Verify counts
eq_count = len(gdf_eq)
bound_count = len(gdf_boundaries)
plate_count = len(gdf_plates)

# Save to pickle
eq_path = '/tmp/earthquakes_prepared.pkl'
bound_path = '/tmp/boundaries_prepared.pkl'
plate_path = '/tmp/plates_prepared.pkl'

gdf_eq.to_pickle(eq_path)
gdf_boundaries.to_pickle(bound_path)
gdf_plates.to_pickle(plate_path)

# Output checkpoint
result = {
    "earthquakes_path": eq_path,
    "boundaries_path": bound_path,
    "plates_path": plate_path,
    "counts": {
        "earthquakes": eq_count,
        "boundaries": bound_count,
        "plates": plate_count
    },
    "crs": "EPSG:4326"
}

print(json.dumps(result))