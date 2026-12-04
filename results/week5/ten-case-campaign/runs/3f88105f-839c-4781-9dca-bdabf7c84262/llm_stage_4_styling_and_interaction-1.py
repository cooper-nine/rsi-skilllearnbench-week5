import os
import json

def main():
    # Read previous checkpoints to get context
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoints = json.load(f)
    
    # Define the CSS content based on requirements
    css_content = """/* Main Layout */
body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    margin: 0;
    padding: 20px;
    background-color: #f5f5f5;
    color: #333;
}

h1 {
    text-align: center;
    margin-bottom: 30px;
}

/* Flex Container for Chart and Table */
.container {
    display: flex;
    flex-direction: row;
    gap: 30px;
    max-width: 1400px;
    margin: 0 auto;
    align-items: flex-start;
}

.chart-container {
    flex: 1;
    background: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    position: relative;
    min-width: 600px;
}

.table-container {
    flex: 1;
    background: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    max-height: 600px;
    overflow-y: auto;
    min-width: 400px;
}

/* Tooltip Styles */
#tooltip {
    position: absolute;
    padding: 10px;
    background: rgba(0, 0, 0, 0.85);
    color: white;
    border-radius: 4px;
    font-size: 12px;
    pointer-events: none;
    opacity: 0;
    transition: opacity 0.2s ease-in-out;
    z-index: 1000;
    max-width: 250px;
    line-height: 1.4;
    white-space: normal;
    word-wrap: break-word;
}

#tooltip.visible {
    opacity: 1;
}

/* Legend Styles */
#legend {
    margin-top: 20px;
    display: flex;
    flex-wrap: wrap;
    gap: 15px;
    justify-content: center;
}

#legend div {
    display: flex;
    align-items: center;
    font-size: 13px;
    white-space: nowrap;
}

#legend span {
    width: 14px;
    height: 14px;
    display: inline-block;
    margin-right: 6px;
    border-radius: 3px;
    border: 1px solid #ddd;
}

/* Table Styles */
table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
}

thead {
    position: sticky;
    top: 0;
    background-color: #f8f9fa;
    z-index: 10;
    box-shadow: 0 1px 2px rgba(0,0,0,0.05);
}

th {
    text-align: left;
    padding: 12px 10px;
    font-weight: 600;
    color: #555;
    border-bottom: 2px solid #dee2e6;
    white-space: nowrap;
}

td {
    padding: 10px;
    border-bottom: 1px solid #eee;
    white-space: nowrap;
    overflow: visible;
    text-overflow: clip;
}

tbody tr {
    cursor: pointer;
    transition: background-color 0.15s ease;
}

tbody tr:hover {
    background-color: #f1f3f5;
}

tbody tr.highlighted {
    background-color: #e3f2fd;
    font-weight: 600;
}

tbody tr.highlighted td {
    border-left: 3px solid #2196f3;
}

/* Bubble/Circle Styles */
circle {
    transition: stroke-width 0.2s ease, stroke 0.2s ease;
    cursor: pointer;
}

circle:hover {
    stroke: #000 !important;
    stroke-width: 3px !important;
    filter: drop-shadow(0 2px 3px rgba(0,0,0,0.3));
}

circle.selected {
    stroke: #ff0000 !important;
    stroke-width: 4px !important;
    filter: drop-shadow(0 2px 4px rgba(0,0,0,0.4));
}

/* Text Labels - No Truncation */
text {
    pointer-events: none;
    user-select: none;
    white-space: normal;
    overflow: visible;
}

/* Ensure full text display in table cells */
td, th {
    white-space: nowrap;
    overflow: visible;
    text-overflow: clip;
}

/* Responsive adjustments */
@media (max-width: 1024px) {
    .container {
        flex-direction: column;
    }
    
    .chart-container, .table-container {
        min-width: 100%;
    }
}
"""

    # Write the CSS file
    output_path = '/root/output/css/style.css'
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w') as f:
        f.write(css_content)
    
    # Output checkpoint
    result = {
        "css_stylesheet": output_path,
        "styles_applied": [
            "flex_container_layout",
            "tooltip_absolute_positioning",
            "tooltip_opacity_transitions",
            "tooltip_pointer_events_none",
            "legend_flex_wrapped",
            "legend_color_swatch_labels",
            "table_sticky_headers",
            "table_row_hover_effects",
            "table_highlighted_class",
            "bubble_stroke_hover",
            "bubble_selected_class",
            "no_text_truncation"
        ]
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()