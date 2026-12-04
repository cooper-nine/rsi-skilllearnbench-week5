import os
import shutil
import json

def main():
    # Define paths
    src_d3 = "/tmp/d3.v6.min.js"
    dst_js_dir = "/root/output/js"
    dst_css_dir = "/root/output/css"
    dst_data_dir = "/root/output/data"
    
    # Ensure directory structure exists
    os.makedirs(dst_js_dir, exist_ok=True)
    os.makedirs(dst_css_dir, exist_ok=True)
    os.makedirs(dst_data_dir, exist_ok=True)
    
    # Copy D3 library
    if os.path.exists(src_d3):
        shutil.copy2(src_d3, os.path.join(dst_js_dir, "d3.v6.min.js"))
    else:
        raise FileNotFoundError(f"D3 library not found at {src_d3}")
    
    # Create empty template files
    style_path = os.path.join(dst_css_dir, "style.css")
    viz_path = os.path.join(dst_js_dir, "visualization.js")
    
    # Write empty files (or minimal placeholders if preferred, but task says "empty template files")
    with open(style_path, 'w') as f:
        f.write("/* Styles for visualization */\n")
        
    with open(viz_path, 'w') as f:
        f.write("// Visualization logic using D3 v6\n")
    
    # Prepare checkpoint output
    result = {
        "d3_library": os.path.join(dst_js_dir, "d3.v6.min.js"),
        "css_template": style_path,
        "js_template": viz_path,
        "directories": [dst_js_dir, dst_css_dir, dst_data_dir]
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()