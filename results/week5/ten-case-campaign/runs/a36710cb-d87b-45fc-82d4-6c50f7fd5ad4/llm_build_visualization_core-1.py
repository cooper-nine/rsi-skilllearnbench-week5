import os
import json

def main():
    # Read the previous checkpoint to get the path to the prepared stocks data
    with open('/tmp/checkpoint.json', 'r') as f:
        prev_checkpoint = json.load(f)
    
    stocks_path = prev_checkpoint['checkpoint-prepared-assets']['stocks_json']
    
    # Load the stock data to inspect it for generating appropriate JS logic
    with open(stocks_path, 'r') as f:
        stocks_data = json.load(f)
    
    # Determine column names dynamically if possible, otherwise assume standard ones
    # We need: ticker, sector, marketCap (or similar)
    if stocks_data:
        first_item = stocks_data[0]
        keys = list(first_item.keys())
        
        # Identify ticker key
        ticker_key = None
        for k in ['ticker', 'symbol', 'Ticker', 'Symbol']:
            if k in keys:
                ticker_key = k
                break
        if not ticker_key:
            ticker_key = keys[0] # Fallback
            
        # Identify sector key
        sector_key = None
        for k in ['sector', 'Sector', 'industry', 'Industry']:
            if k in keys:
                sector_key = k
                break
        if not sector_key:
            sector_key = keys[1] if len(keys) > 1 else keys[0]

        # Identify market cap key
        market_cap_key = None
        for k in ['marketCap', 'market_cap', 'MarketCap', 'Market_Cap', 'cap']:
            if k in keys:
                market_cap_key = k
                break
        if not market_cap_key:
            # Fallback: look for any key containing 'cap' or 'value'
            for k in keys:
                if 'cap' in k.lower() or 'value' in k.lower():
                    market_cap_key = k
                    break
            if not market_cap_key:
                market_cap_key = None # Will handle in JS as missing
    else:
        ticker_key = 'ticker'
        sector_key = 'sector'
        market_cap_key = 'marketCap'

    # Generate the JavaScript code
    js_code = f"""
// D3 v6 Force Simulation Visualization Logic
// Deterministic bubble chart clustering by sector

(function() {{
    // Configuration
    const width = 800;
    const height = 600;
    const margin = 40;
    const fixedTicks = 300; // Fixed number of ticks for determinism
    
    // Keys derived from Python preprocessing
    const KEY_TICKER = '{ticker_key}';
    const KEY_SECTOR = '{sector_key}';
    const KEY_MARKET_CAP = '{market_cap_key}';
    
    // Color scale for sectors (categorical)
    const colorScale = d3.scaleOrdinal(d3.schemeCategory10);
    
    // Size scale setup
    // We will calculate radius manually based on sqrt(marketCap) to ensure control
    const minRadius = 5;
    const maxRadius = 40;
    
    // Load data
    d3.json('{stocks_path}').then(data => {{
        
        // Pre-process data: parse numbers and filter invalid entries
        const nodes = data.map(d => {{
            let marketCap = parseFloat(d[KEY_MARKET_CAP]);
            if (isNaN(marketCap)) {{
                // Treat as ETF or missing data: assign fixed uniform size
                marketCap = 1000; // Arbitrary base value for uniform sizing
            }}
            
            return {{
                id: d[KEY_TICKER],
                sector: d[KEY_SECTOR],
                marketCap: marketCap,
                radius: Math.sqrt(marketCap) / 1000, // Scaling factor adjustment
                isETF: isNaN(parseFloat(d[KEY_MARKET_CAP]))
            }};
        }});
        
        // Normalize radii to fit within min/max bounds
        const radii = nodes.map(n => n.radius);
        const minR = d3.min(radii);
        const maxR = d3.max(radii);
        
        nodes.forEach(n => {{
            if (n.isETF) {{
                n.radius = 15; // Fixed size for ETFs
            }} else {{
                // Linear interpolation to [minRadius, maxRadius]
                if (maxR === minR) {{
                    n.radius = (minRadius + maxRadius) / 2;
                }} else {{
                    n.radius = minRadius + (n.radius - minR) * (maxRadius - minRadius) / (maxR - minR);
                }}
            }}
        }});

        // Setup SVG
        const svg = d3.select("#visualization-container")
            .append("svg")
            .attr("width", width)
            .attr("height", height)
            .attr("viewBox", [0, 0, width, height])
            .style("overflow", "hidden");

        // Create groups for sectors to center them
        const sectors = [...new Set(nodes.map(n => n.sector))];
        const sectorCenters = {{}};
        const sectorWidth = (width - 2 * margin) / sectors.length;
        
        sectors.forEach((sec, i) => {{
            sectorCenters[sec] = margin + (i * sectorWidth) + (sectorWidth / 2);
        }});

        // Initialize forces
        const simulation = d3.forceSimulation(nodes)
            .force("x", d3.forceX(d => sectorCenters[d.sector]).strength(0.1))
            .force("y", d3.forceY(height / 2).strength(0.1))
            .force("collide", d3.forceCollide(d => d.radius + 2).iterations(2))
            .force("charge", d3.forceManyBody().strength(-50))
            .stop(); // Stop auto-start, we will run manually

        // Run simulation for fixed ticks for determinism
        for (let i = 0; i < fixedTicks; i++) {{
            simulation.tick();
        }}

        // Render bubbles
        const bubbles = svg.selectAll("circle")
            .data(nodes)
            .enter()
            .append("circle")
            .attr("r", d => d.radius)
            .attr("fill", d => colorScale(d.sector))
            .attr("stroke", "#fff")
            .attr("stroke-width", 1.5)
            .attr("cx", d => d.x)
            .attr("cy", d => d.y)
            .style("cursor", "pointer");

        // Render labels
        const labels = svg.selectAll("text")
            .data(nodes)
            .enter()
            .append("text")
            .text(d => d.id)
            .attr("x", d => d.x)
            .attr("y", d => d.y)
            .attr("dy", ".35em")
            .attr("text-anchor", "middle")
            .attr("font-size", d => Math.min(12, d.radius * 0.8) + "px")
            .attr("fill", "#000")
            .attr("pointer-events", "none") // Let clicks pass through to circle
            .style("font-weight", "bold");

        // Tooltip element (created dynamically if not exists)
        let tooltip = d3.select("#tooltip");
        if (tooltip.empty()) {{
            tooltip = d3.select("body").append("div")
                .attr("id", "tooltip")
                .style("position", "absolute")
                .style("padding", "10px")
                .style("background", "rgba(0, 0, 0, 0.8)")
                .style("color", "#fff")
                .style("border-radius", "4px")
                .style("pointer-events", "none")
                .style("opacity", 0)
                .style("transition", "opacity 0.2s")
                .style("z-index", 1000);
        }}

        // Event Listeners
        bubbles
            .on("mouseover", function(event, d) {{
                // Exclude ETFs from tooltips
                if (d.isETF) return;
                
                tooltip
                    .style("opacity", 1)
                    .html(`<strong>${{d.id}}</strong><br/>Sector: ${{d.sector}}<br/>Market Cap: ${{d.marketCap.toLocaleString()}}`)
                    .style("left", (event.pageX + 10) + "px")
                    .style("top", (event.pageY - 10) + "px");
                
                d3.select(this).attr("stroke", "#000").attr("stroke-width", 3);
            }})
            .on("mouseout", function(event, d) {{
                if (d.isETF) return;
                
                tooltip.style("opacity", 0);
                d3.select(this).attr("stroke", "#fff").attr("stroke-width", 1.5);
            }})
            .on("click", function(event, d) {{
                // Trigger custom event
                const customEvent = new CustomEvent('stock-selected', {{
                    detail: {{ ticker: d.id }}
                }});
                window.dispatchEvent(customEvent);
                
                // Visual feedback for click
                d3.selectAll("circle").attr("stroke", "#fff").attr("stroke-width", 1.5);
                d3.select(this).attr("stroke", "#000").attr("stroke-width", 3);
            }});

    }}).catch(err => {{
        console.error("Error loading stock data:", err);
    }});
}})();
"""

    # Ensure output directory exists
    output_dir = '/root/output/js'
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, 'visualization.js')
    
    with open(output_path, 'w') as f:
        f.write(js_code)
    
    # Output the result as a JSON object with the path
    result = {
        "visualization_js": output_path
    }
    
    print(json.dumps(result))

if __name__ == '__main__':
    main()