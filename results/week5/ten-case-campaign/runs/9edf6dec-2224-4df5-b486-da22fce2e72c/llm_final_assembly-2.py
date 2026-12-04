import os
import json
import shutil

def main():
    # Read previous checkpoints
    with open('/tmp/checkpoint.json', 'r') as f:
        prev = json.load(f)
    
    data_prep = prev.get('checkpoint-data-prepared', {})
    normalized_path = data_prep.get('normalized_data_path')
    
    if not normalized_path or not os.path.exists(normalized_path):
        raise FileNotFoundError("Normalized data not found")
        
    with open(normalized_path, 'r') as f:
        stocks = json.load(f)
    
    # Setup output directories
    out_root = "/root/output"
    dirs = [f"{out_root}/js", f"{out_root}/css", f"{out_root}/data"]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
    
    # Copy D3 library
    shutil.copy("/tmp/d3.v6.min.js", f"{out_root}/js/d3.v6.min.js")
    
    # Copy data directory recursively
    src_data = "/root/data"
    if os.path.exists(src_data):
        for item in os.listdir(src_data):
            s = os.path.join(src_data, item)
            d = os.path.join(f"{out_root}/data", item)
            if os.path.isdir(s):
                shutil.copytree(s, d, dirs_exist_ok=True)
            else:
                shutil.copy2(s, d)
    
    # Generate CSS
    css_content = """
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
.container { display: flex; gap: 20px; max-width: 1400px; margin: 0 auto; }
.chart-container { flex: 2; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); position: relative; }
.table-container { flex: 1; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); overflow-y: auto; max-height: 800px; }
#legend { margin-top: 20px; display: flex; flex-wrap: wrap; gap: 10px; justify-content: center; }
.legend-item { display: flex; align-items: center; gap: 5px; font-size: 14px; }
.swatch { width: 16px; height: 16px; border-radius: 50%; display: inline-block; }
.tooltip { position: absolute; padding: 10px; background: rgba(0,0,0,0.85); color: white; border-radius: 4px; pointer-events: none; opacity: 0; transition: opacity 0.2s; font-size: 13px; z-index: 1000; max-width: 250px; }
.tooltip.visible { opacity: 1; }
table { width: 100%; border-collapse: collapse; font-size: 14px; }
th { text-align: left; padding: 12px; border-bottom: 2px solid #ddd; position: sticky; top: 0; background: white; z-index: 1; }
td { padding: 10px 12px; border-bottom: 1px solid #eee; cursor: pointer; }
tr:hover { background-color: #f9f9f9; }
tr.selected { background-color: #fff3cd !important; font-weight: bold; }
circle { stroke: #fff; stroke-width: 1.5px; cursor: pointer; transition: all 0.2s; }
circle.selected { stroke: #333; stroke-width: 3px; filter: drop-shadow(0 0 4px rgba(0,0,0,0.3)); }
text { pointer-events: none; font-size: 11px; fill: #333; font-weight: 600; text-anchor: middle; dominant-baseline: central; }
"""
    with open(f"{out_root}/css/style.css", 'w') as f:
        f.write(css_content)
    
    # Generate JS - using string concatenation to avoid f-string issues with braces
    js_stocks = json.dumps(stocks)
    
    js_content = """
(function() {
    const data = """ + js_stocks + """;
    const width = 700;
    const height = 600;
    
    // Scales
    const maxCap = d3.max(data.filter(d => !d.is_etf), d => d.marketCap) || 1;
    const radiusScale = d3.scaleSqrt().domain([0, maxCap]).range([15, 45]);
    const sectors = [...new Set(data.map(d => d.sector))].sort();
    const colorScale = d3.scaleOrdinal(d3.schemeCategory10).domain(sectors);
    
    // Force Simulation Setup
    const sectorCenters = {};
    const radius = Math.min(width, height) / 2.5;
    sectors.forEach((sec, i) => {
        const angle = (i / sectors.length) * 2 * Math.PI;
        sectorCenters[sec] = {
            x: width / 2 + Math.cos(angle) * radius * 0.6,
            y: height / 2 + Math.sin(angle) * radius * 0.6
        };
    });
    
    const simulation = d3.forceSimulation(data)
        .force("charge", d3.forceManyBody().strength(-50))
        .force("collide", d3.forceCollide().radius(d => (d.is_etf ? 15 : radiusScale(d.marketCap)) + 4))
        .force("x", d3.forceX(d => sectorCenters[d.sector].x).strength(2))
        .force("y", d3.forceY(d => sectorCenters[d.sector].y).strength(2))
        .stop();
    
    // Deterministic ticks
    for (let i = 0; i < 300; i++) simulation.tick();
    
    // Render SVG
    const svg = d3.select("#bubble-chart")
        .attr("width", width)
        .attr("height", height)
        .attr("viewBox", "0 0 " + width + " " + height);
    
    const circles = svg.selectAll("circle")
        .data(data)
        .enter()
        .append("circle")
        .attr("cx", d => d.x)
        .attr("cy", d => d.y)
        .attr("r", d => d.is_etf ? 15 : radiusScale(d.marketCap))
        .attr("fill", d => colorScale(d.sector))
        .attr("class", d => "stock-circle circle-" + d.ticker.replace(/[^a-zA-Z0-9]/g, '_'))
        .on("click", function(event, d) {
            event.stopPropagation();
            d3.selectAll("circle").classed("selected", false);
            d3.selectAll("tr").classed("selected", false);
            d3.select(this).classed("selected", true);
            d3.selectAll("tr.row-" + d.ticker.replace(/[^a-zA-Z0-9]/g, '_')).classed("selected", true);
            localStorage.setItem('selectedStockTicker', d.ticker);
        })
        .on("mouseover", function(event, d) {
            if (d.is_etf) return;
            const tooltip = d3.select("#tooltip");
            tooltip.classed("visible", true)
                .html("<strong>" + d.ticker + "</strong><br/>" + d.full_name + "<br/><em>" + d.sector + "</em>")
                .style("left", (event.pageX + 15) + "px")
                .style("top", (event.pageY - 15) + "px");
        })
        .on("mouseout", function() {
            d3.select("#tooltip").classed("visible", false);
        });
    
    // Labels
    svg.selectAll("text")
        .data(data)
        .enter()
        .append("text")
        .attr("x", d => d.x)
        .attr("y", d => d.y)
        .text(d => d.ticker)
        .style("font-size", d => Math.max(10, (d.is_etf ? 15 : radiusScale(d.marketCap)) * 0.6) + "px");
    
    // Render Table
    const formatCap = d3.format(".2s");
    const tbody = d3.select("#stock-table tbody");
    
    const rows = tbody.selectAll("tr")
        .data(data.sort((a, b) => a.ticker.localeCompare(b.ticker)))
        .enter()
        .append("tr")
        .attr("class", d => "row-" + d.ticker.replace(/[^a-zA-Z0-9]/g, '_'))
        .on("click", function(event, d) {
            event.stopPropagation();
            d3.selectAll("tr").classed("selected", false);
            d3.selectAll("circle").classed("selected", false);
            d3.select(this).classed("selected", true);
            d3.selectAll(".circle-" + d.ticker.replace(/[^a-zA-Z0-9]/g, '_')).classed("selected", true);
            localStorage.setItem('selectedStockTicker', d.ticker);
        });
    
    rows.append("td").text(d => d.ticker);
    rows.append("td").text(d => d.full_name);
    rows.append("td").text(d => d.sector);
    rows.append("td").text(d => d.is_etf || d.marketCap === null ? "N/A" : formatCap(d.marketCap));
    
    // Render Legend
    const legend = d3.select("#legend");
    sectors.forEach(sec => {
        legend.append("div")
            .attr("class", "legend-item")
            .html("<span class=\"swatch\" style=\"background:" + colorScale(sec) + "\"></span>" + sec);
    });
    
    // Sync from localStorage on load
    const initial = localStorage.getItem('selectedStockTicker');
    if (initial) {
        d3.selectAll("tr.row-" + initial.replace(/[^a-zA-Z0-9]/g, '_')).classed("selected", true);
        d3.selectAll(".circle-" + initial.replace(/[^a-zA-Z0-9]/g, '_')).classed("selected", true);
    }
    
    window.addEventListener('storage', e => {
        if (e.key === 'selectedStockTicker') {
            const t = e.newValue;
            d3.selectAll("tr, circle").classed("selected", false);
            if (t) {
                const safe = t.replace(/[^a-zA-Z0-9]/g, '_');
                d3.selectAll("tr.row-" + safe + ", .circle-" + safe).classed("selected", true);
            }
        }
    });
})();
"""
    with open(f"{out_root}/js/visualization.js", 'w') as f:
        f.write(js_content)
    
    # Generate HTML
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Stock Market Visualization</title>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
    <h1 style="text-align:center; margin-bottom:20px;">Stock Market Overview</h1>
    <div class="container">
        <div class="chart-container">
            <svg id="bubble-chart"></svg>
            <div id="legend"></div>
            <div id="tooltip" class="tooltip"></div>
        </div>
        <div class="table-container">
            <h2>Stock Data</h2>
            <table id="stock-table">
                <thead>
                    <tr>
                        <th>Ticker symbol</th>
                        <th>Full company name</th>
                        <th>Sector</th>
                        <th>Market cap</th>
                    </tr>
                </thead>
                <tbody></tbody>
            </table>
        </div>
    </div>
    <script src="js/d3.v6.min.js"></script>
    <script src="js/visualization.js"></script>
</body>
</html>
"""
    with open(f"{out_root}/index.html", 'w') as f:
        f.write(html_content)
    
    result = {
        "index_html": f"{out_root}/index.html",
        "css_file": f"{out_root}/css/style.css",
        "js_files": [f"{out_root}/js/d3.v6.min.js", f"{out_root}/js/visualization.js"],
        "data_dir": f"{out_root}/data",
        "status": "success"
    }
    print(json.dumps(result))

if __name__ == "__main__":
    main()