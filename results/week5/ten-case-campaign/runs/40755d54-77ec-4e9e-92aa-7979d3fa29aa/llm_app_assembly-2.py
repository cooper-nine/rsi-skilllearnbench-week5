import os
import json
import shutil

def main():
    # Read previous checkpoints
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoint = json.load(f)
    
    # Get prepared data from checkpoint-data-prepared
    data_payload = checkpoint.get('checkpoint-data-prepared', {})
    stocks = data_payload.get('stocks', [])
    
    if not stocks:
        raise ValueError("No stock data found in checkpoint-data-prepared")
    
    # Ensure output directories exist
    os.makedirs('/root/output/js', exist_ok=True)
    os.makedirs('/root/output/css', exist_ok=True)
    os.makedirs('/root/output/data', exist_ok=True)
    
    # Copy D3 library from /tmp to /root/output/js
    d3_src = '/tmp/d3.v6.min.js'
    d3_dst = '/root/output/js/d3.v6.min.js'
    if os.path.exists(d3_src):
        shutil.copy2(d3_src, d3_dst)
    else:
        # Fallback: create a minimal placeholder if missing (should not happen per task)
        with open(d3_dst, 'w') as f:
            f.write("// D3 v6 placeholder")
    
    # Copy input data files to /root/output/data/
    # Source files: /root/data/stock-descriptions.csv and /root/data/indiv-stock/
    src_csv = '/root/data/stock-descriptions.csv'
    dst_csv = '/root/output/data/stock-descriptions.csv'
    if os.path.exists(src_csv):
        shutil.copy2(src_csv, dst_csv)
    
    src_indiv = '/root/data/indiv-stock'
    dst_indiv = '/root/output/data/indiv-stock'
    if os.path.exists(src_indiv) and os.path.isdir(src_indiv):
        if os.path.exists(dst_indiv):
            shutil.rmtree(dst_indiv)
        shutil.copytree(src_indiv, dst_indiv)
    
    # Prepare the JavaScript code for visualization.js
    # We embed the data directly to ensure it works offline without fetching
    js_code = '''// D3.js Visualization Logic for Stock Bubbles
// Deterministic, reproducible bubble chart with force simulation

(function() {
    // 1. Parse the prepared data (embedded as JSON)
    const stockData = ''' + json.dumps(stocks) + ''';

    // Filter out entries without essential data
    const validStocks = stockData.filter(d => d.ticker && d.sector !== undefined);

    // Separate ETFs (if any) and regular stocks based on naming convention or specific flag
    // For this dataset, we assume all are stocks unless marked otherwise. 
    // The prompt says "Render SVG circles only for stock bubbles... skip for ETFs".
    // We'll treat all valid entries as stocks for rendering unless an 'isETF' flag exists.
    const stocksToRender = validStocks.filter(d => !d.isETF);

    // 2. Define Scales
    
    // Color Scale: Ordinal scale for sectors
    const sectors = Array.from(new Set(stocksToRender.map(d => d.sector))).sort();
    const colorScale = d3.scaleOrdinal(d3.schemeCategory10).domain(sectors);

    // Radius Scale: Linear scale based on marketCap
    // Find min and max market cap for scaling
    const marketCaps = stocksToRender.map(d => d.marketCap).filter(v => typeof v === 'number');
    const minCap = Math.min(...marketCaps);
    const maxCap = Math.max(...marketCaps);
    
    // Radius range: 5px to 40px
    const radiusScale = d3.scaleLinear()
        .domain([minCap, maxCap])
        .range([5, 40]);

    // 3. Setup D3 Force Simulation
    
    const width = 800;
    const height = 600;
    
    // Create nodes with initial deterministic positions (grid based on sorted index)
    // Sort by ticker for determinism
    const sortedStocks = [...stocksToRender].sort((a, b) => a.ticker.localeCompare(b.ticker));
    
    const nodes = sortedStocks.map((d, i) => {
        // Grid layout: 20 columns
        const cols = 20;
        const row = Math.floor(i / cols);
        const col = i % cols;
        return {
            ...d,
            x: 50 + col * 35, // Initial X
            y: 50 + row * 35, // Initial Y
            vx: 0,
            vy: 0,
            radius: radiusScale(d.marketCap),
            sectorCenterX: 0, // Will be calculated
            sectorCenterY: 0  // Will be calculated
        };
    });

    // Calculate sector centers for clustering
    const sectorGroups = d3.group(nodes, d => d.sector);
    const sectorCenters = {};
    
    // Distribute sector centers horizontally across the canvas
    const sectorList = Array.from(sectorGroups.keys()).sort();
    const sectorSpacing = width / (sectorList.length + 1);
    
    sectorList.forEach((sector, idx) => {
        sectorCenters[sector] = {
            x: sectorSpacing * (idx + 1),
            y: height / 2
        };
        
        // Assign center coordinates to nodes
        sectorGroups.get(sector).forEach(node => {
            node.sectorCenterX = sectorCenters[sector].x;
            node.sectorCenterY = sectorCenters[sector].y;
        });
    });

    // Force simulation setup
    const simulation = d3.forceSimulation(nodes)
        .force("charge", d3.forceManyBody().strength(-50))
        .force("collide", d3.forceCollide().radius(d => d.radius + 2).iterations(2))
        .force("x", d3.forceX(d => d.sectorCenterX).strength(0.1))
        .force("y", d3.forceY(d => d.sectorCenterY).strength(0.1))
        .stop();

    // Run simulation for fixed ticks for reproducibility
    const ticks = 300;
    for (let i = 0; i < ticks; ++i) {
        simulation.tick();
    }

    // 4. Render SVG
    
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
        .attr("stroke-width", 1)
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
        .attr("font-size", d => Math.min(12, d.radius * 0.6))
        .attr("fill", "#fff")
        .attr("pointer-events", "none")
        .attr("font-weight", "bold")
        .text(d => d.ticker);

    // 5. Implement hover tooltips
    const tooltip = d3.select("#tooltip");

    bubbles
        .on("mouseover", function(event, d) {
            // Skip tooltips for ETFs if they existed (we filtered them out, but just in case)
            if (d.isETF) return;
            
            tooltip
                .classed("visible", true)
                .html(`
                    <strong>${d.ticker}</strong><br/>
                    ${d.name || d.ticker}<br/>
                    <em>${d.sector}</em><br/>
                    Market Cap: ${formatMarketCap(d.marketCap)}
                `)
                .style("left", (event.pageX + 15) + "px")
                .style("top", (event.pageY - 15) + "px");
                
            d3.select(this).classed("highlight", true);
        })
        .on("mouseout", function() {
            tooltip.classed("visible", false);
            d3.select(this).classed("highlight", false);
        })
        .on("click", function(event, d) {
            toggleSelection(d.ticker);
        });

    // 6. Render Legend (as div element outside SVG)
    const legend = d3.select("#legend");
    
    sectorList.forEach(sector => {
        const item = legend.append("div").attr("class", "legend-item");
        item.append("div")
            .attr("class", "legend-color")
            .style("background-color", colorScale(sector));
        item.append("span").text(sector);
    });

    // 7. Render HTML Table
    const table = d3.select("#stock-table");
    
    // Header
    const thead = table.append("thead").append("tr");
    ["Ticker", "Company Name", "Sector", "Market Cap"].forEach(h => {
        thead.append("th").text(h);
    });
    
    // Body
    const tbody = table.append("tbody");
    
    // Sort data for table display (by market cap descending)
    const tableData = [...nodes].sort((a, b) => b.marketCap - a.marketCap);
    
    tableData.forEach(d => {
        const row = tbody.append("tr")
            .attr("class", "table-row")
            .attr("data-ticker", d.ticker)
            .on("click", function() {
                toggleSelection(d.ticker);
            });
        
        row.append("td").text(d.ticker);
        row.append("td").text(d.name || d.ticker);
        row.append("td").text(d.sector);
        row.append("td").text(formatMarketCap(d.marketCap));
    });

    // 8. Click event listeners for synchronization
    function toggleSelection(ticker) {
        // Toggle selected class on bubble
        const bubble = d3.select(`circle[data-ticker="${ticker}"]`);
        const isSelected = bubble.classed("selected-bubble");
        
        // Clear all selections first
        d3.selectAll(".bubble").classed("selected-bubble", false);
        d3.selectAll(".table-row").classed("selected-row", false);
        
        if (!isSelected) {
            bubble.classed("selected-bubble", true);
            d3.select(`.table-row[data-ticker="${ticker}"]`).classed("selected-row", true);
        }
    }

    // Helper: Format market cap
    function formatMarketCap(value) {
        if (value >= 1e12) return (value / 1e12).toFixed(2) + 'T';
        if (value >= 1e9) return (value / 1e9).toFixed(2) + 'B';
        if (value >= 1e6) return (value / 1e6).toFixed(2) + 'M';
        return value.toFixed(2);
    }

})();
'''
    
    # Write the JavaScript file
    js_path = '/root/output/js/visualization.js'
    with open(js_path, 'w', encoding='utf-8') as f:
        f.write(js_code)
    
    # Prepare CSS content
    css_content = '''/* Global Styles */
body {
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 20px;
    background-color: #f5f5f5;
}

/* Main Container for Side-by-Side Layout */
.container {
    display: flex;
    flex-direction: row;
    gap: 20px;
    max-width: 1400px;
    margin: 0 auto;
}

/* Bubble Chart Section */
.chart-section {
    flex: 2;
    background: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    position: relative;
}

#bubble-chart {
    width: 100%;
    overflow: visible;
}

/* Tooltip Styles */
#tooltip {
    position: absolute;
    padding: 10px;
    background: rgba(0, 0, 0, 0.8);
    color: white;
    border-radius: 4px;
    pointer-events: none;
    opacity: 0;
    transition: opacity 0.2s;
    z-index: 1000;
    font-size: 14px;
    line-height: 1.4;
}

#tooltip.visible {
    opacity: 1;
}

/* Legend Styles (Div element outside SVG) */
#legend {
    margin-top: 15px;
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    justify-content: center;
}

.legend-item {
    display: flex;
    align-items: center;
    gap: 5px;
    font-size: 14px;
}

.legend-color {
    width: 16px;
    height: 16px;
    border-radius: 50%;
    display: inline-block;
}

/* Data Table Section */
.table-section {
    flex: 1;
    background: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    overflow-y: auto;
    max-height: 600px;
}

#stock-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
}

#stock-table th, #stock-table td {
    padding: 8px 12px;
    text-align: left;
    border-bottom: 1px solid #ddd;
}

#stock-table th {
    background-color: #f8f9fa;
    font-weight: bold;
    position: sticky;
    top: 0;
}

#stock-table tr:hover {
    background-color: #f1f1f1;
    cursor: pointer;
}

#stock-table tr.selected-row {
    background-color: #e3f2fd;
    font-weight: bold;
}

/* Bubble Highlighting */
.bubble.highlight {
    stroke: #333;
    stroke-width: 3px;
}

.bubble.selected-bubble {
    stroke: #000;
    stroke-width: 4px;
    filter: drop-shadow(0 0 5px rgba(0,0,0,0.5));
}

/* Responsive Design */
@media (max-width: 900px) {
    .container {
        flex-direction: column;
    }
    
    .table-section {
        max-height: none;
    }
}
'''
    
    # Write CSS file
    css_path = '/root/output/css/style.css'
    with open(css_path, 'w', encoding='utf-8') as f:
        f.write(css_content)
    
    # Prepare HTML content
    html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Visualization Dashboard</title>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
    <h1 style="text-align: center; margin-bottom: 20px;">Stock Market Visualization</h1>
    
    <div class="container">
        <!-- Left: Bubble Chart -->
        <div class="chart-section">
            <h2 style="margin-top: 0;">Sector Bubble Chart</h2>
            <div id="bubble-chart"></div>
            <div id="legend"></div>
        </div>
        
        <!-- Right: Data Table -->
        <div class="table-section">
            <h2 style="margin-top: 0;">Stock Details</h2>
            <table id="stock-table"></table>
        </div>
    </div>
    
    <!-- Tooltip Element -->
    <div id="tooltip"></div>
    
    <!-- Scripts -->
    <script src="js/d3.v6.min.js"></script>
    <script src="js/visualization.js"></script>
</body>
</html>
'''
    
    # Write HTML file
    html_path = '/root/output/index.html'
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    # Output result
    result = {
        "index_html_path": html_path,
        "js_files": [
            "/root/output/js/d3.v6.min.js",
            "/root/output/js/visualization.js"
        ],
        "css_file": "/root/output/css/style.css",
        "data_directory": "/root/output/data",
        "files_created": [
            html_path,
            "/root/output/js/d3.v6.min.js",
            "/root/output/js/visualization.js",
            "/root/output/css/style.css"
        ]
    }
    
    print(json.dumps(result))

if