import json
import os
import shutil

def main():
    # Define paths
    source_d3_path = '/tmp/d3.v6.min.js'
    output_js_dir = '/root/output/js'
    dest_d3_path = os.path.join(output_js_dir, 'd3.v6.min.js')
    
    # Ensure output directory exists
    os.makedirs(output_js_dir, exist_ok=True)
    
    # Verify source file exists
    if not os.path.exists(source_d3_path):
        raise FileNotFoundError(f"Source D3 library not found at {source_d3_path}")
    
    # Copy the D3 library
    shutil.copy2(source_d3_path, dest_d3_path)
    
    # Verify copy was successful
    if not os.path.exists(dest_d3_path):
        raise RuntimeError(f"Failed to copy D3 library to {dest_d3_path}")
    
    # Prepare checkpoint payload
    result = {
        "d3_library_path": dest_d3_path,
        "library_version": "v6",
        "offline_ready": True
    }
    
    # Print the result as JSON
    print(json.dumps(result))

if __name__ == '__main__':
    main()