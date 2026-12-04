import os
import json
import shutil

def main():
    # Define paths
    d3_source = "/tmp/d3.v6.min.js"
    output_base = "/root/output"
    js_dir = os.path.join(output_base, "js")
    css_dir = os.path.join(output_base, "css")
    
    d3_dest = os.path.join(js_dir, "d3.v6.min.js")
    css_dest = os.path.join(css_dir, "style.css")
    
    # Create directory structure if missing
    os.makedirs(js_dir, exist_ok=True)
    os.makedirs(css_dir, exist_ok=True)
    
    # Copy D3 library
    if os.path.exists(d3_source):
        shutil.copy2(d3_source, d3_dest)
    else:
        raise FileNotFoundError(f"D3 source not found at {d3_source}")
    
    # Define CSS content
    css_content = """/* Layout */
body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    margin: 0;
    padding: 20px;
    background-color: #f9f9f9;
}

.container {
    display: flex;
    flex-direction: row;
    gap: 20px;
    width: 100%;
    max-width: 1400px;
    margin: 0 auto;
}

/* Side-by-side layout components */
.chart-panel {
    flex: 2;
    background: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    min-width: 0; /* Allow flex shrink */
}

.table-panel {
    flex: 1;
    background: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    overflow-y: auto;
    max-height: 80vh;
    min-width: 300px;
}

/* Bubble Chart Container */
#bubble-chart {
    width: 100%;
    height: 600px;
    position: relative;
}

svg {
    width: 100%;
    height: 100%;
    display: block;
}

/* Data Table Styles */
table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
}

th, td {
    text-align: left;
    padding: 12px;
    border-bottom: 1px solid #ddd;
    white-space: normal; /* Ensure full text display */
    word-wrap: break-word; /* Handle long words */
    overflow: visible; /* Prevent truncation */
    text-overflow: clip; /* Prevent ellipsis */
}

th {
    background-color: #f4f4f4;
    font-weight: 600;
    position: sticky;
    top: 0;
    z-index: 10;
}

tr:hover {
    background-color: #f1f1f1;
}

/* Tooltip Styles */
.tooltip {
    position: absolute;
    padding: 10px 14px;
    background: rgba(0, 0, 0, 0.85);
    color: #fff;
    border-radius: 4px;
    font-size: 13px;
    pointer-events: none; /* Prevent mouse interference */
    opacity: 0; /* Hidden by default */
    transition: opacity 0.2s ease-in-out; /* Smooth fade */
    z-index: 1000;
    max-width: 300px;
    white-space: normal; /* Full text display in tooltip */
    word-wrap: break-word;
    line-height: 1.4;
    transform: translate(-50%, -100%); /* Center above cursor */
    margin-top: -10px;
}

.tooltip.visible {
    opacity: 1; /* Show when active */
}

/* Legend Div */
.legend {
    display: flex;
    flex-wrap: wrap;
    gap: 15px;
    margin-top: 15px;
    padding: 10px;
    background: #f8f8f8;
    border-radius: 4px;
    justify-content: center;
}

.legend-item {
    display: flex;
    align-items: center;
    font-size: 13px;
    color: #333;
}

.legend-color {
    width: 16px;
    height: 16px;
    border-radius: 50%;
    margin-right: 8px;
    border: 1px solid #ccc;
}

/* Highlight Classes for Synchronized Selection */
.highlight {
    stroke: #333 !important;
    stroke-width: 3px !important;
    filter: drop-shadow(0 0 4px rgba(0,0,0,0.3));
}

.selected-row {
    background-color: #e3f2fd !important;
    font-weight: 600;
}

.selected-bubble {
    stroke: #000 !important;
    stroke-width: 4px !important;
    fill-opacity: 1 !important;
}

/* Text handling overrides to prevent truncation everywhere */
* {
    text-overflow: clip !important;
    overflow: visible !important;
    white-space: normal !important;
}
"""

    # Write CSS file
    with open(css_dest, 'w', encoding='utf-8') as f:
        f.write(css_content)
    
    # Prepare output payload
    result = {
        "d3_library_path": d3_dest,
        "css_style_path": css_dest,
        "directories_created": [js_dir, css_dir]
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()