import os
import json
import shutil

def main():
    # Load previous checkpoints
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoint = json.load(f)
    
    assets = checkpoint.get('checkpoint-assets-ready', {})
    viz_code = checkpoint.get('checkpoint-visualization-code', {})
    styles = checkpoint.get('checkpoint-styles-complete', {})
    
    # Define paths
    output_dir = '/root/output'
    js_dir = os.path.join(output_dir, 'js')
    css_dir = os.path.join(output_dir, 'css')
    data_dir = os.path.join(output_dir, 'data')
    
    # Ensure directories exist
    for d in [output_dir, js_dir, css_dir, data_dir]:
        os.makedirs(d, exist_ok=True)
    
    # Copy D3 library from /tmp if not already in place (based on assets_ready)
    d3_src = '/tmp/d3.v6.min.js'
    d3_dst = os.path.join(js_dir, 'd3.v6.min.js')
    if os.path.exists(d3_src):
        shutil.copy(d3_src, d3_dst)
    
    # Copy CSS if path provided and file exists
    css_src = styles.get('css_path')
    if css_src and os.path.exists(css_src):
        shutil.copy(css_src, os.path.join(css_dir, 'style.css'))
    
    # Copy JS visualization if path provided
    viz_src = viz_code.get('visualization_js_path')
    if viz_src and os.path.exists(viz_src):
        shutil.copy(viz_src, os.path.join(js_dir, 'visualization.js'))
    
    # Copy data files
    src_data_dir = '/root/data'
    if os.path.exists(src_data_dir):
        # Copy TSV
        tsv_src = os.path.join(src_data_dir, 'stock-descriptions.tsv')
        if os.path.exists(tsv_src):
            shutil.copy(tsv_src, os.path.join(data_dir, 'stock-descriptions.tsv'))
        
        # Copy indiv-stock folder
        indiv_src = os.path.join(src_data_dir, 'indiv-stock')
        if os.path.isdir(indiv_src):
            indiv_dst = os.path.join(data_dir, 'indiv-stock')
            if os.path.exists(indiv_dst):
                shutil.rmtree(indiv_dst)
            shutil.copytree(indiv_src, indiv_dst)
    
    # Generate index.html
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
        <div id="visualization-container">
            <svg id="chart-svg"></svg>
            <div id="legend-container"></div>
            <div id="tooltip"></div>
        </div>
        <div id="table-container">
            <table>
                <thead>
                    <tr>
                        <th>Ticker</th>
                        <th>Full Name</th>
                        <th>Sector</th>
                        <th>Market Cap</th>
                    </tr>
                </thead>
                <tbody id="table-body"></tbody>
            </table>
        </div>
    </div>
    
    <script src="js/d3.v6.min.js"></script>
    <script src="js/visualization.js"></script>
    <script>
        // Initialize visualization when DOM is ready
        document.addEventListener('DOMContentLoaded', function() {
            initVisualization();
        });
    </script>
</body>
</html>"""
    
    index_path = os.path.join(output_dir, 'index.html')
    with open(index_path, 'w') as f:
        f.write(html_content)
    
    # Verify files exist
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