import json
import os

def main():
    # Read previous checkpoints to get data path and D3 path
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoints = json.load(f)
    
    data_path = checkpoints['checkpoint-data-prepared']['cleaned_descriptions_path']
    d3_path = checkpoints['checkpoint-lib-ready']['d3_library_path']
    
    # Load the stock data to inspect fields and generate visualization code
    with open(data_path, 'r') as f:
        stocks = json.load(f)
    
    # Ensure output directory exists
    output_js_dir = '/root/output/js'
    os.makedirs(output_js_dir, exist_ok=True)
    
    # Generate the visualization.js content
    viz_code = f'''
// D3 Force Simulation Visualization for Stock Data
// Deterministic initialization, sector clustering, interactive tooltips and table

(function() {{
    // Configuration
    const width = 1200;
    const height = 800;
    const margin = {{top: 40, right: 40, bottom: 60, left: 40}};
    
    // Color scale for sectors (will be populated dynamically)
    const sectorColors = {{}};
    
    // Load data
    d3.json("{data_path}").then(data => {{
        // Process data: parse market cap, identify ETFs
        const processedData = data.map(d => {{
            let marketCapNum = null;
            if (d.marketCap && typeof d.marketCap === 'string') {{
                // Parse market cap string like "1.64T", "500B", etc.
                const match = d.marketCap.match(/([\\d.]+)([TBMK]?)/i);
                if (match) {{
                    const value = parseFloat(match[1]);
                    const unit = match[2].toUpperCase();
                    const multipliers = {{'T': 1e12, 'B': 1e9, 'M': 1e6, 'K': 1e3, '': 1}};
                    marketCapNum = value * (multipliers[unit] || 1);
                }}
            }} else if (typeof d.marketCap === 'number') {{
                marketCapNum = d.marketCap;
            }}
            
            // ETFs typically have no market cap or very specific tickers
            const isETF = !marketCapNum || ['SPY', 'QQQ', 'VTI', 'VTV', 'VOO', 'VEA', 'VWO', 'XLU', 'XLV', 'XLF', 'GLD'].includes(d.ticker.toUpperCase());
            
            return {{
                ...d,
                marketCapNum: marketCapNum,
                isETF: isETF,
                radius: isETF ? 15 : Math.sqrt(marketCapNum || 1e9) / 1000 // Scale radius by market cap
            }};
        }});
        
        // Get unique sectors for color mapping
        const sectors = [...new Set(processedData.map(d => d.sector))].sort();
        const colorScale = d3.scaleOrdinal(d3.schemeCategory10).domain(sectors);
        
        // Assign colors to sectors
        sectors.forEach(sector => {{
            sectorColors[sector] = colorScale(sector);
        }});
        
        // Create SVG
        const svg = d3.select("#visualization-container")
            .append("svg")
            .attr("width", width)
            .attr("height", height)
            .attr("viewBox", [0, 0, width, height]);
        
        // Initialize nodes with deterministic grid positions
        const gridSize = Math.ceil(Math.sqrt(processedData.length));
        const cellWidth = (width - margin.left - margin.right) / gridSize;
        const cellHeight = (height - margin.top - margin.bottom) / gridSize;
        
        processedData.forEach((d, i) => {{
            const row = Math.floor(i / gridSize);
            const col = i % gridSize;
            d.x = margin.left + col * cellWidth + cellWidth / 2;
            d.y = margin.top + row * cellHeight + cellHeight / 2;
            d.fx = d.x; // Fix initial position
            d.fy = d.y;
        }});
        
        // Create force simulation
        const simulation = d3.forceSimulation(processedData)
            .force("charge", d3.forceManyBody().strength(-50))
            .force("collide", d3.forceCollide().radius(d => d.radius + 2).iterations(3))
            .force("x", d3.forceX(width / 2).strength(0.1))
            .force("y", d3.forceY(height / 2).strength(0.1))
            .stop();
        
        // Run simulation for fixed number of ticks for determinism
        for (let i = 0; i < 300; ++i) {{
            simulation.tick();
        }}
        
        // Release fixed positions after initialization
        processedData.forEach(d => {{
            d.fx = null;
            d.fy = null;
        }});
        
        // Restart simulation with relaxed forces for final layout
        simulation
            .alpha(0.3)
            .restart();
        
        // Draw bubbles
        const bubbles = svg.selectAll("circle")
            .data(processedData)
            .join("circle")
            .attr("r", d => d.radius)
            .attr("fill", d => sectorColors[d.sector] || "#999")
            .attr("stroke", "#fff")
            .attr("stroke-width", 2)
            .attr("cx", d => d.x)
            .attr("cy", d => d.y)
            .style("cursor", "pointer");
        
        // Tooltip element
        const tooltip = d3.select("#tooltip");
        
        // Mouseover events for non-ETF stocks
        bubbles.on("mouseover", function(event, d) {{
            if (!d.isETF) {{
                tooltip.classed("visible", true)
                    .html(`<strong>${{d.ticker}}</strong><br/>${{d["full name"]}}<br/>Sector: ${{d.sector}}`)
                    .style("left", (event.pageX + 10) + "px")
                    .style("top", (event.pageY - 10) + "px");
                
                d3.select(this).attr("stroke", "#000").attr("stroke-width", 3);
            }}
        }})
        .on("mouseout", function(event, d) {{
            if (!d.isETF) {{
                tooltip.classed("visible", false);
                d3.select(this).attr("stroke", "#fff").attr("stroke-width", 2);
            }}
        }})
        .on("click", function(event, d) {{
            // Trigger custom event to highlight table row
            const customEvent = new CustomEvent("bubble-click", {{detail: {{ticker: d.ticker}}}});
            document.dispatchEvent(customEvent);
            
            // Highlight clicked bubble
            bubbles.attr("stroke", "#fff").attr("stroke-width", 2);
            d3.select(this).attr("stroke", "#000").attr("stroke-width", 3);
        }});
        
        // Render data table
        renderTable(processedData);
        
        // Generate legend
        generateLegend(sectors, sectorColors);
        
    }}).catch(error => {{
        console.error("Error loading data:", error);
    }});
    
    // Function to format market cap as human-readable string
    function formatMarketCap(value) {{
        if (value === null || value === undefined) return "N/A";
        if (value >= 1e12) return (value / 1e12).toFixed(2) + "T";
        if (value >= 1e9) return (value / 1e9).toFixed(2) + "B";
        if (value >= 1e6) return (value / 1e6).toFixed(2) + "M";
        if (value >= 1e3) return (value / 1e3).toFixed(2) + "K";
        return value.toFixed(2);
    }}
    
    // Function to render data table
    function renderTable(data) {{
        const tableContainer = d3.select("#table-container");
        tableContainer.html("");
        
        const table = tableContainer.append("table")
            .attr("class", "data-table");
        
        // Header
        const thead = table.append("thead");
        const headerRow = thead.append("tr");
        ["Ticker", "Company Name", "Sector", "Market Cap"].forEach(col => {{
            headerRow.append("th").text(col);
        }});
        
        // Body
        const tbody = table.append("tbody");
        const rows = tbody.selectAll("tr")
            .data(data)
            .join("tr")
            .attr("class", d => `row-${{d.ticker.replace(/[^a-zA-Z0-9]/g, "")}}`)
            .style("cursor", "pointer");
        
        rows.append("td").text(d => d.ticker);
        rows.append("td").text(d => d["full name"]);
        rows.append("td").text(d => d.sector);
        rows.append("td").text(d => formatMarketCap(d.marketCapNum));
        
        // Click events on table rows
        rows.on("click", function(event, d) {{
            // Highlight table row
            rows.style("background-color", null);
            d3.select(this).style("background-color", "#e0e0e0");
            
            // Trigger custom event to highlight bubble
            const customEvent = new CustomEvent("table-click", {{detail: {{ticker: d.ticker}}}});
            document.dispatchEvent(customEvent);
        }});
    }}
    
    // Function to generate legend
    function generateLegend(sectors, colors) {{
        const legendContainer = d3.select("#legend-container");
        legendContainer.html("");
        
        sectors.forEach(sector => {{
            const legendItem = legendContainer.append("div")
                .attr("class", "legend-item");
            
            legendItem.append("div")
                .attr("class", "legend-color")
                .style("background-color", colors[sector]);
            
            legendItem.append("span").text(sector);
        }});
    }}
    
    // Event listeners for cross-highlighting
    document.addEventListener("bubble-click", function(e) {{
        const ticker = e.detail.ticker;
        const safeTicker = ticker.replace(/[^a-zA-Z0-9]/g, "");
        d3.selectAll(".data-table tr").style("background-color", null);
        d3.select(`.row-${{safeTicker}}`).style("background-color", "#e0e0e0");
    }});
    
    document.addEventListener("table-click", function(e) {{
        const ticker = e.detail.ticker;
        d3.selectAll("circle").attr("stroke", "#fff").attr("stroke-width", 2);
        d3.selectAll("circle").filter(d => d.ticker === ticker)
            .attr("stroke", "#000").attr("stroke-width", 3);
    }});
    
}})();
'''
    
    # Write the visualization.js file
    viz_path = os.path.join(output_js_dir, 'visualization.js')
    with open(viz_path, 'w') as f:
        f.write(viz_code)
    
    # Prepare checkpoint payload
    result = {
        "visualization_js_path": viz_path,
        "d3_library_path": d3_path,
        "data_source_path": data_path,
        "record_count": len(stocks)
    }
    
    # Print the result as JSON
    print(json.dumps(result))

if __name__ == '__main__':
    main()