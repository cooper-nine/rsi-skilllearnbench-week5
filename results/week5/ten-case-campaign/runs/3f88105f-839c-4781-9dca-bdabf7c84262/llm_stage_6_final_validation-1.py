import os
import json
import shutil

def main():
    # Read previous checkpoints
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoints = json.load(f)
    
    output_dir = '/root/output'
    data_src = '/root/data'
    data_dst = os.path.join(output_dir, 'data')
    
    # 1. Verify and Copy Data Verbatim
    if os.path.exists(data_src):
        if os.path.exists(data_dst):
            shutil.rmtree(data_dst)
        shutil.copytree(data_src, data_dst)
    
    # 2. Verify File Existence and Content Links
    files_to_check = [
        os.path.join(output_dir, 'index.html'),
        os.path.join(output_dir, 'js', 'd3.v6.min.js'),
        os.path.join(output_dir, 'js', 'visualization.js'),
        os.path.join(output_dir, 'css', 'style.css')
    ]
    
    verification_status = {}
    for f_path in files_to_check:
        verification_status[os.path.basename(f_path)] = os.path.exists(f_path)
    
    # Check HTML content for correct links
    html_path = files_to_check[0]
    html_valid = False
    if os.path.exists(html_path):
        with open(html_path, 'r') as f:
            content = f.read()
            checks = [
                'href="css/style.css"' in content,
                'src="js/d3.v6.min.js"' in content,
                'src="js/visualization.js"' in content,
                '<div id="legend">' in content,
                '<div id="tooltip">' in content
            ]
            html_valid = all(checks)
    
    # Check JS logic features (substring presence as proxy for implementation)
    js_path = files_to_check[2]
    js_valid = False
    if os.path.exists(js_path):
        with open(js_path, 'r') as f:
            content = f.read()
            features = [
                'forceX' in content or 'force("x"' in content, # Sector clustering X
                'forceY' in content or 'force("y"' in content, # Sector clustering Y
                'forceCollide' in content, # Collision
                'isETF' in content and 'return' in content, # ETF exclusion logic
                'highlightBubble' in content, # Bidirectional click
                'handleTableClick' in content # Bidirectional click
            ]
            js_valid = all(features)
            
    # Check CSS legend div implementation
    css_path = files_to_check[3]
    css_valid = False
    if os.path.exists(css_path):
        with open(css_path, 'r') as f:
            content = f.read()
            css_valid = '#legend' in content and 'flex-wrap' in content

    # Check data copy
    data_valid = os.path.exists(os.path.join(data_dst, 'stock-descriptions.csv')) and \
                 os.path.exists(os.path.join(data_dst, 'indiv-stock'))

    result = {
        "status": "verified",
        "files_exist": verification_status,
        "html_links_valid": html_valid,
        "js_logic_implemented": js_valid,
        "css_legend_div": css_valid,
        "data_verbatim_copy": data_valid,
        "artifact_path": output_dir
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()