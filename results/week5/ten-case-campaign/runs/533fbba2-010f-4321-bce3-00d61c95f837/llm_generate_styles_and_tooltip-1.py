import json
import os

def main():
    css_dir = "/root/output/css"
    css_path = os.path.join(css_dir, "style.css")
    
    os.makedirs(css_dir, exist_ok=True)
    
    css_content = """/* Layout Container */
.container {
    display: flex;
    flex-direction: row;
    width: 100%;
    height: 100vh;
    padding: 20px;
    box-sizing: border-box;
    font-family: Arial, sans-serif;
}

.chart-area {
    flex: 2;
    position: relative;
    border: 1px solid #ddd;
    background-color: #f9f9f9;
    margin-right: 20px;
    overflow: hidden;
}

.table-area {
    flex: 1;
    overflow-y: auto;
    border: 1px solid #ddd;
    background-color: #fff;
}

/* Bubble Chart SVG Area */
svg {
    width: 100%;
    height: 100%;
    display: block;
}

circle {
    cursor: pointer;
    transition: opacity 0.2s;
}

text.ticker-label {
    pointer-events: none;
    font-size: 10px;
    fill: #333;
    text-anchor: middle;
    dominant-baseline: middle;
    font-weight: bold;
}

/* Data Table Styling */
table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
}

thead {
    background-color: #f0f0f0;
    position: sticky;
    top: 0;
}

th, td {
    padding: 8px 12px;
    text-align: left;
    border-bottom: 1px solid #eee;
}

th {
    font-weight: 600;
    color: #555;
}

tr:hover {
    background-color: #f5f5f5;
}

/* Tooltip Styling */
.tooltip {
    position: absolute;
    padding: 10px;
    background-color: rgba(0, 0, 0, 0.85);
    color: #fff;
    border-radius: 6px;
    font-size: 12px;
    pointer-events: none;
    opacity: 0;
    transition: opacity 0.2s ease-in-out;
    z-index: 1000;
    max-width: 200px;
    box-shadow: 0 2px 5px rgba(0,0,0,0.2);
}

.tooltip.visible {
    opacity: 1;
}

/* Sector Legend */
.legend {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    padding: 10px;
    background-color: #fff;
    border-top: 1px solid #ddd;
    font-size: 12px;
}

.legend-item {
    display: flex;
    align-items: center;
    margin-right: 15px;
}

.legend-color {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    margin-right: 5px;
    display: inline-block;
}

/* Highlighted Class for Synchronization */
.highlighted {
    stroke: #000 !important;
    stroke-width: 2px !important;
    filter: drop-shadow(0px 0px 3px rgba(0,0,0,0.5));
}

tr.highlighted {
    background-color: #e0e0ff !important;
    font-weight: bold;
}
"""

    with open(css_path, 'w') as f:
        f.write(css_content)
    
    result = {
        "css_path": css_path,
        "status": "created"
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()