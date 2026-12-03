import json
import pandas as pd
import geopandas as gpd
from datetime import datetime, timezone

# Load the earthquakes with distances from the previous checkpoint
input_path = "/tmp/earthquakes_with_distances.pkl"
gdf = pd.read_pickle(input_path)

# Ensure it is a GeoDataFrame
if not isinstance(gdf, gpd.GeoDataFrame):
    if 'geometry' in gdf.columns:
        gdf = gpd.GeoDataFrame(gdf, geometry='geometry')
    else:
        raise ValueError("Loaded data is not a GeoDataFrame and lacks geometry column.")

# Set CRS if missing (should be EPSG:4326 based on previous steps)
if gdf.crs is None:
    gdf.set_crs("EPSG:4326", inplace=True)

# Identify the earthquake with the maximum distance_km
idx_max = gdf['distance_km'].idxmax()
max_eq = gdf.loc[idx_max]

# Extract required fields
eq_id = max_eq['id']
place = max_eq['properties']['place'] if isinstance(max_eq['properties'], dict) else max_eq.get('place', '')
magnitude = max_eq['properties']['mag'] if isinstance(max_eq['properties'], dict) else max_eq.get('mag', 0.0)

# Handle time conversion: USGS time is in milliseconds since epoch
time_ms = max_eq['properties']['time'] if isinstance(max_eq['properties'], dict) else max_eq.get('time', 0)
# Convert to float to handle numpy types, then to seconds
time_sec = float(time_ms) / 1000.0
dt = datetime.fromtimestamp(time_sec, tz=timezone.utc)
iso_time = dt.strftime('%Y-%m-%dT%H:%M:%SZ')

# Extract coordinates from geometry (Point)
# Geometry is in EPSG:4326, so x=longitude, y=latitude
longitude = max_eq.geometry.x
latitude = max_eq.geometry.y

# Round distance to 2 decimal places
distance_km = round(float(max_eq['distance_km']), 2)

# Validate ranges
if not (-90 <= latitude <= 90):
    raise ValueError(f"Invalid latitude: {latitude}")
if not (-180 <= longitude <= 180):
    raise ValueError(f"Invalid longitude: {longitude}")

# Construct the final JSON object
result = {
    "id": eq_id,
    "place": place,
    "time": iso_time,
    "magnitude": magnitude,
    "latitude": latitude,
    "longitude": longitude,
    "distance_km": distance_km
}

# Write to /root/answer.json
output_file = "/root/answer.json"
with open(output_file, 'w') as f:
    json.dump(result, f, indent=2)

# Print final checkpoint
checkpoint_msg = {
    "selected_id": eq_id,
    "distance_km": distance_km,
    "output_path": output_file
}
print(json.dumps(checkpoint_msg))