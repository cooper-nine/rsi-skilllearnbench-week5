import os
import json
import shutil

def main():
    output_base = "/root/output"
    data_src = "/root/data"
    data_dst = os.path.join(output_base, "data")
    
    # Verify and copy data directory
    if not os.path.exists(data_dst):
        if os.path.exists(data_src):
            shutil.copytree(data_src, data_dst)
        else:
            raise FileNotFoundError(f"Source data not found at {data_src}")
    
    # Required paths to verify
    required_files = [
        os.path.join(output_base, "index.html"),
        os.path.join(output_base, "js", "d3.v6.min.js"),
        os.path.join(output_base, "js", "visualization.js"),
        os.path.join(output_base, "css", "style.css")
    ]
    
    missing = []
    for path in required_files:
        if not os.path.exists(path):
            missing.append(path)
            
    if missing:
        raise FileNotFoundError(f"Missing required files: {missing}")
    
    # Verify data copy
    if not os.path.exists(os.path.join(data_dst, "stock-descriptions.csv")):
        raise FileNotFoundError("stock-descriptions.csv not found in output data directory")
    if not os.path.exists(os.path.join(data_dst, "indiv-stock")):
        raise FileNotFoundError("indiv-stock directory not found in output data directory")
    
    # Read HTML to verify self-contained nature (no external CDN links)
    with open(os.path.join(output_base, "index.html"), 'r') as f:
        html_content = f.read()
    
    if "https://" in html_content or "http://" in html_content:
        # Check if it's a CDN link for D3 which should be local
        if "cdn.jsdelivr.net" in html_content or "unpkg.com" in html_content:
            raise ValueError("HTML contains external network dependencies (CDN links)")
    
    # Verify legend is a div element
    if '<div id="legend">' not in html_content:
        raise ValueError("Legend is not implemented as a div element with id='legend'")
    
    # Verify no text truncation CSS (text-overflow: ellipsis)
    css_path = os.path.join(output_base, "css", "style.css")
    with open(css_path, 'r') as f:
        css_content = f.read()
    
    if "text-overflow: ellipsis" in css_content:
        raise ValueError("CSS contains text truncation rules")
    
    # All checks passed
    result = {
        "status": "success",
        "files_verified": [
            "/root/output/index.html",
            "/root/output/js/d3.v6.min.js",
            "/root/output/js/visualization.js",
            "/root/output/css/style.css",
            "/root/output/data/"
        ],
        "self_contained": True,
        "legend_div_present": True,
        "no_truncation": True,
        "artifact_path": "/root/output"
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()