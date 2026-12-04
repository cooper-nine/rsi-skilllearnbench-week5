
(function() {
    const data = [{"ticker": "AMZN", "sector": "Information Technology", "full_name": "1608000.0", "marketCap": 1641026945024.0, "is_etf": false}, {"ticker": "MSFT", "sector": "Information Technology", "full_name": "181000.0", "marketCap": 2252284624896.0, "is_etf": false}, {"ticker": "AAPL", "sector": "Information Technology", "full_name": "100000.0", "marketCap": 2676055080960.0, "is_etf": false}, {"ticker": "INTC", "sector": "Information Technology", "full_name": "121100.0", "marketCap": 193216397312.0, "is_etf": false}, {"ticker": "NFLX", "sector": "Information Technology", "full_name": "11300.0", "marketCap": 168972320768.0, "is_etf": false}, {"ticker": "CSCO", "sector": "Information Technology", "full_name": "79500.0", "marketCap": 232508899328.0, "is_etf": false}, {"ticker": "AMD", "sector": "Information Technology", "full_name": "15500.0", "marketCap": 184640258048.0, "is_etf": false}, {"ticker": "FB", "sector": "Information Technology", "full_name": "71970.0", "marketCap": 589272776704.0, "is_etf": false}, {"ticker": "NVDA", "sector": "Information Technology", "full_name": "", "marketCap": 659208732672.0, "is_etf": false}, {"ticker": "TSM", "sector": "Information Technology", "full_name": "54193.0", "marketCap": 553428582400.0, "is_etf": false}, {"ticker": "BA", "sector": "Industry", "full_name": "142000.0", "marketCap": 113843945472.0, "is_etf": false}, {"ticker": "TSLA", "sector": "Industry", "full_name": "99290.0", "marketCap": 935729627136.0, "is_etf": false}, {"ticker": "CSL", "sector": "Industry", "full_name": "11000.0", "marketCap": 12796552192.0, "is_etf": false}, {"ticker": "FDX", "sector": "Industry", "full_name": "384000.0", "marketCap": 58004361216.0, "is_etf": false}, {"ticker": "GE", "sector": "Industry", "full_name": "168000.0", "marketCap": 105084002304.0, "is_etf": false}, {"ticker": "HON", "sector": "Industry", "full_name": "99000.0", "marketCap": 133542674432.0, "is_etf": false}, {"ticker": "MMM", "sector": "Industry", "full_name": "95000.0", "marketCap": 84705558528.0, "is_etf": false}, {"ticker": "NLSN", "sector": "Industry", "full_name": "14000.0", "marketCap": 8785813504.0, "is_etf": false}, {"ticker": "RHI", "sector": "Industry", "full_name": "14600.0", "marketCap": 13321060352.0, "is_etf": false}, {"ticker": "UPS", "sector": "Industry", "full_name": "267890.0", "marketCap": 175445098496.0, "is_etf": false}, {"ticker": "MPC", "sector": "Energy", "full_name": "17700.0", "marketCap": 45047865344.0, "is_etf": false}, {"ticker": "CLR", "sector": "Energy", "full_name": "1254.0", "marketCap": 22289037312.0, "is_etf": false}, {"ticker": "HFC", "sector": "Energy", "full_name": "4208.0", "marketCap": 5931642880.0, "is_etf": false}, {"ticker": "MRO", "sector": "Energy", "full_name": "1531.0", "marketCap": 16939173888.0, "is_etf": false}, {"ticker": "PXD", "sector": "Energy", "full_name": "1932.0", "marketCap": 58258157568.0, "is_etf": false}, {"ticker": "TRGP", "sector": "Energy", "full_name": "2430.0", "marketCap": 16051697664.0, "is_etf": false}, {"ticker": "DVN", "sector": "Energy", "full_name": "1600.0", "marketCap": 39456538624.0, "is_etf": false}, {"ticker": "NEE", "sector": "Energy", "full_name": "15000.0", "marketCap": 161670889472.0, "is_etf": false}, {"ticker": "EOG", "sector": "Energy", "full_name": "2800.0", "marketCap": 67788046336.0, "is_etf": false}, {"ticker": "XOM", "sector": "Energy", "full_name": "63000.0", "marketCap": 358105841664.0, "is_etf": false}, {"ticker": "JPM", "sector": "Financial", "full_name": "271025.0", "marketCap": 413688692736.0, "is_etf": false}, {"ticker": "V", "sector": "Financial", "full_name": "21500.0", "marketCap": 425984884736.0, "is_etf": false}, {"ticker": "MA", "sector": "Financial", "full_name": "24000.0", "marketCap": 339492438016.0, "is_etf": false}, {"ticker": "C", "sector": "Financial", "full_name": "220092.0", "marketCap": 113604034560.0, "is_etf": false}, {"ticker": "BAC", "sector": "Financial", "full_name": "208000.0", "marketCap": 345982500864.0, "is_etf": false}, {"ticker": "WFC", "sector": "Financial", "full_name": "247848.0", "marketCap": 196144660480.0, "is_etf": false}, {"ticker": "SCHW", "sector": "Financial", "full_name": "33400.0", "marketCap": 163315810304.0, "is_etf": false}, {"ticker": "MET", "sector": "Financial", "full_name": "", "marketCap": 56476585984.0, "is_etf": false}, {"ticker": "BLK", "sector": "Financial", "full_name": "18400.0", "marketCap": 112296706048.0, "is_etf": false}, {"ticker": "RY", "sector": "Financial", "full_name": "85211.0", "marketCap": 159908069376.0, "is_etf": false}, {"ticker": "SPY", "sector": "ETF", "full_name": "", "marketCap": null, "is_etf": true}, {"ticker": "VOO", "sector": "ETF", "full_name": "", "marketCap": null, "is_etf": true}, {"ticker": "QQQ", "sector": "ETF", "full_name": "", "marketCap": null, "is_etf": true}, {"ticker": "GLD", "sector": "ETF", "full_name": "", "marketCap": null, "is_etf": true}, {"ticker": "XLF", "sector": "ETF", "full_name": "", "marketCap": null, "is_etf": true}, {"ticker": "VWO", "sector": "ETF", "full_name": "", "marketCap": null, "is_etf": true}, {"ticker": "XLU", "sector": "ETF", "full_name": "", "marketCap": null, "is_etf": true}, {"ticker": "XLV", "sector": "ETF", "full_name": "", "marketCap": null, "is_etf": true}, {"ticker": "VEA", "sector": "ETF", "full_name": "", "marketCap": null, "is_etf": true}, {"ticker": "VTV", "sector": "ETF", "full_name": "", "marketCap": null, "is_etf": true}];
    const width = 700;
    const height = 600;
    
    // Scales
    const maxCap = d3.max(data.filter(d => !d.is_etf), d => d.marketCap) || 1;
    const radiusScale = d3.scaleSqrt().domain([0, maxCap]).range([15, 45]);
    const sectors = [...new Set(data.map(d => d.sector))].sort();
    const colorScale = d3.scaleOrdinal(d3.schemeCategory10).domain(sectors);
    
    // Force Simulation Setup
    const sectorCenters = {};
    const radius = Math.min(width, height) / 2.5;
    sectors.forEach((sec, i) => {
        const angle = (i / sectors.length) * 2 * Math.PI;
        sectorCenters[sec] = {
            x: width / 2 + Math.cos(angle) * radius * 0.6,
            y: height / 2 + Math.sin(angle) * radius * 0.6
        };
    });
    
    const simulation = d3.forceSimulation(data)
        .force("charge", d3.forceManyBody().strength(-50))
        .force("collide", d3.forceCollide().radius(d => (d.is_etf ? 15 : radiusScale(d.marketCap)) + 4))
        .force("x", d3.forceX(d => sectorCenters[d.sector].x).strength(2))
        .force("y", d3.forceY(d => sectorCenters[d.sector].y).strength(2))
        .stop();
    
    // Deterministic ticks
    for (let i = 0; i < 300; i++) simulation.tick();
    
    // Render SVG
    const svg = d3.select("#bubble-chart")
        .attr("width", width)
        .attr("height", height)
        .attr("viewBox", "0 0 " + width + " " + height);
    
    const circles = svg.selectAll("circle")
        .data(data)
        .enter()
        .append("circle")
        .attr("cx", d => d.x)
        .attr("cy", d => d.y)
        .attr("r", d => d.is_etf ? 15 : radiusScale(d.marketCap))
        .attr("fill", d => colorScale(d.sector))
        .attr("class", d => "stock-circle circle-" + d.ticker.replace(/[^a-zA-Z0-9]/g, '_'))
        .on("click", function(event, d) {
            event.stopPropagation();
            d3.selectAll("circle").classed("selected", false);
            d3.selectAll("tr").classed("selected", false);
            d3.select(this).classed("selected", true);
            d3.selectAll("tr.row-" + d.ticker.replace(/[^a-zA-Z0-9]/g, '_')).classed("selected", true);
            localStorage.setItem('selectedStockTicker', d.ticker);
        })
        .on("mouseover", function(event, d) {
            if (d.is_etf) return;
            const tooltip = d3.select("#tooltip");
            tooltip.classed("visible", true)
                .html("<strong>" + d.ticker + "</strong><br/>" + d.full_name + "<br/><em>" + d.sector + "</em>")
                .style("left", (event.pageX + 15) + "px")
                .style("top", (event.pageY - 15) + "px");
        })
        .on("mouseout", function() {
            d3.select("#tooltip").classed("visible", false);
        });
    
    // Labels
    svg.selectAll("text")
        .data(data)
        .enter()
        .append("text")
        .attr("x", d => d.x)
        .attr("y", d => d.y)
        .text(d => d.ticker)
        .style("font-size", d => Math.max(10, (d.is_etf ? 15 : radiusScale(d.marketCap)) * 0.6) + "px");
    
    // Render Table
    const formatCap = d3.format(".2s");
    const tbody = d3.select("#stock-table tbody");
    
    const rows = tbody.selectAll("tr")
        .data(data.sort((a, b) => a.ticker.localeCompare(b.ticker)))
        .enter()
        .append("tr")
        .attr("class", d => "row-" + d.ticker.replace(/[^a-zA-Z0-9]/g, '_'))
        .on("click", function(event, d) {
            event.stopPropagation();
            d3.selectAll("tr").classed("selected", false);
            d3.selectAll("circle").classed("selected", false);
            d3.select(this).classed("selected", true);
            d3.selectAll(".circle-" + d.ticker.replace(/[^a-zA-Z0-9]/g, '_')).classed("selected", true);
            localStorage.setItem('selectedStockTicker', d.ticker);
        });
    
    rows.append("td").text(d => d.ticker);
    rows.append("td").text(d => d.full_name);
    rows.append("td").text(d => d.sector);
    rows.append("td").text(d => d.is_etf || d.marketCap === null ? "N/A" : formatCap(d.marketCap));
    
    // Render Legend
    const legend = d3.select("#legend");
    sectors.forEach(sec => {
        legend.append("div")
            .attr("class", "legend-item")
            .html("<span class="swatch" style="background:" + colorScale(sec) + ""></span>" + sec);
    });
    
    // Sync from localStorage on load
    const initial = localStorage.getItem('selectedStockTicker');
    if (initial) {
        d3.selectAll("tr.row-" + initial.replace(/[^a-zA-Z0-9]/g, '_')).classed("selected", true);
        d3.selectAll(".circle-" + initial.replace(/[^a-zA-Z0-9]/g, '_')).classed("selected", true);
    }
    
    window.addEventListener('storage', e => {
        if (e.key === 'selectedStockTicker') {
            const t = e.newValue;
            d3.selectAll("tr, circle").classed("selected", false);
            if (t) {
                const safe = t.replace(/[^a-zA-Z0-9]/g, '_');
                d3.selectAll("tr.row-" + safe + ", .circle-" + safe).classed("selected", true);
            }
        }
    });
})();
