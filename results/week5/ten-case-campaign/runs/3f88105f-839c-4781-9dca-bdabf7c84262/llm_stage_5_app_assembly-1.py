import os
import json

def main():
    # Read previous checkpoints to get context and data
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoints = json.load(f)
    
    # Load the normalized dataset to generate table rows dynamically ensuring accuracy
    data_path = checkpoints['checkpoint-data-ready']['normalized_dataset']
    with open(data_path, 'r') as f:
        stocks = json.load(f)
    
    # Helper to format market cap
    def format_market_cap(val):
        if val is None or val == 'N/A' or (isinstance(val, str) and val.upper() == 'N/A'):
            return 'N/A'
        try:
            num = float(val)
            if num >= 1e12:
                return f"{num/1e12:.2f}T"
            elif num >= 1e9:
                return f"{num/1e9:.2f}B"
            elif num >= 1e6:
                return f"{num/1e6:.2f}M"
            else:
                return f"{num:.2f}"
        except (ValueError, TypeError):
            return 'N/A'

    # Generate table rows
    table_rows = []
    for stock in stocks:
        ticker = stock.get('ticker', '')
        name = stock.get('fullName', stock.get('name', ''))
        sector = stock.get('sector', '')
        mcap = format_market_cap(stock.get('marketCap'))
        
        row_html = f"""
        <tr id="row-{ticker}" class="table-row" onclick="handleTableClick('{ticker}')">
            <td>{ticker}</td>
            <td>{name}</td>
            <td>{sector}</td>
            <td>{mcap}</td>
        </tr>
        """
        table_rows.append(row_html)
    
    table_body = "\n".join(table_rows)

    # Construct the full HTML
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Market Visualization</title>
    <link rel="stylesheet" href="css/style.css">
    <script src="js/d3.v6.min.js"></script>
</head>
<body>
    <h1>Market Cap Bubble Chart & Data Table</h1>
    
    <div class="container">
        <div class="chart-container">
            <svg id="bubble-chart"></svg>
            <div id="legend"></div>
            <div id="tooltip"></div>
        </div>
        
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
                <tbody>
                    {table_body}
                </tbody>
            </table>
        </div>
    </div>
    
    <script src="js/visualization.js"></script>
</body>
</html>
"""

    # Write the HTML file
    output_path = '/root/output/index.html'
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w') as f:
        f.write(html_content)
    
    # Output checkpoint
    result = {
        "html_page": output_path,
        "status": "assembled",
        "components": ["chart-container", "table-container", "legend", "tooltip"],
        "interactivity": ["table_click_highlight", "bubble_hover_tooltip"]
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()