import os
import json

def main():
    # Read previous checkpoints to get paths
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoint = json.load(f)
    
    viz_info = checkpoint.get('checkpoint-visualization-code', {})
    css_dir = viz_info.get('css_directory', '/root/output/css')
    
    # Ensure CSS directory exists
    os.makedirs(css_dir, exist_ok=True)
    
    # Define the CSS content
    css_content = """
/* Global Layout */
body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    margin: 0;
    padding: 20px;
    background-color: #f5f5f5;
    color: #333;
}

.container {
    display: flex;
    flex-direction: row;
    gap: 20px;
    max-width: 1400px;
    margin: 0 auto;
    align-items: flex-start;
}

/* Visualization Container (Left Side) */
#visualization-container {
    flex: 2;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    padding: 10px;
    position: relative;
    /* Ensure SVG fits without clipping force simulation */
    min-height: 600px;
    overflow: visible; 
}

svg {
    display: block;
    margin: 0 auto;
    /* Allow overflow for force simulation nodes near edges */
    overflow: visible;
}

/* Data Table Container (Right Side) */
#table-container {
    flex: 1;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    padding: 15px;
    max-height: 80vh;
    overflow-y: auto;
    min-width: 300px;
}

table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
}

thead th {
    position: sticky;
    top: 0;
    background: #f8f9fa;
    text-align: left;
    padding: 10px;
    border-bottom: 2px solid #dee2e6;
    z-index: 10;
}

tbody td {
    padding: 8px 10px;
    border-bottom: 1px solid #eee;
    cursor: pointer;
    /* Ensure no text truncation */
    white-space: normal;
    word-wrap: break-word;
    max-width: 200px;
}

tbody tr:hover {
    background-color: #f1f3f5;
}

/* Selected State Highlighting */
.selected {
    background-color: #e3f2fd !important;
    stroke: #0d47a1 !important;
    stroke-width: 3px !important;
}

/* Bubble Chart Nodes */
.stock-node {
    transition: opacity 0.2s, stroke-width 0.2s;
    cursor: pointer;
}

.stock-node:hover {
    opacity: 0.8;
    stroke-width: 2.5px;
}

.etf-node {
    opacity: 0.7;
}

/* Tooltip Styling */
#tooltip {
    position: absolute;
    padding: 10px;
    background: rgba(0, 0, 0, 0.85);
    color: #fff;
    border-radius: 4px;
    font-size: 12px;
    pointer-events: none; /* Prevent mouse interference */
    opacity: 0; /* Hidden by default */
    transition: opacity 0.2s ease-in-out;
    z-index: 1000;
    max-width: 250px;
    /* Ensure tooltip text doesn't truncate */
    white-space: normal;
    word-wrap: break-word;
    line-height: 1.4;
}

#tooltip.visible {
    opacity: 1;
}

#tooltip strong {
    display: block;
    margin-bottom: 4px;
    font-size: 14px;
    color: #ffd700;
}

/* Sector Legend */
#legend-container {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    padding: 10px;
    background: #fafafa;
    border-top: 1px solid #eee;
    margin-top: 10px;
    justify-content: center;
}

.legend-item {
    display: flex;
    align-items: center;
    font-size: 13px;
    background: white;
    padding: 4px 8px;
    border-radius: 4px;
    border: 1px solid #eee;
}

.legend-color {
    width: 16px;
    height: 16px;
    border-radius: 50%;
    margin-right: 8px;
    border: 1px solid rgba(0,0,0,0.1);
    flex-shrink: 0;
}

.legend-item span {
    white-space: nowrap;
}

/* Responsive adjustments */
@media (max-width: 900px) {
    .container {
        flex-direction: column;
    }
    #table-container {
        max-height: 400px;
    }
}
"""
    
    # Write the style.css file
    css_path = os.path.join(css_dir, "style.css")
    with open(css_path, 'w') as f:
        f.write(css_content.strip())
    
    # Prepare output payload
    result = {
        "css_path": css_path,
        "css_directory": css_dir
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()