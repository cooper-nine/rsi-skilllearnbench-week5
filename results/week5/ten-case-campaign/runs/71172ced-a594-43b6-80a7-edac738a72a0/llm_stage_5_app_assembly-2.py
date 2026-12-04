import os
import json
import shutil

def main():
    # Read previous checkpoints to get paths and verify assets
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoint = json.load(f)
    
    assets_info = checkpoint.get('checkpoint-assets-ready', {})
    styles_info = checkpoint.get('checkpoint-styles-complete', {})
    viz_info = checkpoint.get('checkpoint-visualization-code', {})
    
    output_dir = '/root/output'
    js_dir = os.path.join(output_dir, 'js')
    css_dir = os.path.join(output_dir, 'css')
    data_dir = os.path.join(output_dir, 'data')
    
    # Ensure directories exist
    for d in [js_dir, css_dir, data_dir]:
        os.makedirs(d, exist_ok=True)
    
    # 1. Copy D3 library from /tmp to output/js if not already there or source is different
    d3_src = '/tmp/d3.v6.min.js'
    d3_dst = os.path.join(js_dir, 'd3.v6.min.js')
    if os.path.exists(d3_src):
        if not os.path.exists(d3_dst) or os.path.realpath(d3_src) != os.path.realpath(d3_dst):
            shutil.copy2(d3_src, d3_dst)
    
    # 2. Ensure style.css exists (it should be in css_dir from previous step)
    css_src = styles_info.get('css_path', os.path.join(css_dir, 'style.css'))
    css_dst = os.path.join(css_dir, 'style.css')
    if os.path.exists(css_src) and os.path.realpath(css_src) != os.path.realpath(css_dst):
        shutil.copy2(css_src, css_dst)
    elif not os.path.exists(css_dst) and os.path.exists(css_src):
        # Same file case handled by existence check
        pass
    
    # 3. Ensure visualization.js exists
    viz_src = viz_info.get('visualization_js_path', '')
    viz_dst = os.path.join(js_dir, 'visualization.js')
    if viz_src and os.path.exists(viz_src):
        if os.path.realpath(viz_src) != os.path.realpath(viz_dst):
            shutil.copy2(viz_src, viz_dst)
    
    # 4. Copy input data to output/data
    # Source data paths from original task
    src_tsv = '/root/data/stock-descriptions.tsv'
    src_stock_dir = '/root/data/indiv-stock'
    
    if os.path.exists(src_tsv):
        shutil.copy2(src_tsv, os.path.join(data_dir, 'stock-descriptions.tsv'))
    
    if os.path.exists(src_stock_dir) and os.path.isdir(src_stock_dir):
        # Copy individual stock files
        for fname in os.listdir(src_stock_dir):
            src_f = os.path.join(src_stock_dir, fname)
            dst_f = os.path.join(data_dir, fname)
            if os.path.isfile(src_f):
                shutil.copy2(src_f, dst_f)
    
    # 5. Assemble index.html
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Market Visualization</title>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
    <div class="container">
        <!-- Left: Bubble Chart -->
        <div id="visualization-container">
            <svg id="chart-svg"></svg>
            <div id="legend-container"></div>
        </div>
        
        <!-- Right: Data Table -->
        <div id="table-container">
            <table id="stock-table">
                <thead>
                    <tr>
                        <th>Ticker</th>
                        <th>Full Name</th>
                        <th>Sector</th>
                        <th>Market Cap</th>
                    </tr>
                </thead>
                <tbody></tbody>
            </table>
        </div>
    </div>

    <!-- Tooltip -->
    <div id="tooltip"></div>

    <!-- Scripts -->
    <script src="js/d3.v6.min.js"></script>
    <script src="js/visualization.js"></script>
    <script>
        // Initialize visualization when DOM is ready
        document.addEventListener('DOMContentLoaded', function() {
            initVisualization('data/stock-descriptions.tsv', 'data');
        });
    </script>
</body>
</html>
"""
    
    index_path = os.path.join(output_dir, 'index.html')
    with open(index_path, 'w') as f:
        f.write(html_content)
    
    # Verify all required files exist
    required_files = [
        index_path,
        os.path.join(js_dir, 'd3.v6.min.js'),
        os.path.join(js_dir, 'visualization.js'),
        os.path.join(css_dir, 'style.css'),
        os.path.join(data_dir, 'stock-descriptions.tsv')
    ]
    
    all_exist = all(os.path.exists(f) for f in required_files)
    
    result = {
        "index_html": index_path,
        "d3_js": os.path.join(js_dir, 'd3.v6.min.js'),
        "visualization_js": os.path.join(js_dir, 'visualization.js'),
        "style_css": os.path.join(css_dir, 'style.css'),
        "data_dir": data_dir,
        "all_files_created": all_exist
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()