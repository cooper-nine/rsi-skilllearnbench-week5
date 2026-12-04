import os
import json

def main():
    # Read previous checkpoints to get data path
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoints = json.load(f)
    
    data_ready = checkpoints.get('checkpoint-data-ready', {})
    normalized_data_path = data_ready.get('normalized_dataset', '/tmp/normalized_stocks.json')
    
    # Load the normalized data to inspect structure
    if os.path.exists(normalized_data_path):
        with open(normalized_data_path, 'r') as f:
            data = json.load(f)
    else:
        data = []
    
    # Extract sectors for color scale domain
    sectors = sorted(list(set(item.get('sector', 'Unknown') for item in data if item.get('sector') != 'ETF')))
    
    # Generate the visualization.js content
    js_content = f'''// Deterministic Force Simulation Visualization using D3 v6
(function() {{
    // Configuration
    const width = 800;
    const height = 600;
    const margin = {{ top: 20, right: 20, bottom: 40, left: 20 }};
    
    // Scales
    const colorScale = d3.scaleOrdinal()
        .domain({json.dumps(sectors)})
        .range(d3.schemeCategory10);
    
    const radiusScale = d3.scaleSqrt()
        .domain([0, d3.max(data.filter(d => !d.isETF), d => d.marketCap) || 1])
        .range([5, 40]);
    
    const uniformRadius = 15; // For ETFs
    
    // Load data
    d3.json("{normalized_data_path}").then(function(data) {{
        // Preprocess data
        data.forEach(d => {{
            d.isETF = d.sector === 'ETF';
            d.marketCap = typeof d.marketCap === 'number' ? d.marketCap : 0;
            d.radius = d.isETF ? uniformRadius : radiusScale(d.marketCap);
        }});
        
        // Sort data deterministically
        data.sort((a, b) => {{
            if (a.sector !== b.sector) return a.sector.localeCompare(b.sector);
            return a.ticker.localeCompare(b.ticker);
        }});
        
        // Group by sector for cluster centers
        const sectors = [...new Set(data.map(d => d.sector))];
        const sectorCenters = {{}};
        const angleStep = (2 * Math.PI) / sectors.length;
        const radius = Math.min(width, height) / 3;
        
        sectors.forEach((sector, i) => {{
            const angle = i * angleStep;
            sectorCenters[sector] = {{
                x: width / 2 + radius * Math.cos(angle),
                y: height / 2 + radius * Math.sin(angle)
            }};
        }});
        
        // Initialize positions deterministically (radial layout by sector)
        const sectorCounts = {{}};
        data.forEach(d => {{
            if (!sectorCounts[d.sector]) sectorCounts[d.sector] = 0;
            const count = sectorCounts[d.sector];
            const sectorAngle = sectors.indexOf(d.sector) * angleStep;
            const spreadRadius = 50 + count * 25;
            d.x = sectorCenters[d.sector].x + spreadRadius * Math.cos(sectorAngle + count * 0.5);
            d.y = sectorCenters[d.sector].y + spreadRadius * Math.sin(sectorAngle + count * 0.5);
            sectorCounts[d.sector]++;
        }});
        
        // Create SVG
        const svg = d3.select("#bubble-chart")
            .attr("width", width)
            .attr("height", height)
            .attr("viewBox", [0, 0, width, height]);
        
        // Force simulation
        const simulation = d3.forceSimulation(data)
            .force("collide", d3.forceCollide(d => d.radius + 2).iterations(2))
            .force("x", d3.forceX(d => sectorCenters[d.sector].x).strength(0.1))
            .force("y", d3.forceY(d => sectorCenters[d.sector].y).strength(0.1))
            .stop();
        
        // Run simulation deterministically (fixed ticks)
        for (let i = 0; i < 300; ++i) simulation.tick();
        
        // Bind circles
        const circles = svg.selectAll("circle")
            .data(data)
            .enter()
            .append("circle")
            .attr("cx", d => d.x)
            .attr("cy", d => d.y)
            .attr("r", d => d.radius)
            .attr("fill", d => d.isETF ? "#cccccc" : colorScale(d.sector))
            .attr("stroke", "#333")
            .attr("stroke-width", 1)
            .style("cursor", d => d.isETF ? "default" : "pointer")
            .on("mouseover", function(event, d) {{
                if (d.isETF) return; // Skip ETFs
                const tooltip = d3.select("#tooltip");
                tooltip.classed("visible", true)
                    .html(`<strong>${{d.ticker}}</strong><br/>${{d.fullName}}<br/>${{d.sector}}`)
                    .style("left", (event.pageX + 10) + "px")
                    .style("top", (event.pageY - 10) + "px");
            }})
            .on("mouseout", function() {{
                d3.select("#tooltip").classed("visible", false);
            }})
            .on("click", function(event, d) {{
                if (d.isETF) return;
                highlightBubble(d.ticker);
            }});
        
        // Add ticker text (non-interactive)
        svg.selectAll("text")
            .data(data)
            .enter()
            .append("text")
            .attr("x", d => d.x)
            .attr("y", d => d.y)
            .attr("text-anchor", "middle")
            .attr("dy", ".3em")
            .text(d => d.ticker)
            .attr("font-size", d => Math.min(10, d.radius * 0.6))
            .attr("fill", "#fff")
            .attr("pointer-events", "none")
            .style("text-shadow", "1px 1px 2px #000");
        
        // Create legend
        const legend = d3.select("#legend");
        sectors.forEach(sector => {{
            legend.append("div")
                .style("display", "inline-block")
                .style("margin-right", "10px")
                .html(`<span style="background-color: ${{colorScale(sector)}}; width: 12px; height: 12px; display: inline-block; margin-right: 4px;"></span>${{sector}}`);
        }});
        
    }}).catch(function(error) {{
        console.error("Error loading data:", error);
    }});
    
    // Global function to highlight bubbles from table clicks
    window.highlightBubble = function(ticker) {{
        d3.selectAll("circle")
            .attr("stroke", "#333")
            .attr("stroke-width", 1);
        
        d3.selectAll("circle")
            .filter(d => d.ticker === ticker)
            .attr("stroke", "#ff0000")
            .attr("stroke-width", 3);
        
        // Also highlight table row
        d3.selectAll(".table-row")
            .classed("highlighted", false);
        d3.select(`#row-${{ticker}}`)
            .classed("highlighted", true);
    }};
    
    // Handle table click from HTML
    window.handleTableClick = function(ticker) {{
        highlightBubble(ticker);
    }};
}})();
'''
    
    # Write the visualization.js file
    output_path = '/root/output/js/visualization.js'
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        f.write(js_content)
    
    # Output checkpoint
    result = {
        "visualization_script": output_path,
        "features": [
            "deterministic_force_simulation",
            "ordinal_color_scale_sectors",
            "sqrt_scale_bubble_radius",
            "uniform_radius_etfs",
            "force_collide_prevent_overlap",
            "force_xy_sector_clusters",
            "deterministic_initial_positions",
            "hover_tooltips_non_etfs",
            "click_table_highlighting",
            "global_highlight_function"
        ]
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()