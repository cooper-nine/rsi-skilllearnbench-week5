import os
import json

def main():
    # Read previous checkpoints
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoint = json.load(f)
    
    # Get prepared data from checkpoint-data-prepared
    data_payload = checkpoint.get('checkpoint-data-prepared', {})
    stocks = data_payload.get('stocks', [])
    
    # Ensure we have data
    if not stocks:
        raise ValueError("No stock data found in checkpoint-data-prepared")
    
    # Prepare the JavaScript code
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

    // Draw bubbles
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

    // 6. Render Legend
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
    output_dir = "/root/output/js"
    os.makedirs(output_dir, exist_ok=True)
    js_path = os.path.join(output_dir, "visualization.js")
    
    with open(js_path, 'w', encoding='utf-8') as f:
        f.write(js_code)
    
    # Output result
    result = {
        "visualization_js_path": js_path,
        "features_implemented": [
            "data_parsing",
            "linear_radius_scale",
            "ordinal_color_scale",
            "force_simulation_with_clustering",
            "deterministic_initial_positions",
            "svg_bubble_rendering",
            "hover_tooltips",
            "html_legend",
            "html_table",
            "click_synchronization"
        ]
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()