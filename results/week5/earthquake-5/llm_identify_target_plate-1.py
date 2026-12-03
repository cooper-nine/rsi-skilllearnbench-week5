import geopandas as gpd
import pandas as pd
import json

# Load the prepared geodataframes from the previous checkpoint
checkpoint_path = "/tmp/checkpoint.json"
with open(checkpoint_path, "r") as f:
    prev_checkpoint = json.load(f)

input_pkl_path = prev_checkpoint["prepared_geodataframes"]["prepared_geodataframes"]
data_dict = pd.read_pickle(input_pkl_path)

gdf_earthquakes = data_dict["earthquakes"]
gdf_plates = data_dict["plates"]

# Ensure both GeoDataFrames have the same CRS (should be EPSG:4326 based on previous node)
# But good practice to ensure alignment
if gdf_earthquakes.crs != gdf_plates.crs:
    gdf_earthquakes = gdf_earthquakes.to_crs(gdf_plates.crs)

# Perform spatial join: earthquakes (left) within plates (right)
# Using predicate 'within' as requested: assigns each earthquake to the plate polygon it falls inside
joined_gdf = gpd.sjoin(gdf_earthquakes, gdf_plates, how="inner", predicate="within")

# Check if any earthquakes were matched
if len(joined_gdf) == 0:
    # Fallback or error handling if no matches found, though problem implies there will be matches
    # Selecting first plate arbitrarily if no matches, but typically this means data issue.
    # Based on instructions, we count per plate. If 0, max is 0.
    plate_counts = pd.Series(dtype=int)
else:
    # Identify the column name for the plate name in the plates GeoDataFrame
    # From schema: PB2002_plates.json has properties ["Code", "LAYER", "PlateName"]
    # The previous node loaded this directly, so columns should be 'Code', 'LAYER', 'PlateName'
    # We need to find which column holds the unique plate identifier/name. 
    # Usually 'PlateName' is the descriptive name. Let's use 'PlateName'.
    # If 'PlateName' is not present, check 'Code'.
    
    plate_name_col = None
    if "PlateName" in joined_gdf.columns:
        plate_name_col = "PlateName"
    elif "Code" in joined_gdf.columns:
        plate_name_col = "Code"
    else:
        # Fallback to index or first available geometry-related col? 
        # Unlikely given schema.
        plate_name_col = joined_gdf.columns[-1] # Safe fallback

    # Count earthquakes per plate
    counts = joined_gdf[plate_name_col].value_counts()
    
    # Selection criterion: 'Plate with the maximum count of contained earthquakes'
    # If tie, select the first one encountered. value_counts() sorts by count desc, then by value asc (usually).
    # To strictly follow "first one encountered" in case of tie without relying on sort stability of values:
    # We can group and get the max count, then filter and take the first.
    
    max_count = counts.max()
    candidates = counts[counts == max_count]
    
    # "Select the first one encountered"
    # Since value_counts returns a Series sorted by count, the order among ties depends on the secondary sort key (the index/plate name).
    # To interpret "first one encountered" as the first one appearing in the original dataset order or just the first in the sorted list?
    # Usually in these tasks, "first one encountered" in a tie-breaking scenario for a simple aggregation implies taking the top result from the standard aggregation sort, 
    # OR iterating through the plates in their original order and picking the first that hits the max.
    # Given the simplicity, taking the index of the first element of the filtered candidates (which preserves the order from value_counts) is standard.
    # However, value_counts sorts by count descending. The order of ties is determined by the values themselves (alphabetical usually).
    # If strict "order of appearance in input" is needed, we'd need to groupby and apply head(1). 
    # But "first one encountered" often just means `idxmax()` behavior or the top of the sorted list.
    # Let's stick to the top of the `value_counts` result for the max count group, which is deterministic.
    
    target_plate_name = candidates.index[0]
    earthquake_count = int(max_count)

    # Construct output
    result = {
        "target_plate_name": target_plate_name,
        "earthquake_count": earthquake_count,
        "selection_criterion": "Plate with the maximum count of contained earthquakes"
    }

print(json.dumps(result))