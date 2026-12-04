
// Deterministic Bubble Chart Visualization using D3.js v6
(function() {
    const data = [{"ticker": "AAPL", "sector": "Information Technology", "full_name": "Apple Inc.", "marketCap": 2676055080960.0, "is_etf": false}, {"ticker": "AMD", "sector": "Information Technology", "full_name": "Advanced Micro Devices, Inc.", "marketCap": 184640258048.0, "is_etf": false}, {"ticker": "AMZN", "sector": "Information Technology", "full_name": "Amazon.com, Inc.", "marketCap": 1641026945024.0, "is_etf": false}, {"ticker": "BA", "sector": "Industry", "full_name": "The Boeing Company", "marketCap": 113843945472.0, "is_etf": false}, {"ticker": "BAC", "sector": "Financial", "full_name": "Bank of America Corporation", "marketCap": 345982500864.0, "is_etf": false}, {"ticker": "BLK", "sector": "Financial", "full_name": "BlackRock, Inc.", "marketCap": 112296706048.0, "is_etf": false}, {"ticker": "C", "sector": "Financial", "full_name": "Citigroup Inc.", "marketCap": 113604034560.0, "is_etf": false}, {"ticker": "CLR", "sector": "Energy", "full_name": "Continental Resources, Inc.", "marketCap": 22289037312.0, "is_etf": false}, {"ticker": "CSCO", "sector": "Information Technology", "full_name": "Cisco Systems, Inc.", "marketCap": 232508899328.0, "is_etf": false}, {"ticker": "CSL", "sector": "Industry", "full_name": "Carlisle Companies Incorporated", "marketCap": 12796552192.0, "is_etf": false}, {"ticker": "DVN", "sector": "Energy", "full_name": "Devon Energy Corporation", "marketCap": 39456538624.0, "is_etf": false}, {"ticker": "EOG", "sector": "Energy", "full_name": "EOG Resources, Inc.", "marketCap": 67788046336.0, "is_etf": false}, {"ticker": "FB", "sector": "Information Technology", "full_name": "Meta Platforms, Inc.", "marketCap": 589272776704.0, "is_etf": false}, {"ticker": "FDX", "sector": "Industry", "full_name": "FedEx Corporation", "marketCap": 58004361216.0, "is_etf": false}, {"ticker": "GE", "sector": "Industry", "full_name": "General Electric Company", "marketCap": 105084002304.0, "is_etf": false}, {"ticker": "GLD", "sector": "ETF", "full_name": "SPDR Gold Shares", "marketCap": null, "is_etf": true}, {"ticker": "HFC", "sector": "Energy", "full_name": "HF Sinclair Corporation", "marketCap": 5931642880.0, "is_etf": false}, {"ticker": "HON", "sector": "Industry", "full_name": "Honeywell International Inc.", "marketCap": 133542674432.0, "is_etf": false}, {"ticker": "INTC", "sector": "Information Technology", "full_name": "Intel Corporation", "marketCap": 193216397312.0, "is_etf": false}, {"ticker": "JPM", "sector": "Financial", "full_name": "JPMorgan Chase & Co.", "marketCap": 413688692736.0, "is_etf": false}, {"ticker": "MA", "sector": "Financial", "full_name": "Mastercard Incorporated", "marketCap": 339492438016.0, "is_etf": false}, {"ticker": "MET", "sector": "Financial", "full_name": "MetLife, Inc.", "marketCap": 56476585984.0, "is_etf": false}, {"ticker": "MMM", "sector": "Industry", "full_name": "3M Company", "marketCap": 84705558528.0, "is_etf": false}, {"ticker": "MPC", "sector": "Energy", "full_name": "Marathon Petroleum Corporation", "marketCap": 45047865344.0, "is_etf": false}, {"ticker": "MRO", "sector": "Energy", "full_name": "Marathon Oil Corporation", "marketCap": 16939173888.0, "is_etf": false}, {"ticker": "MSFT", "sector": "Information Technology", "full_name": "Microsoft Corporation", "marketCap": 2252284624896.0, "is_etf": false}, {"ticker": "NEE", "sector": "Energy", "full_name": "NextEra Energy, Inc.", "marketCap": 161670889472.0, "is_etf": false}, {"ticker": "NFLX", "sector": "Information Technology", "full_name": "Netflix, Inc.", "marketCap": 168972320768.0, "is_etf": false}, {"ticker": "NLSN", "sector": "Industry", "full_name": "Nielsen Holdings plc", "marketCap": 8785813504.0, "is_etf": false}, {"ticker": "NVDA", "sector": "Information Technology", "full_name": "NVIDIA Corporation", "marketCap": 659208732672.0, "is_etf": false}, {"ticker": "PXD", "sector": "Energy", "full_name": "Pioneer Natural Resources Company", "marketCap": 58258157568.0, "is_etf": false}, {"ticker": "QQQ", "sector": "ETF", "full_name": "Invesco QQQ Trust", "marketCap": null, "is_etf": true}, {"ticker": "RHI", "sector": "Industry", "full_name": "Robert Half International Inc.", "marketCap": 13321060352.0, "is_etf": false}, {"ticker": "RY", "sector": "Financial", "full_name": "Royal Bank of Canada", "marketCap": 159908069376.0, "is_etf": false}, {"ticker": "SCHW", "sector": "Financial", "full_name": "The Charles Schwab Corporation", "marketCap": 163315810304.0, "is_etf": false}, {"ticker": "SPY", "sector": "ETF", "full_name": "SPDR S&P 500 ETF Trust", "marketCap": null, "is_etf": true}, {"ticker": "TRGP", "sector": "Energy", "full_name": "Targa Resources Corp.", "marketCap": 16051697664.0, "is_etf": false}, {"ticker": "TSLA", "sector": "Industry", "full_name": "Tesla, Inc.", "marketCap": 935729627136.0, "is_etf": false}, {"ticker": "TSM", "sector": "Information Technology", "full_name": "Taiwan Semiconductor Manufacturing Company Limited", "marketCap": 553428582400.0, "is_etf": false}, {"ticker": "UPS", "sector": "Industry", "full_name": "United Parcel Service, Inc.", "marketCap": 175445098496.0, "is_etf": false}, {"ticker": "V", "sector": "Financial", "full_name": "Visa Inc.", "marketCap": 425984884736.0, "is_etf": false}, {"ticker": "VEA", "sector": "ETF", "full_name": "Vanguard FTSE Developed Markets Index Fund ETF Shares", "marketCap": null, "is_etf": true}, {"ticker": "VOO", "sector": "ETF", "full_name": "Vanguard S&P 500 ETF", "marketCap": null, "is_etf": true}, {"ticker": "VTV", "sector": "ETF", "full_name": "Vanguard Value Index Fund ETF Shares", "marketCap": null, "is_etf": true}, {"ticker": "VWO", "sector": "ETF", "full_name": "Vanguard FTSE Emerging Markets Index Fund ETF Shares", "marketCap": null, "is_etf": true}, {"ticker": "WFC", "sector": "Financial", "full_name": "Wells Fargo & Company", "marketCap": 196144660480.0, "is_etf": false}, {"ticker": "XLF", "sector": "ETF", "full_name": "Financial Select Sector SPDR Fund", "marketCap": null, "is_etf": true}, {"ticker": "XLU", "sector": "ETF", "full_name": "Utilities Select Sector SPDR Fund", "marketCap": null, "is_etf": true}, {"ticker": "XLV", "sector": "ETF", "full_name": "The Select Sector SPDR Trust - The Health Care Select Sector SPDR Fund", "marketCap": null, "is_etf": true}, {"ticker": "XOM", "sector": "Energy", "full_name": "Exxon Mobil Corporation", "marketCap": 358105841664.0, "is_etf": false}];
    const sectors = ["ETF", "Energy", "Financial", "Industry", "Information Technology"];
    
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
    function getRadius(d) {
        if (d.is_etf) return 15; // Uniform size for ETFs
        const maxCap = d3.max(data, d => d.marketCap);
        const minCap = d3.min(data, d => d.marketCap);
        const scale = d3.scaleSqrt().domain([minCap, maxCap]).range([10, 40]);
        return scale(d.marketCap);
    }
    
    // Pre-calculate radii
    data.forEach(d => {
        d.r = getRadius(d);
        // Initial deterministic position based on index to avoid randomness
        const sectorIndex = sectors.indexOf(d.sector);
        const sectorCount = sectors.length;
        const angle = (sectorIndex / sectorCount) * 2 * Math.PI;
        const radius = 150;
        d.x = width / 2 + Math.cos(angle) * radius;
        d.y = height / 2 + Math.sin(angle) * radius;
    });
    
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
    function ticked() {
        circles.attr("cx", d => d.x).attr("cy", d => d.y);
        labels.attr("x", d => d.x).attr("y", d => d.y);
    }
    
    // Tooltip handling
    const tooltip = d3.select("#tooltip");
    
    function handleMouseOver(event, d) {
        if (d.is_etf) return;
        tooltip.style("opacity", 1)
            .html(`<strong>${d.ticker}</strong><br/>${d.full_name}<br/>${d.sector}`)
            .style("left", (event.pageX + 10) + "px")
            .style("top", (event.pageY - 10) + "px");
        d3.select(this).attr("stroke", "#000").attr("stroke-width", 3);
    }</strong><br/>${d.full_name}<br/>${d.sector}`)
            .style("left", (event.pageX + 10) + "px")
            .style("top", (event.pageY - 10) + "px");
        d3.select(this).attr("stroke", "#000").attr("stroke-width", 3);
    }
    
    function handleMouseOut(event, d) {
        tooltip.style("opacity", 0);
        d3.select(this).attr("stroke", "#fff").attr("stroke-width", 1.5);
    }
    
    // Click handling for bidirectional interaction
    function handleClick(event, d) {
        // Highlight table row
        d3.selectAll(".table-row").classed("highlighted", false);
        const row = d3.select(`#row-${d.ticker}`);
        if (!row.empty()) {
            row.classed("highlighted", true);
            row.node().scrollIntoView({ behavior: "smooth", block: "center" });
        }
        
        // Highlight bubble
        d3.selectAll(".bubble").classed("selected", false);
        d3.select(this).classed("selected", true);
    }
    
    // Expose function to highlight bubble from table click
    window.highlightBubble = function(ticker) {
        d3.selectAll(".bubble").classed("selected", false);
        d3.selectAll(".bubble")
            .filter(d => d.ticker === ticker)
            .classed("selected", true);
            
        // Optional: Center view on selected bubble (simple scroll)
        const node = d3.selectAll(".bubble").filter(d => d.ticker === ticker).node();
        if (node) {
            const rect = node.getBoundingClientRect();
            // Could implement scrolling logic here if needed
        }
    };
    
    // Build Legend
    const legendDiv = d3.select("#legend");
    sectors.forEach(sector => {
        const item = legendDiv.append("div").attr("class", "legend-item");
        item.append("span")
            .attr("class", "legend-color")
            .style("background-color", colorScale(sector));
        item.append("span").text(sector);
    });
    
    // Stop simulation after fixed ticks for determinism
    simulation.stop();
    for (let i = 0; i < 300; i++) {
        simulation.tick();
    }
    ticked(); // Final render
    
})();
