import os
import json
import shutil

def main():
    # Define paths
    source_d3 = "/tmp/d3.v6.min.js"
    output_base = "/root/output"
    output_js = os.path.join(output_base, "js")
    output_css = os.path.join(output_base, "css")
    output_data = os.path.join(output_base, "data")
    
    # Create required directory structure
    os.makedirs(output_js, exist_ok=True)
    os.makedirs(output_css, exist_ok=True)
    os.makedirs(output_data, exist_ok=True)
    
    # Copy D3.js library
    if os.path.exists(source_d3):
        shutil.copy2(source_d3, os.path.join(output_js, "d3.v6.min.js"))
    else:
        raise FileNotFoundError(f"Source D3 library not found at {source_d3}")
    
    # Retrieve data files from previous stage
    # The previous node saved history files in checkpoint-data-prepared/history/
    # and metadata in checkpoint-data-prepared/metadata.json
    prev_stage_dir = "checkpoint-data-prepared"
    prev_history_dir = os.path.join(prev_stage_dir, "history")
    
    if os.path.isdir(prev_history_dir):
        for filename in os.listdir(prev_history_dir):
            src_path = os.path.join(prev_history_dir, filename)
            if os.path.isfile(src_path):
                dst_path = os.path.join(output_data, filename)
                shutil.copy2(src_path, dst_path)
    
    # Also copy the metadata.json to data folder for reference if needed
    prev_metadata = os.path.join(prev_stage_dir, "metadata.json")
    if os.path.isfile(prev_metadata):
        shutil.copy2(prev_metadata, os.path.join(output_data, "metadata.json"))
    
    # Prepare output payload
    result = {
        "d3_path": os.path.join(output_js, "d3.v6.min.js"),
        "css_dir": output_css,
        "data_dir": output_data,
        "assets_ready": True
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()