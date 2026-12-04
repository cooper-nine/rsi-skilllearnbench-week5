import os
import json

def main():
    # Read previous checkpoints to get data paths and configuration
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoint = json.load(f)
    
    assets_info = checkpoint.get('checkpoint-assets-ready', {})
    data_prepared_info = checkpoint.get('checkpoint-data-prepared', {})
    
    d3_path = assets_info.get('d3_path', '/root/output/js/d3.v6.min.js')
    data_dir = assets_info.get('data_dir', '/root/output/data')
    css_dir = assets_info.get('css_dir', '/root/output/css')
    
    # Ensure output directory exists for the visualization code
    output_js_dir = os.path.dirname(d3_path)
    os.makedirs(output_js_dir, exist_ok=True)
    
    # Generate the visualization.js content
    visualization_code = '''
// D3 Force Simulation Visualization for Stocks
// Loads data from prepared JSON, simulates force layout, and renders interactive bubbles.

(function() {
    // Configuration
    const width = 960;
    const height = 600;
    const margin = { top: 20, right: 20, bottom: 30, left: 20 };
    
    // Color scale for sectors (categorical)
    const colorScale = d3.scaleOrdinal(d3.schemeCategory10);
    
    // Create SVG container
    const svg = d3.select("#visualization-container")
        .append("svg")
        .attr("width", width)
        .attr("height", height)
        .attr("viewBox", [0, 0, width, height]);
    
    // Tooltip element (created in HTML, styled via CSS)
    const tooltip = d3.select("#tooltip");
    
    // Load data
    d3.json("data/stocks.json").then(data => {
        if (!data || data.length === 0) {
            console.error("No data loaded");
            return;
        }

        // Process data: parse marketCap, identify ETFs
        const nodes = data.map(d => {
            const marketCap = parseFloat(d.marketCap);
            const isETF = isNaN(marketCap) || d.marketCap === null || d.marketCap === undefined || d.marketCap === "";
            return {
                id: d.ticker,
                ticker: d.ticker,
                name: d.name,
                sector: d.sector,
                marketCap: isETF ? 0 : marketCap,
                isETF: isETF,
                radius: isETF ? 15 : Math.sqrt(marketCap) / 1000 // Scale radius by marketCap
            };
        });

        // Filter out non-stock entities if necessary, but keep ETFs for visualization (uniform size)
        // The requirement says "Size circles by numeric marketCap (uniform size for ETFs)"
        // So we keep ETFs but give them uniform size.

        // Create force simulation
        const simulation = d3.forceSimulation(nodes)
            .force("charge", d3.forceManyBody().strength(-50))
            .force("collide", d3.forceCollide().radius(d => d.radius + 2).iterations(2))
            .force("x", d3.forceX(width / 2).strength(d => {
                // Cluster by sector: assign x position based on sector index
                const sectors = [...new Set(nodes.map(n => n.sector))].sort();
                const sectorIndex = sectors.indexOf(d.sector);
                const sectorCount = sectors.length;
                const sectorWidth = width / sectorCount;
                return (sectorIndex * sectorWidth) + (sectorWidth / 2);
            }).strength(0.1))
            .force("y", d3.forceY(height / 2).strength(0.1));

        // Draw nodes (circles)
        const node = svg.append("g")
            .selectAll("circle")
            .data(nodes)
            .join("circle")
            .attr("r", d => d.radius)
            .attr("fill", d => colorScale(d.sector))
            .attr("stroke", "#fff")
            .attr("stroke-width", 1.5)
            .attr("class", d => `stock-node ${d.isETF ? 'etf-node' : 'stock-bubble'}`)
            .call(d3.drag()
                .on("start", dragstarted)
                .on("drag", dragged)
                .on("end", dragended));

        // Tooltip logic: show on hover, exclude ETFs
        node.on("mouseover", function(event, d) {
            if (d.isETF) return; // Exclude ETFs from tooltip
            
            tooltip.style("opacity", 1)
                   .html(`<strong>${d.ticker}</strong><br/>${d.name}<br/>Sector: ${d.sector}`)
                   .style("left", (event.pageX + 10) + "px")
                   .style("top", (event.pageY - 10) + "px");
        })
        .on("mouseout", function() {
            tooltip.style("opacity", 0);
        });

        // Click handler: toggle 'selected' class on circle and corresponding table row
        node.on("click", function(event, d) {
            // Toggle selected class on the clicked circle
            d3.select(this).classed("selected", !d3.select(this).classed("selected"));
            
            // Toggle selected class on the corresponding table row
            const row = d3.select(`#stock-table-row-${d.ticker}`);
            if (!row.empty()) {
                row.classed("selected", !row.classed("selected"));
            }
        });

        // Update positions on simulation tick
        simulation.on("tick", () => {
            node.attr("cx", d => d.x)
                .attr("cy", d => d.y);
        });

        // Render legend as a div outside SVG
        renderLegend(colorScale, [...new Set(nodes.map(n => n.sector))].sort());

    }).catch(err => {
        console.error("Error loading data:", err);
    });

    // Legend rendering function
    function renderLegend(colorScale, sectors) {
        const legendContainer = d3.select("#legend-container");
        legendContainer.html(""); // Clear existing legend
        
        const legendItems = legendContainer.selectAll(".legend-item")
            .data(sectors)
            .join("div")
            .attr("class", "legend-item")
            .style("display", "flex")
            .style("align-items", "center")
            .style("margin-bottom", "5px");
        
        legendItems.append("div")
            .attr("class", "legend-color")
            .style("width", "20px")
            .style("height", "20px")
            .style("background-color", d => colorScale(d))
            .style("margin-right", "10px")
            .style("border-radius", "4px");
        
        legendItems.append("span")
            .text(d => d);
    }

    // Drag functions for interactivity
    function dragstarted(event, d) {
        if (!event.active) simulation.alphaTarget(0.3).restart();
        d.fx = d.x;
        d.fy = d.y;
    }

    function dragged(event, d) {
        d.fx = event.x;
        d.fy = event.y;
    }

    function dragended(event, d) {
        if (!event.active) simulation.alphaTarget(0);
        d.fx = null;
        d.fy = null;
    }

})();
'''
    
    # Write the visualization.js file
    output_file = os.path.join(output_js_dir, "visualization.js")
    with open(output_file, 'w') as f:
        f.write(visualization_code.strip())
    
    # Prepare output payload
    result = {
        "visualization_js_path": output_file,
        "d3_library_path": d3_path,
        "data_directory": data_dir,
        "css_directory": css_dir
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()