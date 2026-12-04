import os
import json

def main():
    # Read previous checkpoint to get paths
    with open('/tmp/checkpoint.json', 'r') as f:
        prev_checkpoint = json.load(f)
    
    data_prep = prev_checkpoint.get('checkpoint-data-prepared', {})
    normalized_data_path = data_prep.get('normalized_data_path')
    d3_library_path = data_prep.get('d3_library_path')
    
    if not normalized_data_path or not os.path.exists(normalized_data_path):
        raise FileNotFoundError("Normalized data file not found.")
    if not d3_library_path or not os.path.exists(d3_library_path):
        raise FileNotFoundError("D3 library not found.")

    # Load the normalized data to inspect sectors and counts
    with open(normalized_data_path, 'r') as f:
        stocks = json.load(f)

    # Extract unique sectors for color scale and clustering centers
    sectors = sorted(list(set(s['sector'] for s in stocks if s['sector'])))
    
    # Define output directory
    output_dir = "/root/output/bubble_chart"
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate the HTML file with embedded D3 logic
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Market Cap Bubble Chart</title>
    <style>
        body {{ font-family: sans-serif; margin: 20px; }}
        #chart-container {{ position: relative; width: 1000px; height: 800px; border: 1px solid #ccc; }}
        .tooltip {{
            position: absolute;
            padding: 8px;
            background: rgba(0, 0, 0, 0.85);
            color: #fff;
            border-radius: 4px;
            pointer-events: none;
            opacity: 0;
            transition: opacity 0.2s;
            font-size: 12px;
            z-index: 10;
        }}
        .tooltip.visible {{ opacity: 1; }}
        #legend {{
            margin-top: 10px;
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }}
        .legend-item {{
            display: flex;
            align-items: center;
            font-size: 12px;
        }}
        .swatch {{
            width: 12px;
            height: 12px;
            margin-right: 5px;
            border: 1px solid #999;
        }}
        circle {{ stroke: #fff; stroke-width: 1.5px; cursor: default; }}
        circle.etf {{ stroke-dasharray: 4, 2; }}
    </style>
</head>
<body>
    <h2>Stock Market Capitalization Bubbles</h2>
    <div id="chart-container">
        <div id="tooltip" class="tooltip"></div>
        <svg id="bubble-svg" width="1000" height="800"></svg>
    </div>
    <div id="legend"></div>

    <script src="{d3_library_path}"></script>
    <script>
        (function() {{
            const data = {json.dumps(stocks)};
            const width = 1000;
            const height = 800;
            const sectors = {json.dumps(sectors)};

            // Scales
            const maxCap = d3.max(data.filter(d => !d.is_etf), d => d.marketCap) || 1;
            const minCap = d3.min(data.filter(d => !d.is_etf), d => d.marketCap) || 1;
            
            const radiusScale = d3.scaleSqrt()
                .domain([minCap, maxCap])
                .range([5, 40]); // Min radius 5, Max radius 40

            const uniformEtfRadius = 15;

            const colorScale = d3.scaleOrdinal(d3.schemeCategory10)
                .domain(sectors);

            // Cluster Centers: Distribute sectors across the SVG area
            const centerX = width / 2;
            const centerY = height / 2;
            const clusterRadius = 250;
            
            const sectorCenters = {{}};
            sectors.forEach((sector, i) => {{
                const angle = (i / sectors.length) * 2 * Math.PI;
                sectorCenters[sector] = {{
                    x: centerX + Math.cos(angle) * clusterRadius,
                    y: centerY + Math.sin(angle) * clusterRadius
                }};
            }});

            // Prepare nodes
            const nodes = data.map(d => {{
                const r = d.is_etf ? uniformEtfRadius : radiusScale(d.marketCap);
                return {{
                    ...d,
                    radius: r,
                    targetX: sectorCenters[d.sector].x,
                    targetY: sectorCenters[d.sector].y
                }};
            }});

            const svg = d3.select("#bubble-svg");

            // Force Simulation
            const simulation = d3.forceSimulation(nodes)
                .force("charge", d3.forceManyBody().strength(-50))
                .force("collide", d3.forceCollide().radius(d => d.radius + 2).iterations(2))
                .force("x", d3.forceX().x(d => d.targetX).strength(0.1))
                .force("y", d3.forceY().y(d => d.targetY).strength(0.1))
                .on("tick", ticked);

            function ticked() {{
                svg.selectAll("circle")
                    .attr("cx", d => d.x)
                    .attr("cy", d => d.y);
            }}

            // Bind Data
            const circles = svg.selectAll("circle")
                .data(nodes)
                .enter()
                .append("circle")
                .attr("r", d => d.radius)
                .attr("fill", d => colorScale(d.sector))
                .attr("class", d => d.is_etf ? "etf" : "")
                .on("mouseover", function(event, d) {{
                    const tooltip = d3.select("#tooltip");
                    if (d.is_etf) {{
                        tooltip.classed("visible", false);
                        return;
                    }}
                    tooltip
                        .classed("visible", true)
                        .html(`<strong>${{d.ticker}}</strong><br/>${{d.full_name}}<br/>Sector: ${{d.sector}}`)
                        .style("left", (event.pageX + 10) + "px")
                        .style("top", (event.pageY - 10) + "px");
                }})
                .on("mouseout", function() {{
                    d3.select("#tooltip").classed("visible", false);
                }});

            // Legend Implementation
            const legendDiv = d3.select("#legend");
            sectors.forEach(sector => {{
                const item = legendDiv.append("div").attr("class", "legend-item");
                item.append("div")
                    .attr("class", "swatch")
                    .style("background-color", colorScale(sector));
                item.append("span").text(sector);
            }});
        }})();
    </script>
</body>
</html>
"""

    html_path = os.path.join(output_dir, "bubble_chart.html")
    with open(html_path, 'w') as f:
        f.write(html_content)

    # Output payload
    result = {
        "visualization_html_path": html_path,
        "logic_summary": {
            "radius_mapping": "Sqrt scale for market cap, uniform 15px for ETFs",
            "color_scale": "d3.schemeCategory10 mapped to unique sectors",
            "clustering": "forceX/forceY targeting sector-specific coordinates arranged in a circle",
            "collision": "forceCollide based on scaled radius + 2px padding",
            "tooltip": "Div-based, shows ticker/name/sector for non-ETFs, hidden for ETFs",
            "legend": "Single HTML div with color swatches and sector names"
        }
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()