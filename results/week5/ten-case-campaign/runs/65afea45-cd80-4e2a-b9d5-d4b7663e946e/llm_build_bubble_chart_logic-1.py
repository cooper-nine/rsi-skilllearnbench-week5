import json
import os

def main():
    # Read previous checkpoint to get data paths
    with open('/tmp/checkpoint.json', 'r') as f:
        prev_checkpoint = json.load(f)
    
    data_path = prev_checkpoint['checkpoint-data-prepared']['processed_data']
    d3_lib_path = prev_checkpoint['checkpoint-data-prepared']['d3_library']
    
    # Load the processed stock data
    with open(data_path, 'r') as f:
        stocks = json.load(f)
    
    # Filter out ETFs for the bubble chart (only individual stocks)
    individual_stocks = [s for s in stocks if not s['is_etf']]
    
    # Get unique sectors for color scale
    sectors = sorted(list(set(s['sector'] for s in individual_stocks)))
    
    # Generate the HTML file with D3.js logic
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Bubble Chart</title>
    <script src="{d3_lib_path}"></script>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        #chart {{
            background-color: white;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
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
    </style>
</head>
<body>
    <div id="chart"></div>
    <div class="tooltip" id="tooltip"></div>
    <div class="legend" id="legend"></div>
    
    <script>
        // Data from Python processing
        const stocks = {json.dumps(individual_stocks)};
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
        const marketCaps = stocks.map(s => s.marketCap_raw).filter(v => v !== null);
        const minCap = Math.min(...marketCaps);
        const maxCap = Math.max(...marketCaps);
        
        const sizeScale = d3.scaleSqrt()
            .domain([minCap, maxCap])
            .range([10, 40]);
        
        // Prepare nodes for force simulation
        const nodes = stocks.map((stock, i) => ({{
            ...stock,
            x: width / 2 + (i % 10) * 20 - 100,
            y: height / 2 + Math.floor(i / 10) * 20 - 100,
            vx: 0,
            vy: 0,
            radius: sizeScale(stock.marketCap_raw)
        }}));
        
        // Create force simulation
        const simulation = d3.forceSimulation(nodes)
            .force("charge", d3.forceManyBody().strength(-50))
            .force("collide", d3.forceCollide().radius(d => d.radius + 2).iterations(2))
            .force("x", d3.forceX(width / 2).strength(0.1))
            .force("y", d3.forceY(height / 2).strength(0.1))
            .on("tick", ticked);
        
        // Add sector-based clustering by adjusting forceX and forceY targets
        const sectorCenters = {{}};
        const sectorCounts = {{}};
        
        // Calculate center positions for each sector
        sectors.forEach((sector, i) => {{
            const angle = (i / sectors.length) * 2 * Math.PI;
            const radius = 150;
            sectorCenters[sector] = {{
                x: width / 2 + Math.cos(angle) * radius,
                y: height / 2 + Math.sin(angle) * radius
            }};
            sectorCounts[sector] = 0;
        }});
        
        // Update forces to cluster by sector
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
            .on("mouseover", function(event, d) {{
                // Show tooltip only for non-ETF stocks (which we already filtered)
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
                // Toggle selected class
                d3.select(this).classed("selected", !d3.select(this).classed("selected"));
                event.stopPropagation();
            }});
        
        // Click on background to deselect all
        svg.on("click", function() {{
            d3.selectAll(".bubble").classed("selected", false);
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
    </script>
</body>
</html>"""
    
    # Write HTML file
    output_path = "/root/output/bubble_chart.html"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    # Print checkpoint result
    result = {
        "chart_html": output_path,
        "stock_count": len(individual_stocks),
        "sector_count": len(sectors)
    }
    print(json.dumps(result))

if __name__ == "__main__":
    main()