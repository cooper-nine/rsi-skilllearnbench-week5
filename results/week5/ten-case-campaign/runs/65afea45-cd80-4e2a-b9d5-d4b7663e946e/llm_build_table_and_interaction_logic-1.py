import json
import os

def main():
    # Read previous checkpoint to get data paths and D3 library location
    with open('/tmp/checkpoint.json', 'r') as f:
        prev_checkpoint = json.load(f)
    
    # Get the processed data path from the data preparation step
    data_path = prev_checkpoint['checkpoint-data-prepared']['processed_data']
    d3_lib_path = prev_checkpoint['checkpoint-data-prepared']['d3_library']
    
    # Load the full stock data (including ETFs for the table, but filtered for chart)
    with open(data_path, 'r') as f:
        all_stocks = json.load(f)
    
    # Separate individual stocks for the bubble chart
    individual_stocks = [s for s in all_stocks if not s['is_etf']]
    
    # Get unique sectors for color scale
    sectors = sorted(list(set(s['sector'] for s in individual_stocks)))
    
    # Format market cap for display
    def format_market_cap(value):
        if value is None:
            return "N/A"
        if value >= 1e12:
            return f"${value/1e12:.2f}T"
        elif value >= 1e9:
            return f"${value/1e9:.2f}B"
        elif value >= 1e6:
            return f"${value/1e6:.2f}M"
        else:
            return f"${value:,.0f}"
    
    # Prepare table data with formatted market cap
    table_data = []
    for stock in all_stocks:
        table_data.append({
            'ticker': stock['ticker'],
            'full_name': stock['full_name'],
            'sector': stock['sector'],
            'market_cap_formatted': format_market_cap(stock['marketCap_raw']),
            'market_cap_raw': stock['marketCap_raw'],
            'is_etf': stock['is_etf']
        })
    
    # Generate the HTML file with combined bubble chart and interactive table
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Bubble Chart with Interactive Table</title>
    <script src="{d3_lib_path}"></script>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            display: flex;
            flex-direction: column;
            gap: 20px;
        }}
        #chart-container {{
            background-color: white;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            padding: 20px;
        }}
        #table-container {{
            background-color: white;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            padding: 20px;
            overflow-x: auto;
        }}
        .tooltip {{
            position: absolute;
            padding: 10px;
            background: rgba(0, 0, 0, 0.8);
            color: white;
            border-radius: 4px;
            pointer-events: none;
            opacity: 0;
            transition: opacity 0.2s;
            z-index: 1000;
            font-size: 12px;
            max-width: 250px;
        }}
        .tooltip.visible {{
            opacity: 1;
        }}
        .bubble {{
            cursor: pointer;
            transition: stroke-width 0.2s;
        }}
        .bubble.selected {{
            stroke: #000;
            stroke-width: 3px;
        }}
        .bubble.highlighted {{
            stroke: #ff0000;
            stroke-width: 2px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 14px;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
            white-space: nowrap;
        }}
        th {{
            background-color: #f8f9fa;
            font-weight: bold;
            position: sticky;
            top: 0;
        }}
        tr {{
            cursor: pointer;
            transition: background-color 0.2s;
        }}
        tr:hover {{
            background-color: #f0f0f0;
        }}
        tr.selected {{
            background-color: #ffe0e0;
        }}
        tr.highlighted {{
            background-color: #fff3cd;
        }}
        .legend {{
            margin-top: 20px;
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .legend-item {{
            display: inline-block;
            margin-right: 15px;
            margin-bottom: 5px;
        }}
        .legend-color {{
            display: inline-block;
            width: 12px;
            height: 12px;
            margin-right: 5px;
            border-radius: 50%;
        }}
        h2 {{
            margin-top: 0;
            color: #333;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div id="chart-container">
            <h2>Stock Bubble Chart</h2>
            <div id="chart"></div>
            <div class="legend" id="legend"></div>
        </div>
        <div id="table-container">
            <h2>Stock Data Table</h2>
            <table id="stock-table">
                <thead>
                    <tr>
                        <th>Ticker Symbol</th>
                        <th>Full Company Name</th>
                        <th>Sector</th>
                        <th>Market Cap</th>
                    </tr>
                </thead>
                <tbody id="table-body">
                </tbody>
            </table>
        </div>
    </div>
    <div class="tooltip" id="tooltip"></div>
    
    <script>
        // Data from Python processing
        const allStocks = {json.dumps(table_data)};
        const individualStocks = {json.dumps([s for s in table_data if not s['is_etf']])};
        const sectors = {json.dumps(sectors)};
        
        // Chart dimensions
        const width = 1000;
        const height = 600;
        const margin = 60;
        
        // Create SVG
        const svg = d3.select("#chart")
            .append("svg")
            .attr("width", width)
            .attr("height", height)
            .attr("viewBox", `0 0 ${{width}} ${{height}}`);
        
        // Color scale for sectors
        const colorScale = d3.scaleOrdinal()
            .domain(sectors)
            .range(d3.schemeCategory10);
        
        // Create legend
        const legend = d3.select("#legend");
        sectors.forEach(sector => {{
            const item = legend.append("div").attr("class", "legend-item");
            item.append("span")
                .attr("class", "legend-color")
                .style("background-color", colorScale(sector));
            item.append("span").text(sector);
        }});
        
        // Scale for bubble size based on market cap
        const marketCaps = individualStocks.map(s => s.market_cap_raw).filter(v => v !== null);
        const minCap = Math.min(...marketCaps);
        const maxCap = Math.max(...marketCaps);
        
        const sizeScale = d3.scaleSqrt()
            .domain([minCap, maxCap])
            .range([10, 40]);
        
        // Prepare nodes for force simulation
        const nodes = individualStocks.map((stock, i) => ({{
            ...stock,
            x: width / 2 + (i % 10) * 20 - 100,
            y: height / 2 + Math.floor(i / 10) * 20 - 100,
            vx: 0,
            vy: 0,
            radius: sizeScale(stock.market_cap_raw)
        }}));
        
        // Create force simulation
        const simulation = d3.forceSimulation(nodes)
            .force("charge", d3.forceManyBody().strength(-50))
            .force("collide", d3.forceCollide().radius(d => d.radius + 2).iterations(2))
            .force("x", d3.forceX(width / 2).strength(0.1))
            .force("y", d3.forceY(height / 2).strength(0.1))
            .on("tick", ticked);
        
        // Add sector-based clustering
        const sectorCenters = {{}};
        sectors.forEach((sector, i) => {{
            const angle = (i / sectors.length) * 2 * Math.PI;
            const radius = 150;
            sectorCenters[sector] = {{
                x: width / 2 + Math.cos(angle) * radius,
                y: height / 2 + Math.sin(angle) * radius
            }};
        }});
        
        simulation.force("x", d3.forceX(d => sectorCenters[d.sector].x).strength(0.8))
                  .force("y", d3.forceY(d => sectorCenters[d.sector].y).strength(0.8));
        
        // Draw bubbles
        const bubbles = svg.selectAll(".bubble")
            .data(nodes)
            .enter()
            .append("circle")
            .attr("class", "bubble")
            .attr("r", d => d.radius)
            .attr("fill", d => colorScale(d.sector))
            .attr("stroke", "#fff")
            .attr("stroke-width", 1)
            .attr("data-ticker", d => d.ticker)
            .on("mouseover", function(event, d) {{
                const tooltip = d3.select("#tooltip");
                tooltip.classed("visible", true)
                    .html(`<strong>${{d.ticker}}</strong><br/>${{d.full_name}}<br/>Sector: ${{d.sector}}`)
                    .style("left", (event.pageX + 10) + "px")
                    .style("top", (event.pageY - 10) + "px");
            }})
            .on("mouseout", function() {{
                d3.select("#tooltip").classed("visible", false);
            }})
            .on("click", function(event, d) {{
                event.stopPropagation();
                highlightSelection(d.ticker);
            }});
        
        // Click on background to deselect all
        svg.on("click", function() {{
            clearSelection();
        }});
        
        function ticked() {{
            bubbles
                .attr("cx", d => d.x)
                .attr("cy", d => d.y);
        }}
        
        // Stop simulation after sufficient iterations for determinism
        setTimeout(() => {{
            simulation.stop();
        }}, 1000);
        
        // Build the data table
        const tableBody = d3.select("#table-body");
        
        allStocks.forEach(stock => {{
            const row = tableBody.append("tr")
                .attr("data-ticker", stock.ticker)
                .on("click", function() {{
                    highlightSelection(stock.ticker);
                }});
            
            row.append("td").text(stock.ticker);
            row.append("td").text(stock.full_name);
            row.append("td").text(stock.sector);
            row.append("td").text(stock.market_cap_formatted);
        }});
        
        // Bidirectional interaction functions
        function highlightSelection(ticker) {{
            // Clear previous selections
            clearSelection();
            
            // Highlight table row
            const tableRow = d3.select(`tr[data-ticker="${{ticker}}"]`);
            if (!tableRow.empty()) {{
                tableRow.classed("selected", true);
                // Scroll to make visible if needed
                tableRow.node().scrollIntoView({{behavior: "smooth", block: "center"}});
            }}
            
            // Highlight bubble
            const bubble = d3.select(`circle[data-ticker="${{ticker}}"]`);
            if (!bubble.empty()) {{
                bubble.classed("selected", true);
            }}
        }}
        
        function clearSelection() {{
            d3.selectAll("tr").classed("selected", false);
            d3.selectAll(".bubble").classed("selected", false);
        }}
        
        // Stop propagation on table clicks to prevent document click handling
        d3.select("#table-container").on("click", function(event) {{
            event.stopPropagation();
        }});
    </script>
</body>
</html>"""
    
    # Write HTML file
    output_path = "/root/output/bubble_chart_with_table.html"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    # Print checkpoint result
    result = {
        "chart_html": output_path,
        "stock_count": len(all_stocks),
        "individual_stock_count": len(individual_stocks),
        "sector_count": len(sectors),
        "has_table": True,
        "has_bidirectional_interaction": True
    }
    print(json.dumps(result))

if __name__ == "__main__":
    main()