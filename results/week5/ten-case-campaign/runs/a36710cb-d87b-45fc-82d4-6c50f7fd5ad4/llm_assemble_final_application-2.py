import os
import json

def main():
    # Read the previous checkpoint to get paths to assets
    with open('/tmp/checkpoint.json', 'r') as f:
        prev_checkpoint = json.load(f)
    
    # Retrieve paths from previous nodes
    stocks_path = prev_checkpoint['checkpoint-prepared-assets']['stocks_json']
    d3_lib_path = prev_checkpoint['checkpoint-prepared-assets']['d3_lib']
    vis_js_path = prev_checkpoint['checkpoint-visualization-logic']['visualization_js']
    css_path = prev_checkpoint['checkpoint-styles-and-table']['css_styles']
    table_logic_path = prev_checkpoint['checkpoint-styles-and-table']['table_logic_js']
    
    # Load stock data to determine keys dynamically
    with open(stocks_path, 'r') as f:
        stocks_data = json.load(f)
    
    if not stocks_data:
        raise ValueError("Stocks data is empty")
        
    first_item = stocks_data[0]
    keys = list(first_item.keys())
    
    # Identify keys robustly
    ticker_key = next((k for k in ['ticker', 'symbol', 'Ticker', 'Symbol'] if k in keys), keys[0])
    sector_key = next((k for k in ['sector', 'Sector', 'industry', 'Industry'] if k in keys), keys[1] if len(keys) > 1 else keys[0])
    market_cap_key = next((k for k in ['marketCap', 'market_cap', 'MarketCap', 'Market_Cap', 'cap'] if k in keys), None)
    if not market_cap_key:
        market_cap_key = next((k for k in keys if 'cap' in k.lower() or 'value' in k.lower()), None)
    if not market_cap_key:
        market_cap_key = keys[-1]
        
    name_key = next((k for k in ['name', 'company', 'fullName', 'Company', 'Name'] if k in keys), None)
    if not name_key:
        used = {ticker_key, sector_key, market_cap_key}
        name_key = next((k for k in keys if k not in used), keys[0])

    # Ensure output directory exists
    output_dir = '/root/output'
    os.makedirs(output_dir, exist_ok=True)
    
    # Construct the final index.html
    # We embed the logic to load local files and initialize the app
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Market Visualization</title>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
    <div id="main-container">
        <!-- Visualization Wrapper -->
        <div id="visualization-wrapper">
            <h2>Stock Sector Clusters</h2>
            <div id="visualization-container">
                <svg id="bubble-chart"></svg>
            </div>
            <div id="legend-container"></div>
            <div id="tooltip"></div>
        </div>

        <!-- Table Wrapper -->
        <div id="table-wrapper">
            <h2>Stock Details</h2>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Ticker</th>
                            <th>Company Name</th>
                            <th>Sector</th>
                            <th>Market Cap</th>
                        </tr>
                    </thead>
                    <tbody id="stock-table-body">
                        <!-- Rows injected by JS -->
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <!-- Load D3.js locally -->
    <script src="js/d3.v6.min.js"></script>
    
    <!-- Load Visualization Logic -->
    <script src="js/visualization.js"></script>
    
    <!-- Load Table and Interaction Logic -->
    <script src="js/table-logic.js"></script>
</body>
</html>
"""

    index_path = os.path.join(output_dir, 'index.html')
    with open(index_path, 'w') as f:
        f.write(html_content)
    
    # Result payload pointing to the final artifact
    result = {
        "final_app": index_path
    }
    
    print(json.dumps(result))

if __name__ == '__main__':
    main()