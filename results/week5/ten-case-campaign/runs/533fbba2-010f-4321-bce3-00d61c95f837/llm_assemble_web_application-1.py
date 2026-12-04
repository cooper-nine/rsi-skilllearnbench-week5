import json
import os
import shutil

def main():
    # Paths
    output_dir = "/root/output"
    data_src = "/root/data"
    data_dst = os.path.join(output_dir, "data")
    js_src = "/tmp/d3.v6.min.js"
    js_dst_dir = os.path.join(output_dir, "js")
    js_dst = os.path.join(js_dst_dir, "d3.v6.min.js")
    css_src = "/root/output/css/style.css"
    css_dst_dir = os.path.join(output_dir, "css")
    css_dst = os.path.join(css_dst_dir, "style.css")
    vis_js_src = "/root/output/js/visualization.js"
    vis_js_dst = os.path.join(js_dst_dir, "visualization.js")
    html_path = os.path.join(output_dir, "index.html")

    # Ensure directories exist
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(js_dst_dir, exist_ok=True)
    os.makedirs(css_dst_dir, exist_ok=True)
    
    # Copy data recursively
    if os.path.exists(data_src):
        if os.path.exists(data_dst):
            shutil.rmtree(data_dst)
        shutil.copytree(data_src, data_dst)
    
    # Copy D3 library
    if os.path.exists(js_src):
        shutil.copy2(js_src, js_dst)
    
    # Ensure CSS and Visualization JS are in place (they should be from previous steps, but ensure paths match output structure if moved)
    # The previous checkpoints indicate they are already in /root/output/css and /root/output/js
    # We just need to make sure the HTML references them correctly relative to index.html
    
    # Construct HTML content
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Market Visualization</title>
    <link rel="stylesheet" href="css/style.css">
    <style>
        /* Additional inline styles for layout specifics if needed */
        #chart-container {
            display: flex;
            flex-direction: column;
            height: 100%;
        }
        #legend-container {
            padding: 10px;
            background: #fff;
            border-bottom: 1px solid #ddd;
        }
        #chart-area {
            flex-grow: 1;
            position: relative;
            overflow: hidden;
        }
        /* Ensure text doesn't truncate */
        td, th {
            white-space: nowrap;
            overflow: visible;
            text-overflow: clip;
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Chart Section -->
        <div class="chart-area" id="chart-container">
            <div id="legend-container"></div>
            <div id="chart-area"></div>
        </div>
        
        <!-- Table Section -->
        <div class="table-area">
            <table id="stock-table">
                <thead>
                    <tr>
                        <th>Ticker</th>
                        <th>Company Name</th>
                        <th>Sector</th>
                        <th>Market Cap</th>
                    </tr>
                </thead>
                <tbody>
                    <!-- Rows will be populated by JS -->
                </tbody>
            </table>
        </div>
    </div>

    <!-- Tooltip -->
    <div id="tooltip" class="tooltip"></div>

    <!-- Scripts -->
    <script src="js/d3.v6.min.js"></script>
    <script src="js/visualization.js"></script>
    <script>
        // Table generation and interaction logic
        (function() {
            // Wait for stockData to be available from visualization.js
            function initTable() {
                if (!window.stockData) {
                    setTimeout(initTable, 100);
                    return;
                }

                const tbody = document.querySelector('#stock-table tbody');
                
                // Format market cap
                function formatMarketCap(val) {
                    if (val === null || val === undefined) return 'N/A';
                    if (val >= 1e12) return (val / 1e12).toFixed(2) + 'T';
                    if (val >= 1e9) return (val / 1e9).toFixed(2) + 'B';
                    if (val >= 1e6) return (val / 1e6).toFixed(2) + 'M';
                    return val.toFixed(2);
                }

                window.stockData.forEach(d => {
                    const tr = document.createElement('tr');
                    tr.setAttribute('data-ticker', d.ticker);
                    
                    const tdTicker = document.createElement('td');
                    tdTicker.textContent = d.ticker;
                    
                    const tdName = document.createElement('td');
                    tdName.textContent = d.fullName;
                    tdName.title = d.fullName; // Full name on hover if needed
                    
                    const tdSector = document.createElement('td');
                    tdSector.textContent = d.sector;
                    
                    const tdCap = document.createElement('td');
                    tdCap.textContent = formatMarketCap(d.marketCap);
                    
                    tr.appendChild(tdTicker);
                    tr.appendChild(tdName);
                    tr.appendChild(tdSector);
                    tr.appendChild(tdCap);
                    
                    // Click interaction
                    tr.addEventListener('click', function() {
                        if (window.toggleHighlight) {
                            window.toggleHighlight(d.ticker);
                        }
                    });
                    
                    tbody.appendChild(tr);
                });
            }
            
            initTable();
        })();
    </script>
</body>
</html>
"""

    with open(html_path, 'w') as f:
        f.write(html_content)

    result = {
        "html_path": html_path,
        "status": "assembled",
        "components": {
            "d3_lib": js_dst,
            "vis_script": vis_js_dst,
            "stylesheet": css_dst,
            "data_dir": data_dst
        }
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()