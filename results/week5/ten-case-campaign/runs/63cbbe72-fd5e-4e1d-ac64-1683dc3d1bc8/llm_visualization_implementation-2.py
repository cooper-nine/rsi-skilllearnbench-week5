import os
import json
import shutil

def format_market_cap(value):
    """Format market cap into readable string (e.g., 1.64T)."""
    if value is None:
        return "N/A"
    try:
        val = float(value)
        if val >= 1e12:
            return f"{val / 1e12:.2f}T"
        elif val >= 1e9:
            return f"{val / 1e9:.2f}B"
        elif val >= 1e6:
            return f"{val / 1e6:.2f}M"
        else:
            return f"{val:.2f}"
    except (ValueError, TypeError):
        return str(value)

def main():
    # Paths
    output_base = "/root/output"
    js_dir = os.path.join(output_base, "js")
    css_dir = os.path.join(output_base, "css")
    
    # Ensure directories exist
    os.makedirs(js_dir, exist_ok=True)
    os.makedirs(css_dir, exist_ok=True)
    
    # Copy D3 library from previous checkpoint location or /tmp
    source_d3 = "/tmp/d3.v6.min.js"
    target_d3 = os.path.join(js_dir, "d3.v6.min.js")
    if os.path.exists(source_d3):
        shutil.copy2(source_d3, target_d3)
    elif os.path.exists(os.path.join(output_base, "js", "d3.v6.min.js")):
        # Already copied in previous step
        pass
    else:
        raise FileNotFoundError("D3 library not found")

    # Load data from previous checkpoint
    checkpoint_path = "/tmp/checkpoint.json"
    with open(checkpoint_path, 'r') as f:
        checkpoints = json.load(f)
    
    data_payload = checkpoints.get("checkpoint-data-prepared", {})
    if isinstance(data_payload, str):
        data_payload = json.loads(data_payload)
    
    raw_data = data_payload.get("data", [])
    
    # Sort data deterministically by ticker
    sorted_data = sorted(raw_data, key=lambda x: x.get("ticker", ""))
    
    # Extract unique sectors for legend
    sectors = sorted(list(set(item.get("sector", "Unknown") for item in sorted_data)))
    
    # Prepare JS file content
    js_content = f"""
// Deterministic Bubble Chart Visualization using D3.js v6
(function() {{
    const data = {json.dumps(sorted_data)};
    const sectors = {json.dumps(sectors)};
    
    // Color scale for sectors
    const colorScale = d3.scaleOrdinal(d3.schemeCategory10).domain(sectors);
    
    // Dimensions
    const width = 800;
    const height = 600;
    const margin = 40;
    
    // Create SVG
    const svg = d3.select("#bubble-chart")
        .attr("width", width)
        .attr("height", height)
        .attr("viewBox", [0, 0, width, height]);
    
    // Group for bubbles
    const g = svg.append("g");
    
    // Simulation setup
    const simulation = d3.forceSimulation(data)
        .force("charge", d3.forceManyBody().strength(-50))
        .force("collide", d3.forceCollide().radius(d => getRadius(d) + 2).iterations(2))
        .force("x", d3.forceX(width / 2).strength(0.1))
        .force("y", d3.forceY(height / 2).strength(0.1))
        .on("tick", ticked);
    
    // Function to get radius based on market cap or uniform for ETFs
    function getRadius(d) {{
        if (d.is_etf) return 15; // Uniform size for ETFs
        const maxCap = d3.max(data, d => d.marketCap);
        const minCap = d3.min(data, d => d.marketCap);
        const scale = d3.scaleSqrt().domain([minCap, maxCap]).range([10, 40]);
        return scale(d.marketCap);
    }}
    
    // Pre-calculate radii
    data.forEach(d => {{
        d.r = getRadius(d);
        // Initial deterministic position based on index to avoid randomness
        const sectorIndex = sectors.indexOf(d.sector);
        const sectorCount = sectors.length;
        const angle = (sectorIndex / sectorCount) * 2 * Math.PI;
        const radius = 150;
        d.x = width / 2 + Math.cos(angle) * radius;
        d.y = height / 2 + Math.sin(angle) * radius;
    }});
    
    // Draw bubbles
    const circles = g.selectAll("circle")
        .data(data)
        .enter()
        .append("circle")
        .attr("r", d => d.r)
        .attr("fill", d => colorScale(d.sector))
        .attr("stroke", "#fff")
        .attr("stroke-width", 1.5)
        .attr("class", "bubble")
        .on("mouseover", handleMouseOver)
        .on("mouseout", handleMouseOut)
        .on("click", handleClick);
    
    // Add labels inside bubbles
    const labels = g.selectAll("text")
        .data(data)
        .enter()
        .append("text")
        .attr("text-anchor", "middle")
        .attr("dy", ".3em")
        .attr("font-size", d => Math.min(12, d.r * 0.6))
        .attr("fill", "#fff")
        .attr("pointer-events", "none")
        .text(d => d.ticker);
    
    // Tick function
    function ticked() {{
        circles.attr("cx", d => d.x).attr("cy", d => d.y);
        labels.attr("x", d => d.x).attr("y", d => d.y);
    }}
    
    // Tooltip handling
    const tooltip = d3.select("#tooltip");
    
    function handleMouseOver(event, d) {{
        if (d.is_etf) return; // Exclude ETFs from tooltip
        tooltip.style("opacity", 1)
            .html(`<strong>${{d.ticker}}</strong><br/>${{d.full_name}}<br/>${{d.sector}}`)
            .style("left", (event.pageX + 10) + "px")
            .style("top", (event.pageY - 10) + "px");
        d3.select(this).attr("stroke", "#000").attr("stroke-width", 3);
    }}
    
    function handleMouseOut(event, d) {{
        tooltip.style("opacity", 0);
        d3.select(this).attr("stroke", "#fff").attr("stroke-width", 1.5);
    }}
    
    // Click handling for bidirectional interaction
    function handleClick(event, d) {{
        // Highlight table row
        d3.selectAll(".table-row").classed("highlighted", false);
        const row = d3.select(`#row-${{d.ticker}}`);
        if (!row.empty()) {{
            row.classed("highlighted", true);
            row.node().scrollIntoView({{ behavior: "smooth", block: "center" }});
        }}
        
        // Highlight bubble
        d3.selectAll(".bubble").classed("selected", false);
        d3.select(this).classed("selected", true);
    }}
    
    // Expose function to highlight bubble from table click
    window.highlightBubble = function(ticker) {{
        d3.selectAll(".bubble").classed("selected", false);
        d3.selectAll(".bubble")
            .filter(d => d.ticker === ticker)
            .classed("selected", true);
            
        // Optional: Center view on selected bubble (simple scroll)
        const node = d3.selectAll(".bubble").filter(d => d.ticker === ticker).node();
        if (node) {{
            const rect = node.getBoundingClientRect();
            // Could implement scrolling logic here if needed
        }}
    }};
    
    // Build Legend
    const legendDiv = d3.select("#legend");
    sectors.forEach(sector => {{
        const item = legendDiv.append("div").attr("class", "legend-item");
        item.append("span")
            .attr("class", "legend-color")
            .style("background-color", colorScale(sector));
        item.append("span").text(sector);
    }});
    
    // Stop simulation after fixed ticks for determinism
    simulation.stop();
    for (let i = 0; i < 300; i++) {{
        simulation.tick();
    }}
    ticked(); // Final render
    
}})();
"""

    # Write JS file
    with open(os.path.join(js_dir, "visualization.js"), "w") as f:
        f.write(js_content)
    
    # Prepare CSS content
    css_content = """
body {
    font-family: Arial, sans-serif;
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
    max-height: 600px;
}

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
    font-size: 12px;
}

table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
}

th, td {
    text-align: left;
    padding: 10px;
    border-bottom: 1px solid #ddd;
}

th {
    background-color: #f8f9fa;
    position: sticky;
    top: 0;
}

tr:hover {
    background-color: #f1f1f1;
    cursor: pointer;
}

tr.highlighted {
    background-color: #e3f2fd;
    border-left: 4px solid #2196F3;
}

.bubble.selected {
    stroke: #000 !important;
    stroke-width: 3px !important;
}

#legend {
    margin-top: 20px;
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
}

.legend-item {
    display: flex;
    align-items: center;
    font-size: 12px;
}

.legend-color {
    width: 16px;
    height: 16px;
    border-radius: 50%;
    margin-right: 6px;
    display: inline-block;
}
"""

    # Write CSS file
    with open(os.path.join(css_dir, "style.css"), "w") as f:
        f.write(css_content)
    
    # Generate HTML content
    # Create table rows dynamically in JS or static? 
    # To ensure bidirectional linking works easily, let's generate table rows in JS too, 
    # but the prompt asks for a single page app. We can embed the data in a script tag and build the table.
    
    table_rows_html = ""
    for item in sorted_data:
        mcap_fmt = format_market_cap(item.get("marketCap"))
        table_rows_html += f"""
        <tr id="row-{item['ticker']}" class="table-row" onclick="handleTableClick('{item['ticker']}')">
            <td>{item['ticker']}</td>
            <td>{item['full_name']}</td>
            <td>{item['sector']}</td>
            <td>{mcap_fmt}</td>
        </tr>
        """
    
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
                    {table_rows_html}
                </tbody>
            </table>
        </div>
    </div>

    <script>
        // Table click handler
        function handleTableClick(ticker) {{
            // Highlight row
            d3.selectAll(".table-row").classed("highlighted", false);
            d3.select("#row-" + ticker).classed("highlighted", true);
            
            // Highlight bubble via global function exposed by visualization.js
            if (window.highlightBubble) {{
                window.highlightBubble(ticker);
            }}
        }}
    </script>
    <script src="js/visualization.js"></script>
</body>
</html>
"""

    # Write HTML file
    with open(os.path.join(output_base, "index.html"), "w") as f:
        f.write(html_content)
    
    # Output result
    result = {
        "html_path": os.path.join(output_base, "index.html"),
        "js_path": os.path.join(js_dir, "visualization.js"),
        "css_path": os.path.join(css_dir, "style.css"),
        "status": "complete"
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()