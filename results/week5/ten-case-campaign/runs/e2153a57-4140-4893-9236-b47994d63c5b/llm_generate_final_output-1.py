import json
import geopandas as gpd
import pandas as pd
from datetime import datetime, timezone

# Load the checkpoint from the previous node to get the calculated data
with open('/tmp/checkpoint.json', 'r') as f:
    checkpoint = json.load(f)

# Retrieve the data from the previous node's output
distances_info = checkpoint.get('distances_calculated.json')
if not distances_info:
    raise ValueError("Missing 'distances_calculated.json' in previous checkpoint")

# The previous node saved the highest magnitude event details directly in the checkpoint
highest_mag_event = distances_info.get('highest_magnitude_event')
if not highest_mag_event:
    raise ValueError("Highest magnitude event details not found in previous checkpoint")

# Extract required fields
event_id = highest_mag_event.get('id')
place = highest_mag_event.get('place')
raw_time = highest_mag_event.get('time')
magnitude = highest_mag_event.get('mag')
original_lat = highest_mag_event.get('original_latitude')
original_lon = highest_mag_event.get('original_longitude')
distance_km_raw = highest_mag_event.get('distance_km')

# Validate and process fields
if event_id is None or place is None or raw_time is None or magnitude is None:
    raise ValueError("Missing required fields in highest magnitude event data")

if original_lat is None or original_lon is None:
    raise ValueError("Missing original coordinates")

if distance_km_raw is None:
    raise ValueError("Missing calculated distance")

# Convert time: Unix milliseconds to ISO 8601 UTC string
# Handle potential numpy types by converting to float first
time_ms = float(raw_time)
time_sec = time_ms / 1000.0
dt = datetime.fromtimestamp(time_sec, tz=timezone.utc)
time_iso = dt.strftime('%Y-%m-%dT%H:%M:%SZ')

# Round distance to 2 decimal places
distance_km_rounded = round(float(distance_km_raw), 2)

# Validate latitude and longitude ranges
if not (-90 <= original_lat <= 90):
    raise ValueError(f"Invalid latitude: {original_lat}")
if not (-180 <= original_lon <= 180):
    raise ValueError(f"Invalid longitude: {original_lon}")

# Construct the final JSON object
final_answer = {
    "id": event_id,
    "place": place,
    "time": time_iso,
    "magnitude": float(magnitude),
    "latitude": float(original_lat),
    "longitude": float(original_lon),
    "distance_km": distance_km_rounded
}

# Write to /root/answer.json
output_path = '/root/answer.json'
with open(output_path, 'w') as f:
    json.dump(final_answer, f, indent=2)

# Print the final checkpoint confirming the write operation
print(json.dumps({"artifact_path": output_path, "content": final_answer}))