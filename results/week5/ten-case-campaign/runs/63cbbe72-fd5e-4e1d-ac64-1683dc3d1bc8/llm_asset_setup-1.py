import os
import shutil
import json

def main():
    # Define paths
    source_d3 = "/tmp/d3.v6.min.js"
    output_base = "/root/output"
    output_js = os.path.join(output_base, "js")
    output_css = os.path.join(output_base, "css")
    target_d3 = os.path.join(output_js, "d3.v6.min.js")
    
    # Create directory structure if it does not exist
    os.makedirs(output_js, exist_ok=True)
    os.makedirs(output_css, exist_ok=True)
    
    # Verify source file exists
    if not os.path.exists(source_d3):
        raise FileNotFoundError(f"Source D3 library not found at {source_d3}")
    
    # Copy the D3 library
    shutil.copy2(source_d3, target_d3)
    
    # Confirm accessibility
    if not os.path.exists(target_d3):
        raise RuntimeError(f"Failed to copy D3 library to {target_d3}")
    
    # Prepare output payload
    result = {
        "d3_path": target_d3,
        "js_dir": output_js,
        "css_dir": output_css,
        "status": "ready",
        "offline_ready": True
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()