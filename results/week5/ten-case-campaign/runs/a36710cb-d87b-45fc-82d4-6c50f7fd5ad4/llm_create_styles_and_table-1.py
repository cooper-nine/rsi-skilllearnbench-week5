import os
import json

def main():
    # Read the previous checkpoint to get the path to the prepared stocks data and D3 lib
    with open('/tmp/checkpoint.json', 'r') as f:
        prev_checkpoint = json.load(f)
    
    stocks_path = prev_checkpoint['checkpoint-prepared-assets']['stocks_json']
    
    # Load the stock data to inspect keys for dynamic generation
    with open(stocks_path, 'r') as f:
        stocks_data = json.load(f)
    
    # Determine column names dynamically
    if stocks_data:
        first_item = stocks_data[0]
        keys = list(first_item.keys())
        
        # Identify ticker key
        ticker_key = next((k for k in ['ticker', 'symbol', 'Ticker', 'Symbol'] if k in keys), keys[0])
        
        # Identify sector key
        sector_key = next((k for k in ['sector', 'Sector', 'industry', 'Industry'] if k in keys), keys[1] if len(keys) > 1 else keys[0])
        
        # Identify market cap key
        market_cap_key = next((k for k in ['marketCap', 'market_cap', 'MarketCap', 'Market_Cap', 'cap'] if k in keys), None)
        if not market_cap_key:
            market_cap_key = next((k for k in keys if 'cap' in k.lower() or 'value' in k.lower()), None)
        if not market_cap_key:
            market_cap_key = keys[-1] # Fallback
            
        # Identify company name key
        name_key = next((k for k in ['name', 'company', 'fullName', 'Company', 'Name'] if k in keys), None)
        if not name_key:
            # Fallback to any key not used yet that looks like a name
            used = {ticker_key, sector_key, market_cap_key}
            name_key = next((k for k in keys if k not in used), keys[0])
    else:
        ticker_key = 'ticker'
        sector_key = 'sector'
        market_cap_key = 'marketCap'
        name_key = 'name'

    # Generate CSS content
    css_content = """
/* Global Layout */
body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    margin: 0;
    padding: 20px;
    background-color: #f5f5f5;
    color: #333;
}

#main-container {
    display: flex;
    flex-direction: row;
    gap: 20px;
    max-width: 1400px;
    margin: 0 auto;
    align-items: flex-start;
}

/* Visualization Area */
#visualization-wrapper {
    flex: 2;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    padding: 20px;
    position: relative;
    min-height: 600px;
}

#visualization-container {
    width: 100%;
    height: 600px;
    overflow: visible;
}

/* Table Area */
#table-wrapper {
    flex: 1;
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    padding: 20px;
    max-height: 600px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    min-width: 300px;
}

h2 {
    margin-top: 0;
    font-size: 1.2rem;
    border-bottom: 1px solid #eee;
    padding-bottom: 10px;
    margin-bottom: 15px;
}

/* Table Styles */
.table-container {
    overflow-y: auto;
    flex-grow: 1;
}

table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.9rem;
}

thead th {
    position: sticky;
    top: 0;
    background: #f8f9fa;
    text-align: left;
    padding: 10px;
    font-weight: 600;
    border-bottom: 2px solid #dee2e6;
    z-index: 1;
}

tbody tr {
    border-bottom: 1px solid #eee;
    cursor: pointer;
    transition: background-color 0.2s;
}

tbody tr:hover {
    background-color: #f1f3f5;
}

/* Selected State for Table Row */
tbody tr.selected {
    background-color: #e3f2fd;
    border-left: 4px solid #2196f3;
}

td {
    padding: 10px;
    vertical-align: middle;
    /* Ensure text is not truncated */
    white-space: normal;
    word-wrap: break-word;
    max-width: 200px;
}

td.ticker-col {
    font-weight: bold;
    color: #2196f3;
    white-space: nowrap;
}

td.sector-col {
    font-size: 0.85rem;
    color: #666;
}

td.cap-col {
    text-align: right;
    font-family: monospace;
}

/* Tooltip Styles */
#tooltip {
    position: absolute;
    padding: 10px;
    background: rgba(0, 0, 0, 0.85);
    color: white;
    border-radius: 4px;
    pointer-events: none; /* Critical: prevents mouse interference */
    opacity: 0; /* Hidden by default */
    transition: opacity 0.2s ease-in-out;
    z-index: 1000;
    font-size: 0.85rem;
    max-width: 250px;
    box-shadow: 0 4px 6px rgba(0,0,0,0.3);
}

#tooltip.visible {
    opacity: 1; /* Visible state */
}

/* Sector Legend */
#legend-container {
    margin-top: 20px;
    display: flex;
    flex-wrap: wrap;
    gap: 15px;
    justify-content: center;
    padding-top: 15px;
    border-top: 1px solid #eee;
}

.legend-item {
    display: flex;
    align-items: center;
    font-size: 0.85rem;
    cursor: pointer;
    padding: 4px 8px;
    border-radius: 4px;
    transition: background 0.2s;
}

.legend-item:hover {
    background: #f0f0f0;
}

.legend-color {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    margin-right: 6px;
    border: 1px solid rgba(0,0,0,0.2);
}

/* SVG Bubble Selected State */
circle.selected {
    stroke: #000 !important;
    stroke-width: 3px !important;
    filter: drop-shadow(0px 0px 2px rgba(0,0,0,0.5));
}
"""

    # Generate JavaScript logic for Table and Interactions
    js_logic = f"""
// Table Generation and Bidirectional Interaction Logic
(function() {{
    const KEY_TICKER = '{ticker_key}';
    const KEY_SECTOR = '{sector_key}';
    const KEY_MARKET_CAP = '{market_cap_key}';
    const KEY_NAME = '{name_key}';
    
    // Helper: Format Market Cap
    function formatMarketCap(value) {{
        if (value === null || value === undefined || isNaN(value)) return 'N/A';
        const num = parseFloat(value);
        if (num >= 1e12) return (num / 1e12).toFixed(2) + 'T';
        if (num >= 1e9) return (num / 1e9).toFixed(2) + 'B';
        if (num >= 1e6) return (num / 1e6).toFixed(2) + 'M';
        return num.toLocaleString();
    }}

    // Load Data
    d3.json('{stocks_path}').then(data => {{
        const tableBody = d3.select('#stock-table-body');
        const legendContainer = d3.select('#legend-container');
        
        if (tableBody.empty() || legendContainer.empty()) return;

        // Clear existing content
        tableBody.html('');
        legendContainer.html('');

        // Extract unique sectors for legend
        const sectors = [...new Set(data.map(d => d[KEY_SECTOR]))].sort();
        const colorScale = d3.scaleOrdinal(d3.schemeCategory10).domain(sectors);

        // Build Legend
        sectors.forEach(sector => {{
            const item = legendContainer.append('div').attr('class', 'legend-item');
            item.append('div')
                .attr('class', 'legend-color')
                .style('background-color', colorScale(sector));
            item.append('span').text(sector);
            
            // Optional: Click legend to filter (not required but nice)
            item.on('click', () => {{
                const event = new CustomEvent('sector-filter', {{ detail: {{ sector }} }});
                window.dispatchEvent(event);
            }});
        }});

        // Build Table Rows
        const rows = tableBody.selectAll('tr')
            .data(data)
            .enter()
            .append('tr')
            .attr('class', 'stock-row')
            .attr('data-ticker', d => d[KEY_TICKER])
            .on('click', function(event, d) {{
                // Dispatch stock-selected event
                const customEvent = new CustomEvent('stock-selected', {{
                    detail: {{ ticker: d[KEY_TICKER] }}
                }});
                window.dispatchEvent(customEvent);
            }});

        // Ticker Column
        rows.append('td')
            .attr('class', 'ticker-col')
            .text(d => d[KEY_TICKER]);

        // Name Column
        rows.append('td')
            .text(d => d[KEY_NAME] || d[KEY_TICKER]);

        // Sector Column
        rows.append('td')
            .attr('class', 'sector-col')
            .text(d => d[KEY_SECTOR]);

        // Market Cap Column
        rows.append('td')
            .attr('class', 'cap-col')
            .text(d => formatMarketCap(d[KEY_MARKET_CAP]));

        // Listen for 'stock-selected' events from Chart or other sources
        window.addEventListener('stock-selected', function(e) {{
            const selectedTicker = e.detail.ticker;
            
            // Update Table Rows
            d3.selectAll('.stock-row').classed('selected', false);
            d3.selectAll(`.stock-row[data-ticker="${{selectedTicker}}"]`).classed('selected', true);
            
            // Update SVG Bubbles (if visualization.js has loaded them)
            // We select all circles and check their datum or ID if we stored it
            // Since visualization.js binds data to circles, we can re-select and filter
            d3.selectAll('circle').attr('class', null); // Reset classes handled by CSS mostly, but let's add specific class
            d3.selectAll('circle').filter(d => d.id === selectedTicker || d[KEY_TICKER] === selectedTicker)
                .classed('selected', true);
        }});

    }}).catch(err => console.error("Error loading table data:", err));
}})();
"""

    # Ensure output directories exist
    css_dir = '/root/output/css'
    js_dir = '/root/output/js'
    os.makedirs(css_dir, exist_ok=True)
    os.makedirs(js_dir, exist_ok=True)
    
    # Write CSS
    css_path = os.path.join(css_dir, 'style.css')
    with open(css_path, 'w') as f:
        f.write(css_content)
    
    # Write JS Logic (Table & Interaction)
    js_path = os.path.join(js_dir, 'table-logic.js')
    with open(js_path, 'w') as f:
        f.write(js_logic)
    
    # Result payload
    result = {
        "css_styles": css_path,
        "table_logic_js": js_path
    }
    
    print(json.dumps(result))

if __name__ == '__main__':
    main()