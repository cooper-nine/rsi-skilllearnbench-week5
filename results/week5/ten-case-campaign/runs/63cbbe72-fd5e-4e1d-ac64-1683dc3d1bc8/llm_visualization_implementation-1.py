import os
import json
import shutil

def format_market_cap(value):
    """Format market cap into readable string like '1.64T'"""
    if value is None:
        return "N/A"
    value = float(value)
    if value >= 1e12:
        return f"{value / 1e12:.2f}T"
    elif value >= 1e9:
        return f"{value / 1e9:.2f}B"
    elif value >= 1e6:
        return f"{value / 1e6:.2f}M"
    else:
        return f"{value:.2f}"

def main():
    # Read previous checkpoints
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoints = json.load(f)
    
    # Get data from checkpoint-data-prepared
    data_prepared = checkpoints.get('checkpoint-data-prepared', {})
    if isinstance(data_prepared, str):
        data_prepared = json.loads(data_prepared)
    
    stock_data = data_prepared.get('data', [])
    
    # Sort data deterministically by ticker
    stock_data.sort(key=lambda x: x['ticker'])
    
    # Create output directories
    output_base = "/root/output"
    js_dir = os.path.join(output_base, "js")
    css_dir = os.path.join(output_base, "css")
    
    os.makedirs(js_dir, exist_ok=True)
    os.makedirs(css_dir, exist_ok=True)
    
    # Copy D3 library from assets
    assets_info = checkpoints.get('checkpoint-assets-ready', {})
    if isinstance(assets_info, str):
        assets_info = json.loads(assets_info)
    
    d3_source = assets_info.get('d3_path', '/tmp/d3.v6.min.js')
    d3_target = os.path.join(js_dir, "d3.v6.min.js")
    
    if os.path.exists(d3_source):
        shutil.copy2(d3_source, d3_target)
    
    # Extract unique sectors for color mapping
    sectors = sorted(list(set(item['sector'] for item in stock_data if not item.get('is_etf', False))))
    
    # Generate CSS
    css_content = """
* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
    background: #f5f5f5;
    padding: 20px;
}

.container {
    display: flex;
    gap: 20px;
    max-width: 1400px;
    margin: 0 auto;
}

.chart-container {
    flex: 2;
    background: white;
    border-radius: 8px;
    padding: 20px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    position: relative;
}

.table-container {
    flex: 1;
    background: white;
    border-radius: 8px;
    padding: 20px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    max-height: 600px;
    overflow-y: auto;
}

h2 {
    margin-bottom: 15px;
    color: #333;
    font-size: 18px;
}

#bubble-chart {
    width: 100%;
    height: 500px;
}

.tooltip {
    position: absolute;
    padding: 10px 14px;
    background: rgba(0, 0, 0, 0.9);
    color: white;
    border-radius: 6px;
    pointer-events: none;
    opacity: 0;
    transition: opacity 0.2s;
    z-index: 1000;
    font-size: 13px;
    line-height: 1.4;
    max-width: 250px;
}

.tooltip.visible {
    opacity: 1;
}

.legend {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 15px;
    padding-top: 15px;
    border-top: 1px solid #eee;
}

.legend-item {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    color: #555;
}

.legend-color {
    width: 14px;
    height: 14px;
    border-radius: 3px;
}

table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
}

th, td {
    padding: 10px 8px;
    text-align: left;
    border-bottom: 1px solid #eee;
}

th {
    background: #f8f9fa;
    font-weight: 600;
    color: #555;
    position: sticky;
    top: 0;
    z-index: 1;
}

tr:hover {
    background: #f8f9fa;
    cursor: pointer;
}

tr.selected {
    background: #e3f2fd;
    border-left: 3px solid #2196F3;
}

.bubble {
    cursor: pointer;
    transition: stroke-width 0.2s;
}

.bubble:hover {
    stroke-width: 3px;
}

.bubble.selected {
    stroke-width: 4px;
    stroke: #333;
}

.bubble-label {
    pointer-events: none;
    font-size: 10px;
    font-weight: 600;
    fill: white;
    text-anchor: middle;
    dominant-baseline: central;
    text-shadow: 0 1px 2px rgba(0,0,0,0.5);
}
"""
    
    with open(os.path.join(css_dir, "style.css"), 'w') as f:
        f.write(css_content)
    
    # Generate JavaScript
    js_content = f"""
// Deterministic bubble chart visualization with D3.js force simulation
(function() {{
    'use strict';
    
    // Data from Python - sorted deterministically
    const rawData = {json.dumps(stock_data)};
    
    // Sector color mapping (deterministic order)
    const sectors = {json.dumps(sectors)};
    const colorScale = d3.scaleOrdinal()
        .domain(sectors)
        .range(d3.schemeCategory10);
    
    // Process data
    const data = rawData.map((d, i) => {{
        const isEtf = d.is_etf || false;
        let marketCap = parseFloat(d.marketCap) || 0;
        
        // Size: uniform for ETFs, proportional to market cap for stocks
        let radius;
        if (isEtf) {{
            radius = 25; // Uniform size for ETFs
        }} else {{
            // Log scale for better visualization
            const minCap = Math.min(...rawData.filter(x => !x.is_etf).map(x => parseFloat(x.marketCap) || 1));
            const maxCap = Math.max(...rawData.filter(x => !x.is_etf).map(x => parseFloat(x.marketCap) || 1));
            const normalized = (Math.log(marketCap) - Math.log(minCap)) / (Math.log(maxCap) - Math.log(minCap));
            radius = 15 + normalized * 35; // Range from 15 to 50
        }}
        
        return {{
            id: i,
            ticker: d.ticker.trim(),
            name: d.full_name,
            sector: d.sector,
            marketCap: marketCap,
            isEtf: isEtf,
            radius: radius,
            fx: null, // Force X target
            fy: null  // Force Y target
        }};
    }});
    
    // Sort deterministically by ticker for consistent initial positions
    data.sort((a, b) => a.ticker.localeCompare(b.ticker));
    
    // Calculate cluster centers for each sector
    const sectorCounts = {{}};
    sectors.forEach(s => sectorCounts[s] = 0);
    data.forEach(d => {{
        if (!d.isEtf) sectorCounts[d.sector]++;
    }});
    
    // Assign target positions for clusters (centered layout)
    const chartWidth = 700;
    const chartHeight = 500;
    const centerX = chartWidth / 2;
    const centerY = chartHeight / 2;
    
    // Distribute sectors in a grid pattern around center
    const sectorPositions = {{}};
    const cols = Math.ceil(Math.sqrt(sectors.length));
    const rows = Math.ceil(sectors.length / cols);
    const cellWidth = chartWidth / cols;
    const cellHeight = chartHeight / rows;
    
    sectors.forEach((sector, idx) => {{
        const col = idx % cols;
        const row = Math.floor(idx / cols);
        sectorPositions[sector] = {{
            x: cellWidth * col + cellWidth / 2,
            y: cellHeight * row + cellHeight / 2
        }};
    }});
    
    // Assign force targets based on sector
    data.forEach(d => {{
        if (d.isEtf) {{
            // ETFs go to center
            d.fx = centerX;
            d.fy = centerY;
        }} else {{
            const pos = sectorPositions[d.sector];
            d.fx = pos.x;
            d.fy = pos.y;
        }}
    }});
    
    // Setup SVG
    const svg = d3.select("#bubble-chart")
        .append("svg")
        .attr("width", chartWidth)
        .attr("height", chartHeight)
        .attr("viewBox", [0, 0, chartWidth, chartHeight]);
    
    // Create tooltip
    const tooltip = d3.select("body")
        .append("div")
        .attr("class", "tooltip");
    
    // Force simulation
    const simulation = d3.forceSimulation(data)
        .force("charge", d3.forceManyBody().strength(-50))
        .force("collide", d3.forceCollide().radius(d => d.radius + 2).iterations(3))
        .force("x", d3.forceX().x(d => d.fx).strength(0.8))
        .force("y", d3.forceY().y(d => d.fy).strength(0.8))
        .stop();
    
    // Run simulation for fixed number of ticks (deterministic)
    for (let i = 0; i < 300; i++) {{
        simulation.tick();
    }}
    
    // Draw bubbles
    const bubbles = svg.selectAll(".bubble")
        .data(data)
        .enter()
        .append("circle")
        .attr("class", "bubble")
        .attr("cx", d => d.x)
        .attr("cy", d => d.y)
        .attr("r", d => d.radius)
        .attr("fill", d => d.isEtf ? "#9e9e9e" : colorScale(d.sector))
        .attr("stroke", "#fff")
        .attr("stroke-width", 1)
        .attr("data-ticker", d => d.ticker);
    
    // Add labels inside bubbles
    const labels = svg.selectAll(".bubble-label")
        .data(data)
        .enter()
        .append("text")
        .attr("class", "bubble-label")
        .attr("x", d => d.x)
        .attr("y", d => d.y)
        .text(d => d.ticker)
        .style("font-size", d => Math.min(11, d.radius / 2.5) + "px");
    
    // Tooltip interactions (exclude ETFs)
    bubbles
        .on("mouseover", function(event, d) {{
            if (d.isEtf) return;
            
            tooltip
                .classed("visible", true)
                .html(`<strong>${{d.ticker}}</strong><br/>${{d.name}}<br/><em>${{d.sector}}</em>`)
                .style("left", (event.pageX + 15) + "px")
                .style("top", (event.pageY - 10) + "px");
            
            d3.select(this).attr("stroke-width", 3);
        }})
        .on("mouseout", function(event, d) {{
            if (d.isEtf) return;
            
            tooltip.classed("visible", false);
            d3.select(this).attr("stroke-width", 1);
        }})
        .on("click", function(event, d) {{
            // Highlight selected bubble
            bubbles.classed("selected", false);
            d3.select(this).classed("selected", true);
            
            // Highlight corresponding table row
            d3.selectAll(".table-row").classed("selected", false);
            d3.select(`.table-row[data-ticker="${{d.ticker}}"]`).classed("selected", true);
            
            // Scroll table to show selected row
            const row = document.querySelector(`.table-row[data-ticker="${{d.ticker}}"]`);
            if (row) {{
                row.scrollIntoView({{ behavior: "smooth", block: "center" }});
            }}
        }});
    
    // Build data table
    const tableContainer = document.querySelector(".table-container");
    const table = document.createElement("table");
    table.innerHTML = `
        <thead>
            <tr>
                <th>Ticker</th>
                <th>Company Name</th>
                <th>Sector</th>
                <th>Market Cap</th>
            </tr>
        </thead>
        <tbody></tbody>
    `;
    
    const tbody = table.querySelector("tbody");
    
    data.forEach(d => {{
        const row = document.createElement("tr");
        row.className = "table-row";
        row.setAttribute("data-ticker", d.ticker);
        
        const formattedCap = formatMarketCap(d.marketCap);
        
        row.innerHTML = `
            <td><strong>${{d.ticker}}</strong></td>
            <td>${{d.name}}</td>
            <td>${{d.sector}}</td>
            <td>${{formattedCap}}</td>
        `;
        
        row.addEventListener("click", function() {{
            // Highlight selected row
            d3.selectAll(".table-row").classed("selected", false);
            d3.select(this).classed("selected", true);
            
            // Highlight corresponding bubble
            bubbles.classed("selected", false);
            d3.select(`.bubble[data-ticker="${{d.ticker}}"]`).classed("selected", true);
        }});
        
        tbody.appendChild(row);
    }});
    
    tableContainer.appendChild(table);
    
    // Build legend
    const legendContainer = document.querySelector(".legend");
    sectors.forEach(sector => {{
        const item = document.createElement("div");
        item.className = "legend-item";
        item.innerHTML = `
            <div class="legend-color" style="background: ${{colorScale(sector)}}"></div>
            <span>${{sector}}</span>
        `;
        legendContainer.appendChild(item);
    }});
    
    // Format market cap helper
    function formatMarketCap(value) {{
        if (value === null || value === undefined) return "N/A";
        value = parseFloat(value);
        if (value >= 1e12) return (value / 1e12).toFixed(2) + "T";
        if (value >= 1e9) return (value / 1e9).toFixed(2) + "B";
        if (value >= 1e6) return (value / 1e6).toFixed(2) + "M";
        return value.toFixed(2);
    }}
    
}})();
"""
    
    with open(os.path.join(js_dir, "visualization.js"), 'w') as f:
        f.write(js_content)
    
    # Generate HTML
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Market Bubble Chart</title>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
    <div class="container">
        <div class="chart-container">
            <h2>Market Cap Bubble Chart by Sector</h2>
            <div id="bubble-chart"></div>
            <div class="legend"></div>
        </div>
        <div class="table-container">
            <h2>Stock Data Table</h2>
        </div>
    </div>
    <script src="js/d3.v6.min.js"></script>
    <script src="js/visualization.js"></script>
</body>
</html>
"""
    
    with open(os.path.join(output_base, "index.html"), 'w') as f:
        f.write(html_content)
    
    # Output result
    result = {
        "html_path": os.path.join(output_base, "index.html"),
        "js_path": os.path.join(js_dir, "visualization.js"),
        "css_path": os.path.join(css_dir, "style.css"),
        "status": "complete"
    }
    
    print(json.dumps(result))

if __name__ == "__