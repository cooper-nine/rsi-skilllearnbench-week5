import json
import os
import shutil

def main():
    # Read previous checkpoint to get data paths
    with open('/tmp/checkpoint.json', 'r') as f:
        prev_checkpoint = json.load(f)
    
    data_prep = prev_checkpoint['checkpoint-data-prepared']
    data_path = data_prep['processed_data']
    d3_src = data_prep['d3_library']
    
    # Load full stock data
    with open(data_path, 'r') as f:
        all_stocks = json.load(f)
    
    individual_stocks = [s for s in all_stocks if not s['is_etf']]
    sectors = sorted(list(set(s['sector'] for s in individual_stocks)))
    
    def format_cap(val):
        if val is None: return "N/A"
        if val >= 1e12: return f"${val/1e12:.2f}T"
        if val >= 1e9: return f"${val/1e9:.2f}B"
        if val >= 1e6: return f"${val/1e6:.2f}M"
        return f"${val:,.0f}"
    
    table_data = []
    for s in all_stocks:
        table_data.append({
            'ticker': s['ticker'], 'full_name': s['full_name'],
            'sector': s['sector'], 'market_cap_formatted': format_cap(s['marketCap_raw']),
            'market_cap_raw': s['marketCap_raw'], 'is_etf': s['is_etf']
        })
    
    # Setup output directories
    out_root = "/root/output"
    js_dir = os.path.join(out_root, "js")
    css_dir = os.path.join(out_root, "css")
    data_dir = os.path.join(out_root, "data")
    os.makedirs(js_dir, exist_ok=True)
    os.makedirs(css_dir, exist_ok=True)
    
    # Copy D3 library
    shutil.copy(d3_src, os.path.join(js_dir, "d3.v6.min.js"))
    
    # Copy input data recursively
    src_data = "/root/data"
    if os.path.exists(src_data):
        if os.path.exists(data_dir):
            shutil.rmtree(data_dir)
        shutil.copytree(src_data, data_dir)
    
    # Write CSS
    css_content = """
body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
.container { display: flex; flex-direction: row; gap: 20px; align-items: flex-start; }
#chart-container { background-color: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); padding: 20px; flex: 1; }
#table-container { background-color: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); padding: 20px; flex: 1; overflow-x: auto; max-height: 600px; overflow-y: auto; }
.tooltip { position: absolute; padding: 10px; background: rgba(0, 0, 0, 0.8); color: white; border-radius: 4px; pointer-events: none; opacity: 0; transition: opacity 0.2s; z-index: 1000; font-size: 12px; max-width: 250px; }
.tooltip.visible { opacity: 1; }
.bubble { cursor: pointer; transition: stroke-width 0.2s; }
.bubble.selected { stroke: #000; stroke-width: 3px; }
.bubble.highlighted { stroke: #ff0000; stroke-width: 2px; }
table { width: 100%; border-collapse: collapse; font-size: 14px; }
th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; white-space: nowrap; }
th { background-color: #f8f9fa; font-weight: bold; position: sticky; top: 0; }
tr { cursor: pointer; transition: background-color 0.2s; }
tr:hover { background-color: #f0f0f0; }
tr.selected { background-color: #ffe0e0; }
tr.highlighted { background-color: #fff3cd; }
.legend { margin-top: 20px; background: white; padding: 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); display: flex; flex-wrap: wrap; gap: 10px; }
.legend-item { display: flex; align-items: center; }
.legend-color { display: inline-block; width: 12px; height: 12px; margin-right: 5px; border-radius: 50%; }
h2 { margin-top: 0; color: #333; }
"""
    with open(os.path.join(css_dir, "style.css"), 'w') as f:
        f.write(css_content)
    
    # Prepare JS data strings
    import json as json_mod
    all_stocks_json = json_mod.dumps(table_data)
    ind_stocks_json = json_mod.dumps([s for s in table_data if not s['is_etf']])
    sectors_json = json_mod.dumps(sectors)
    
    # Write Visualization JS
    js_content = f"""
const allStocks = {all_stocks_json};
const individualStocks = {ind_stocks_json};
const sectors = {sectors_json};

const width = 800;
const height = 600;

const svg = d3.select("#chart")
    .append("svg")
    .attr("width", width)
    .attr("height", height)
    .attr("viewBox", `0 0 ${{width}} ${{height}}`);

const colorScale = d3.scaleOrdinal().domain(sectors).range(d3.schemeCategory10);

// Legend
const legend = d3.select("#legend");
sectors.forEach(sector => {{
    const item = legend.append("div").attr("class", "legend-item");
    item.append("span").attr("class", "legend-color").style("background-color", colorScale(sector));
    item.append("span").text(sector);
}});

const marketCaps = individualStocks.map(s => s.market_cap_raw).filter(v => v !== null);
const minCap = Math.min(...marketCaps);
const maxCap = Math.max(...marketCaps);
const sizeScale = d3.scaleSqrt().domain([minCap, maxCap]).range([10, 40]);

const sectorCenters = {{}};
sectors.forEach((sector, i) => {{
    const angle = (i / sectors.length) * 2 * Math.PI;
    const radius = 180;
    sectorCenters[sector] = {{ x: width/2 + Math.cos(angle)*radius, y: height/2 + Math.sin(angle)*radius }};
}});

const nodes = individualStocks.map((stock, i) => ({{
    ...stock,
    x: width/2 + (Math.random()-0.5)*50,
    y: height/2 + (Math.random()-0.5)*50,
    vx: 0, vy: 0,
    radius: sizeScale(stock.market_cap_raw)
}}));

const simulation = d3.forceSimulation(nodes)
    .force("charge", d3.forceManyBody().strength(-50))
    .force("collide", d3.forceCollide().radius(d => d.radius + 2).iterations(2))
    .force("x", d3.forceX(d => sectorCenters[d.sector].x).strength(0.8))
    .force("y", d3.forceY(d => sectorCenters[d.sector].y).strength(0.8))
    .on("tick", ticked);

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
        if(d.is_etf) return;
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

svg.on("click", function() {{ clearSelection(); }});

function ticked() {{
    bubbles.attr("cx", d => d.x).attr("cy", d => d.y);
}}

setTimeout(() => simulation.stop(), 1500);

// Table
const tableBody = d3.select("#table-body");
allStocks.forEach(stock => {{
    const row = tableBody.append("tr")
        .attr("data-ticker", stock.ticker)
        .on("click", function() {{ highlightSelection(stock.ticker); }});
    row.append("td").text(stock.ticker);
    row.append("td").text(stock.full_name);
    row.append("td").text(stock.sector);
    row.append("td").text(stock.market_cap_formatted);
}});

function highlightSelection(ticker) {{
    clearSelection();
    const tableRow = d3.select(`tr[data-ticker="${{ticker}}"]`);
    if (!tableRow.empty()) {{
        tableRow.classed("selected", true);
        tableRow.node().scrollIntoView({{behavior: "smooth", block: "center"}});
    }}
    const bubble = d3.select(`circle[data-ticker="${{ticker}}"]`);
    if (!bubble.empty()) bubble.classed("selected", true);
}}

function clearSelection() {{
    d3.selectAll("tr").classed("selected", false);
    d3.selectAll(".bubble").classed("selected", false);
}}

d3.select("#table-container").on("click", function(event) {{ event.stopPropagation(); }});
"""
    with open(os.path.join(js_dir, "visualization.js"), 'w') as f:
        f.write(js_content)
    
    # Write HTML
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Bubble Chart</title>
    <link rel="stylesheet" href="css/style.css">
    <script src="js/d3.v6.min.js"></script>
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
                <tbody id="table-body"></tbody>
            </table>
        </div>
    </div>
    <div class="tooltip" id="tooltip"></div>
    <script src="js/visualization.js"></script>
</body>
</html>"""
    
    idx_path = os.path.join(out_root, "index.html")
    with open(idx_path, 'w') as f:
        f.write(html_content)
    
    result = {
        "app_html": idx_path,
        "css_file": os.path.join(css_dir, "style.css"),
        "js_viz": os.path.join(js_dir, "visualization.js"),
        "js_d3": os.path.join(js_dir, "d3.v6.min.js"),
        "data_dir": data_dir,
        "status": "success"
    }
    print(json.dumps(result))

if __name__ == "__main__":
    main()