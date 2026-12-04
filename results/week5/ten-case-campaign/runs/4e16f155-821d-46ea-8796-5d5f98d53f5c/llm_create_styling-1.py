import json
import os

def main():
    # Read previous checkpoints to get context (though not strictly needed for static CSS generation)
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoints = json.load(f)
    
    # Ensure output directory exists
    output_css_dir = '/root/output/css'
    os.makedirs(output_css_dir, exist_ok=True)
    
    # Define the CSS content based on requirements
    css_content = """/* Global Styles */
body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    margin: 0;
    padding: 20px;
    background-color: #f5f5f5;
    color: #333;
}

/* Main Layout: Side-by-side */
.container {
    display: flex;
    flex-direction: row;
    gap: 20px;
    max-width: 1600px;
    margin: 0 auto;
    background: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.visualization-panel {
    flex: 2;
    min-width: 600px;
    position: relative;
}

.data-panel {
    flex: 1;
    min-width: 300px;
    display: flex;
    flex-direction: column;
    gap: 20px;
}

/* Tooltip Styles */
#tooltip {
    position: absolute;
    padding: 10px;
    background: rgba(0, 0, 0, 0.85);
    color: #fff;
    border-radius: 4px;
    pointer-events: none; /* Prevent mouse interference */
    opacity: 0;
    transition: opacity 0.2s ease-in-out;
    z-index: 1000;
    font-size: 14px;
    line-height: 1.4;
    max-width: 250px;
    box-shadow: 0 4px 6px rgba(0,0,0,0.3);
}

#tooltip.visible {
    opacity: 1;
}

/* Data Table Styles */
.data-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
    table-layout: fixed; /* Ensures consistent column widths */
}

.data-table th, .data-table td {
    padding: 8px 12px;
    text-align: left;
    border-bottom: 1px solid #ddd;
    overflow: hidden; /* Contain content */
    text-overflow: ellipsis; /* Fallback if absolutely necessary, but we prefer wrapping */
    white-space: normal; /* Allow text wrapping to prevent truncation */
    word-wrap: break-word; /* Break long words if needed */
}

.data-table th {
    background-color: #f8f9fa;
    font-weight: 600;
    position: sticky;
    top: 0;
    z-index: 10;
}

.data-table tbody tr {
    cursor: pointer;
    transition: background-color 0.2s;
}

.data-table tbody tr:hover {
    background-color: #f1f1f1;
}

/* Selected/Highlighted State for Table Rows */
.data-table tbody tr.selected,
.data-table tbody tr.highlighted {
    background-color: #e0e0e0 !important;
    font-weight: 500;
    border-left: 4px solid #333;
}

/* Bubble Chart SVG Styles */
svg {
    display: block;
    margin: 0 auto;
    background-color: #fafafa;
    border-radius: 4px;
    border: 1px solid #eee;
}

circle {
    transition: all 0.2s ease;
    vector-effect: non-scaling-stroke;
}

/* Selected/Highlighted State for SVG Circles */
circle.selected,
circle.highlighted {
    stroke: #000 !important;
    stroke-width: 3px !important;
    filter: drop-shadow(0px 2px 3px rgba(0,0,0,0.3));
}

/* Text within bubbles (if labels were added, ensuring no truncation) */
.bubble-label {
    font-size: 10px;
    fill: #fff;
    text-anchor: middle;
    dominant-baseline: middle;
    pointer-events: none;
    white-space: normal;
}

/* Legend Styles */
#legend-container {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    padding: 10px;
    background: #f8f9fa;
    border-radius: 4px;
    border: 1px solid #eee;
}

.legend-item {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 13px;
    background: white;
    padding: 4px 8px;
    border-radius: 12px;
    border: 1px solid #ddd;
    white-space: nowrap;
}

.legend-color {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    display: inline-block;
    border: 1px solid rgba(0,0,0,0.1);
}

/* Responsive adjustments */
@media (max-width: 900px) {
    .container {
        flex-direction: column;
    }
    .visualization-panel, .data-panel {
        min-width: 100%;
    }
}
"""

    # Write the CSS file
    css_path = os.path.join(output_css_dir, 'style.css')
    with open(css_path, 'w') as f:
        f.write(css_content)
    
    # Prepare checkpoint payload
    result = {
        "styles_css_path": css_path
    }
    
    # Print the result as JSON
    print(json.dumps(result))

if __name__ == '__main__':
    main()