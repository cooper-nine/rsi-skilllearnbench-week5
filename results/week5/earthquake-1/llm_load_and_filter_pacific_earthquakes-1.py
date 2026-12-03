import json
import geopandas as gpd
from shapely.geometry import Point

# Load earthquake data
with open('/root/earthquakes_2024.json', 'r') as f:
    eq_data = json.load(f)

# Load plate boundary polygons
plates_gdf = gpd.read_file('/root/PB2002_plates.json')

# Identify Pacific plate polygon
pacific_plate = plates_gdf[
    (plates_gdf['PlateName'] == 'Pacific') | (plates_gdf['Code'] == 'PA')
]

if len(pacific_plate) == 0:
    raise ValueError("Pacific plate not found in PB2002_plates.json")

# Combine all Pacific plate geometries into one
pacific_geometry = pacific_plate.geometry.unary_union

# Create GeoDataFrame for earthquakes
features = eq_data.get('features', [])
if not features:
    raise ValueError("No earthquake features found in input data")

earthquake_records = []
for feature in features:
    geom = feature.get('geometry')
    if geom and geom.get('type') == 'Point':
        coords = geom.get('coordinates', [])
        if len(coords) >= 2:
            lon, lat = coords[0], coords[1]
            record = {
                'id': feature.get('id'),
                'properties': feature.get('properties', {}),
                'geometry': Point(lon, lat)
            }
            earthquake_records.append(record)

if not earthquake_records:
    raise ValueError("No valid earthquake points found")

earthquakes_gdf = gpd.GeoDataFrame(
    earthquake_records,
    geometry='geometry',
    crs="EPSG:4326"
)

# Filter earthquakes within Pacific plate
pacific_earthquakes = earthquakes_gdf[earthquakes_gdf.within(pacific_geometry)].copy()

count = len(pacific_earthquakes)

# Save filtered earthquakes to pickle (GeoDataFrame)
output_path = '/tmp/pacific_earthquakes.pkl'
pacific_earthquakes.to_pickle(output_path)

# Prepare checkpoint output
checkpoint_output = {
    "path": output_path,
    "count": count,
    "description": "Earthquakes within Pacific plate boundary"
}

print(json.dumps(checkpoint_output))