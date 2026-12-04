import os
import json
import shutil

def main():
    # Read previous checkpoints to get data and paths
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoint = json.load(f)
    
    # Get prepared data from checkpoint-data-prepared
    data_payload = checkpoint.get('checkpoint-data-prepared', {})
    stocks = data_payload.get('stocks', [])
    
    if not stocks:
        raise ValueError("No stock data found in checkpoint-data-prepared")
    
    # Define output paths
    output_root = "/root/output"
    js_dir = os.path.join(output_root, "js")
    css_dir = os.path.join(output_root, "css")
    data_dir = os.path.join(output_root, "data")
    
    # Ensure directories exist
    os.makedirs(js_dir, exist_ok=True)
    os.makedirs(css_dir, exist_ok=True)
    os.makedirs(data_dir, exist_ok=True)
    
    # Copy D3 library from /tmp to output/js
    d3_src = "/tmp/d3.v6.min.js"
    d3_dst = os.path.join(js_dir, "d3.v6.min.js")
    if os.path.exists(d3_src):
        shutil.copy2(d3_src, d3_dst)
    else:
        # Fallback: create a minimal placeholder if missing (should not happen per instructions)
        with open(d3_dst, 'w') as f:
            f.write("// D3 v6 placeholder")
    
    # Copy input data to output/data
    # We expect stock-descriptions.csv and indiv-stock folder in /root/data
    src_data_root = "/root/data"
    if os.path.exists(src_data_root):
        for item in os.listdir(src_data_root):
            s = os.path.join(src_data_root, item)
            d = os.path.join(data_dir, item)
            if os.path.isfile(s):
                shutil.copy2(s, d)
            elif os.path.isdir(s):
                if os.path.exists(d):
                    shutil.rmtree(d)
                shutil.copytree(s, d)
    
    # Generate style.css
    css_content = """
body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    margin: 0;
    padding: 20px;
    background-color: #f5f5f5;
}

.container {
    display: flex;
    flex-direction: row;
    gap: 20px;
    max-width: 1400px;
    margin: 0 auto;
}

.chart-container {
    flex: 2;
    background: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    position: relative;
}

.table-container {
    flex: 1;
    background: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    overflow-y: auto;
    max-height: 80vh;
}

h2 {
    margin-top: 0;
    color: #333;
}

/* Tooltip */
#tooltip {
    position: absolute;
    padding: 10px;
    background: rgba(0, 0, 0, 0.85);
    color: white;
    border-radius: 4px;
    pointer-events: none;
    opacity: 0;
    transition: opacity 0.2s;
    z-index: 1000;
    font-size: 12px;
    line-height: 1.4;
    max-width: 200px;
}

#tooltip.visible {
    opacity: 1;
}

/* Legend */
#legend {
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
}

.legend-color {
    width: 12px;
    height: 12px;
    border-radius: 50%;
    border: 1px solid #ccc;
}

/* Table */
table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
}

th, td {
    text-align: left;
    padding: 8px 10px;
    border-bottom: 1px solid #eee;
}

th {
    background-color: #f8f9fa;
    position: sticky;
    top: 0;
    font-weight: 600;
    color: #555;
}

tr:hover {
    background-color: #f1f1f1;
    cursor: pointer;
}

tr.selected-row {
    background-color: #e3f2fd;
    font-weight: 600;
}

/* Bubble Chart SVG */
svg {
    display: block;
    margin: 0 auto;
    overflow: visible;
}

.bubble {
    cursor: pointer;
    transition: stroke-width 0.2s, opacity 0.2s;
}

.bubble:hover {
    stroke-width: 3px;
    stroke: #333;
    opacity: 0.9;
}

.bubble.selected-bubble {
    stroke: #000;
    stroke-width: 4px;
    filter: drop-shadow(0 0 4px rgba(0,0,0,0.5));
}

text {
    pointer-events: none;
    user-select: none;
}
"""
    
    css_path = os.path.join(css_dir, "style.css")
    with open(css_path, 'w', encoding='utf-8') as f:
        f.write(css_content)
    
    # Generate visualization.js with embedded data
    # We embed the stocks data directly into the JS for simplicity and offline capability
    js_code = f'''// D3.js Visualization Logic for Stock Bubbles
// Deterministic, reproducible bubble chart with force simulation

(function() {{
    // 1. Parse the prepared data (embedded as JSON)
    const stockData = {json.dumps(stocks)};

    // Filter out entries without essential data
    const validStocks = stockData.filter(d => d.ticker && d.sector !== undefined);

    // Treat all valid entries as stocks for rendering
    const stocksToRender = validStocks;

    // 2. Define Scales
    
    // Color Scale: Ordinal scale for sectors
    const sectors = Array.from(new Set(stocksToRender.map(d => d.sector))).sort();
    const colorScale = d3.scaleOrdinal(d3.schemeCategory10).domain(sectors);

    // Radius Scale: Linear scale based on marketCap
    // Find min and max market cap for scaling
    const marketCaps = stocksToRender.map(d => d.marketCap).filter(v => typeof v === 'number' && !isNaN(v));
    
    let minCap, maxCap;
    if (marketCaps.length > 0) {{
        minCap = Math.min(...marketCaps);
        maxCap = Math.max(...marketCaps);
    }} else {{
        minCap = 0;
        maxCap = 1000;
    }}
    
    // Radius range: 5px to 40px
    const radiusScale = d3.scaleLinear()
        .domain([minCap, maxCap])
        .range([5, 40]);

    // 3. Setup D3 Force Simulation
    
    const width = 700;
    const height = 500;
    
    // Create nodes with initial deterministic positions (grid based on sorted index)
    // Sort by ticker for determinism
    const sortedStocks = [...stocksToRender].sort((a, b) => a.ticker.localeCompare(b.ticker));
    
    const nodes = sortedStocks.map((d, i) => {{
        // Grid layout: 15 columns
        const cols = 15;
        const row = Math.floor(i / cols);
        const col = i % cols;
        const r = typeof d.marketCap === 'number' ? radiusScale(d.marketCap) : 15; // Default size for ETFs/missing
        return {{
            ...d,
            x: 50 + col * 40, // Initial X
            y: 50 + row * 40, // Initial Y
            vx: 0,
            vy: 0,
            radius: r,
            sectorCenterX: 0, // Will be calculated
            sectorCenterY: 0  // Will be calculated
        }};
    }});

    // Calculate sector centers for clustering
    const sectorGroups = d3.group(nodes, d => d.sector);
    const sectorCenters = {{}};
    
    // Distribute sector centers horizontally across the canvas
    const sectorList = Array.from(sectorGroups.keys()).sort();
    const sectorSpacing = width / (sectorList.length + 1);
    
    sectorList.forEach((sector, idx) => {{
        sectorCenters[sector] = {{
            x: sectorSpacing * (idx + 1),
            y: height / 2
        }};
        
        // Assign center coordinates to nodes
        sectorGroups.get(sector).forEach(node => {{
            node.sectorCenterX = sectorCenters[sector].x;
            node.sectorCenterY = sectorCenters[sector].y;
        }});
    }});

    // Force simulation setup
    const simulation = d3.forceSimulation(nodes)
        .force("charge", d3.forceManyBody().strength(-30))
        .force("collide", d3.forceCollide().radius(d => d.radius + 2).iterations(3))
        .force("x", d3.forceX(d => d.sectorCenterX).strength(0.15))
        .force("y", d3.forceY(d => d.sectorCenterY).strength(0.15))
        .stop();

    // Run simulation for fixed ticks for reproducibility
    const ticks = 400;
    for (let i = 0; i < ticks; ++i) {{
        simulation.tick();
    }}

    // 4. Render SVG
    
    const svgContainer = document.getElementById("bubble-chart");
    svgContainer.innerHTML = ''; // Clear existing
    
    const svg = d3.select("#bubble-chart")
        .append("svg")
        .attr("width", width)
        .attr("height", height)
        .attr("viewBox", [0, 0, width, height]);

    // Draw bubbles - ONLY circle elements for stocks
    const bubbles = svg.selectAll("circle")
        .data(nodes)
        .enter()
        .append("circle")
        .attr("cx", d => d.x)
        .attr("cy", d => d.y)
        .attr("r", d => d.radius)
        .attr("fill", d => colorScale(d.sector))
        .attr("stroke", "#fff")
        .attr("stroke-width", 1.5)
        .attr("class", "bubble")
        .attr("data-ticker", d => d.ticker);

    // Add labels inside bubbles
    const labels = svg.selectAll("text")
        .data(nodes)
        .enter()
        .append("text")
        .attr("x", d => d.x)
        .attr("y", d => d.y)
        .attr("dy", ".35em")
        .attr("text-anchor", "middle")
        .attr("font-size", d => Math.min(11, d.radius * 0.7))
        .attr("fill", "#fff")
        .attr("pointer-events", "none")
        .attr("font-weight", "bold")
        .attr("font-family", "sans-serif")
        .text(d => d.ticker);

    // 5. Implement hover tooltips
    const tooltip = d3.select("#tooltip");

    bubbles
        .on("mouseover", function(event, d) {{
            // Skip tooltips for entries without marketCap (ETFs)
            if (typeof d.marketCap !== 'number' || isNaN(d.marketCap)) return;
            
            tooltip
                .classed("visible", true)
                .html(`
                    <strong>${{d.ticker}}</strong><br/>
                    ${{d.name || d.ticker}}<br/>
                    <em>${{d.sector}}</em><br/>
                    Market Cap: ${{formatMarketCap(d.marketCap)}}
                `)
                .style("left", (event.pageX + 15) + "px")
                .style("top", (event.pageY - 15) + "px");
                
            d3.select(this).classed("highlight", true);
        }})
        .on("mouseout", function() {{
            tooltip.classed("visible", false);
            d3.select(this).classed("highlight", false);
        }})
        .on("click", function(event, d) {{
            toggleSelection(d.ticker);
        }});

    // 6. Render Legend (as div outside SVG)
    const legend = d3.select("#legend");
    legend.html(""); // Clear existing
    
    sectorList.forEach(sector => {{
        const item = legend.append("div").attr("class", "legend-item");
        item.append("div")
            .attr("class", "legend-color")
            .style("background-color", colorScale(sector));
        item.append("span").text(sector);
    }});

    // 7. Render HTML Table
    const tableBody = d3.select("#stock-table-body");
    tableBody.html(""); // Clear existing
    
    // Sort data for table display (by market cap descending, handling NaNs)
    const tableData = [...nodes].sort((a, b) => {{
        const capA = typeof a.marketCap === 'number' ? a.marketCap : 0;
        const capB = typeof b.marketCap === 'number' ? b.marketCap : 0;
        return capB - capA;
    }});
    
    tableData.forEach(d => {{
        const row = tableBody.append("tr")
            .attr("class", "table-row")
            .attr("data-ticker", d.ticker)
            .on("click", function() {{
                toggleSelection(d.ticker);
            }});
        
        row.append("td").text(d.ticker);
        row.append("td").text(d.name || d.ticker);
        row.append("td").text(d.sector);
        row.append("td").text(formatMarketCap(d.marketCap));
    }});

    // 8. Click event listeners for synchronization
    function toggleSelection(ticker) {{
        // Toggle selected class on bubble
        const bubble = d3.select(`circle[data-ticker="${{ticker}}"]`);
        const isSelected = bubble.classed("selected-bubble");
        
        // Clear all selections first
        d3.selectAll(".bubble").classed("selected-bubble", false);
        d3.selectAll(".table-row").classed("selected-row", false);
        
        if (!isSelected && bubble.size() > 0) {{
            bubble.classed("selected-bubble", true);
            d3.select(`.table-row[data-ticker="${{ticker}}"]`).classed("selected-row", true);
        }}
    }}

    // Helper: Format market cap
    function formatMarketCap(value) {{
        if (value === null || value === undefined || isNaN(value)) return "N/A";
        if (value >= 1e12) return (value / 1e12).toFixed(2) + 'T';
        if (value >= 1e9) return (value / 1e9).toFixed(2) + 'B';
        if (value >= 1e6) return (value / 1e6).toFixed(2) + 'M';
        return value.toFixed(2);
    }}

}})();
'''
    
    js_path = os.path.join(js_dir, "visualization.js")
    with open(js_path, 'w', encoding='utf-8') as f:
        f.write(js_code)
    
    # Generate index.html
    html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Market Visualization</title>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
    <h1 style="text-align:center; color:#333;">Stock Market Overview</h1>
    
    <div class="container">
        <!-- Left: Bubble Chart -->
        <div class="chart-container">
            <h2>Sector Bubble Chart</h2>
            <div id="bubble-chart"></div>
            <div id="legend"></div>
        </div>
        
        <!-- Right: Data Table -->
        <div class="table-container">
            <h2>Stock Details</h2>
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
                    <!-- Rows populated by JS -->
                </tbody>
            </table>
        </div>
    </div>

    <!-- Tooltip Element -->
    <div id="tooltip"></div>

    <!-- Scripts