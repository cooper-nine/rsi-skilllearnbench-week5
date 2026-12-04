
const allStocks = [{"ticker": "AMZN", "full_name": "Amazon.com, Inc.", "sector": "Information Technology", "market_cap_formatted": "$1.64T", "market_cap_raw": 1641026945024.0, "is_etf": false}, {"ticker": "MSFT", "full_name": "Microsoft Corporation", "sector": "Information Technology", "market_cap_formatted": "$2.25T", "market_cap_raw": 2252284624896.0, "is_etf": false}, {"ticker": "AAPL", "full_name": "Apple Inc.", "sector": "Information Technology", "market_cap_formatted": "$2.68T", "market_cap_raw": 2676055080960.0, "is_etf": false}, {"ticker": "INTC", "full_name": "Intel Corporation", "sector": "Information Technology", "market_cap_formatted": "$193.22B", "market_cap_raw": 193216397312.0, "is_etf": false}, {"ticker": "NFLX", "full_name": "Netflix, Inc.", "sector": "Information Technology", "market_cap_formatted": "$168.97B", "market_cap_raw": 168972320768.0, "is_etf": false}, {"ticker": "CSCO", "full_name": "Cisco Systems, Inc.", "sector": "Information Technology", "market_cap_formatted": "$232.51B", "market_cap_raw": 232508899328.0, "is_etf": false}, {"ticker": "AMD", "full_name": "Advanced Micro Devices, Inc.", "sector": "Information Technology", "market_cap_formatted": "$184.64B", "market_cap_raw": 184640258048.0, "is_etf": false}, {"ticker": "FB", "full_name": "Meta Platforms, Inc.", "sector": "Information Technology", "market_cap_formatted": "$589.27B", "market_cap_raw": 589272776704.0, "is_etf": false}, {"ticker": "NVDA", "full_name": "NVIDIA Corporation", "sector": "Information Technology", "market_cap_formatted": "$659.21B", "market_cap_raw": 659208732672.0, "is_etf": false}, {"ticker": "TSM", "full_name": "Taiwan Semiconductor Manufacturing Company Limited", "sector": "Information Technology", "market_cap_formatted": "$553.43B", "market_cap_raw": 553428582400.0, "is_etf": false}, {"ticker": "BA", "full_name": "The Boeing Company", "sector": "Industry", "market_cap_formatted": "$113.84B", "market_cap_raw": 113843945472.0, "is_etf": false}, {"ticker": "TSLA", "full_name": "Tesla, Inc.", "sector": "Industry", "market_cap_formatted": "$935.73B", "market_cap_raw": 935729627136.0, "is_etf": false}, {"ticker": "CSL", "full_name": "Carlisle Companies Incorporated", "sector": "Industry", "market_cap_formatted": "$12.80B", "market_cap_raw": 12796552192.0, "is_etf": false}, {"ticker": "FDX", "full_name": "FedEx Corporation", "sector": "Industry", "market_cap_formatted": "$58.00B", "market_cap_raw": 58004361216.0, "is_etf": false}, {"ticker": "GE", "full_name": "General Electric Company", "sector": "Industry", "market_cap_formatted": "$105.08B", "market_cap_raw": 105084002304.0, "is_etf": false}, {"ticker": "HON", "full_name": "Honeywell International Inc.", "sector": "Industry", "market_cap_formatted": "$133.54B", "market_cap_raw": 133542674432.0, "is_etf": false}, {"ticker": "MMM", "full_name": "3M Company", "sector": "Industry", "market_cap_formatted": "$84.71B", "market_cap_raw": 84705558528.0, "is_etf": false}, {"ticker": "NLSN", "full_name": "Nielsen Holdings plc", "sector": "Industry", "market_cap_formatted": "$8.79B", "market_cap_raw": 8785813504.0, "is_etf": false}, {"ticker": "RHI", "full_name": "Robert Half International Inc.", "sector": "Industry", "market_cap_formatted": "$13.32B", "market_cap_raw": 13321060352.0, "is_etf": false}, {"ticker": "UPS", "full_name": "United Parcel Service, Inc.", "sector": "Industry", "market_cap_formatted": "$175.45B", "market_cap_raw": 175445098496.0, "is_etf": false}, {"ticker": "MPC", "full_name": "Marathon Petroleum Corporation", "sector": "Energy", "market_cap_formatted": "$45.05B", "market_cap_raw": 45047865344.0, "is_etf": false}, {"ticker": "CLR", "full_name": "Continental Resources, Inc.", "sector": "Energy", "market_cap_formatted": "$22.29B", "market_cap_raw": 22289037312.0, "is_etf": false}, {"ticker": "HFC", "full_name": "HF Sinclair Corporation", "sector": "Energy", "market_cap_formatted": "$5.93B", "market_cap_raw": 5931642880.0, "is_etf": false}, {"ticker": "MRO", "full_name": "Marathon Oil Corporation", "sector": "Energy", "market_cap_formatted": "$16.94B", "market_cap_raw": 16939173888.0, "is_etf": false}, {"ticker": "PXD", "full_name": "Pioneer Natural Resources Company", "sector": "Energy", "market_cap_formatted": "$58.26B", "market_cap_raw": 58258157568.0, "is_etf": false}, {"ticker": "TRGP", "full_name": "Targa Resources Corp.", "sector": "Energy", "market_cap_formatted": "$16.05B", "market_cap_raw": 16051697664.0, "is_etf": false}, {"ticker": "DVN", "full_name": "Devon Energy Corporation", "sector": "Energy", "market_cap_formatted": "$39.46B", "market_cap_raw": 39456538624.0, "is_etf": false}, {"ticker": "NEE", "full_name": "NextEra Energy, Inc.", "sector": "Energy", "market_cap_formatted": "$161.67B", "market_cap_raw": 161670889472.0, "is_etf": false}, {"ticker": "EOG", "full_name": "EOG Resources, Inc.", "sector": "Energy", "market_cap_formatted": "$67.79B", "market_cap_raw": 67788046336.0, "is_etf": false}, {"ticker": "XOM", "full_name": "Exxon Mobil Corporation", "sector": "Energy", "market_cap_formatted": "$358.11B", "market_cap_raw": 358105841664.0, "is_etf": false}, {"ticker": "JPM", "full_name": "JPMorgan Chase & Co.", "sector": "Financial", "market_cap_formatted": "$413.69B", "market_cap_raw": 413688692736.0, "is_etf": false}, {"ticker": "V", "full_name": "Visa Inc.", "sector": "Financial", "market_cap_formatted": "$425.98B", "market_cap_raw": 425984884736.0, "is_etf": false}, {"ticker": "MA", "full_name": "Mastercard Incorporated", "sector": "Financial", "market_cap_formatted": "$339.49B", "market_cap_raw": 339492438016.0, "is_etf": false}, {"ticker": "C", "full_name": "Citigroup Inc.", "sector": "Financial", "market_cap_formatted": "$113.60B", "market_cap_raw": 113604034560.0, "is_etf": false}, {"ticker": "BAC", "full_name": "Bank of America Corporation", "sector": "Financial", "market_cap_formatted": "$345.98B", "market_cap_raw": 345982500864.0, "is_etf": false}, {"ticker": "WFC", "full_name": "Wells Fargo & Company", "sector": "Financial", "market_cap_formatted": "$196.14B", "market_cap_raw": 196144660480.0, "is_etf": false}, {"ticker": "SCHW", "full_name": "The Charles Schwab Corporation", "sector": "Financial", "market_cap_formatted": "$163.32B", "market_cap_raw": 163315810304.0, "is_etf": false}, {"ticker": "MET", "full_name": "MetLife, Inc.", "sector": "Financial", "market_cap_formatted": "$56.48B", "market_cap_raw": 56476585984.0, "is_etf": false}, {"ticker": "BLK", "full_name": "BlackRock, Inc.", "sector": "Financial", "market_cap_formatted": "$112.30B", "market_cap_raw": 112296706048.0, "is_etf": false}, {"ticker": "RY", "full_name": "Royal Bank of Canada", "sector": "Financial", "market_cap_formatted": "$159.91B", "market_cap_raw": 159908069376.0, "is_etf": false}, {"ticker": "SPY", "full_name": "SPDR S&P 500 ETF Trust", "sector": "ETF", "market_cap_formatted": "N/A", "market_cap_raw": null, "is_etf": true}, {"ticker": "VOO", "full_name": "Vanguard S&P 500 ETF", "sector": "ETF", "market_cap_formatted": "N/A", "market_cap_raw": null, "is_etf": true}, {"ticker": "QQQ", "full_name": "Invesco QQQ Trust", "sector": "ETF", "market_cap_formatted": "N/A", "market_cap_raw": null, "is_etf": true}, {"ticker": "GLD", "full_name": "SPDR Gold Shares", "sector": "ETF", "market_cap_formatted": "N/A", "market_cap_raw": null, "is_etf": true}, {"ticker": "XLF", "full_name": "Financial Select Sector SPDR Fund", "sector": "ETF", "market_cap_formatted": "N/A", "market_cap_raw": null, "is_etf": true}, {"ticker": "VWO", "full_name": "Vanguard FTSE Emerging Markets Index Fund ETF Shares", "sector": "ETF", "market_cap_formatted": "N/A", "market_cap_raw": null, "is_etf": true}, {"ticker": "XLU", "full_name": "Utilities Select Sector SPDR Fund", "sector": "ETF", "market_cap_formatted": "N/A", "market_cap_raw": null, "is_etf": true}, {"ticker": "XLV", "full_name": "The Select Sector SPDR Trust - The Health Care Select Sector SPDR Fund", "sector": "ETF", "market_cap_formatted": "N/A", "market_cap_raw": null, "is_etf": true}, {"ticker": "VEA", "full_name": "Vanguard FTSE Developed Markets Index Fund ETF Shares", "sector": "ETF", "market_cap_formatted": "N/A", "market_cap_raw": null, "is_etf": true}, {"ticker": "VTV", "full_name": "Vanguard Value Index Fund ETF Shares", "sector": "ETF", "market_cap_formatted": "N/A", "market_cap_raw": null, "is_etf": true}];
const individualStocks = [{"ticker": "AMZN", "full_name": "Amazon.com, Inc.", "sector": "Information Technology", "market_cap_formatted": "$1.64T", "market_cap_raw": 1641026945024.0, "is_etf": false}, {"ticker": "MSFT", "full_name": "Microsoft Corporation", "sector": "Information Technology", "market_cap_formatted": "$2.25T", "market_cap_raw": 2252284624896.0, "is_etf": false}, {"ticker": "AAPL", "full_name": "Apple Inc.", "sector": "Information Technology", "market_cap_formatted": "$2.68T", "market_cap_raw": 2676055080960.0, "is_etf": false}, {"ticker": "INTC", "full_name": "Intel Corporation", "sector": "Information Technology", "market_cap_formatted": "$193.22B", "market_cap_raw": 193216397312.0, "is_etf": false}, {"ticker": "NFLX", "full_name": "Netflix, Inc.", "sector": "Information Technology", "market_cap_formatted": "$168.97B", "market_cap_raw": 168972320768.0, "is_etf": false}, {"ticker": "CSCO", "full_name": "Cisco Systems, Inc.", "sector": "Information Technology", "market_cap_formatted": "$232.51B", "market_cap_raw": 232508899328.0, "is_etf": false}, {"ticker": "AMD", "full_name": "Advanced Micro Devices, Inc.", "sector": "Information Technology", "market_cap_formatted": "$184.64B", "market_cap_raw": 184640258048.0, "is_etf": false}, {"ticker": "FB", "full_name": "Meta Platforms, Inc.", "sector": "Information Technology", "market_cap_formatted": "$589.27B", "market_cap_raw": 589272776704.0, "is_etf": false}, {"ticker": "NVDA", "full_name": "NVIDIA Corporation", "sector": "Information Technology", "market_cap_formatted": "$659.21B", "market_cap_raw": 659208732672.0, "is_etf": false}, {"ticker": "TSM", "full_name": "Taiwan Semiconductor Manufacturing Company Limited", "sector": "Information Technology", "market_cap_formatted": "$553.43B", "market_cap_raw": 553428582400.0, "is_etf": false}, {"ticker": "BA", "full_name": "The Boeing Company", "sector": "Industry", "market_cap_formatted": "$113.84B", "market_cap_raw": 113843945472.0, "is_etf": false}, {"ticker": "TSLA", "full_name": "Tesla, Inc.", "sector": "Industry", "market_cap_formatted": "$935.73B", "market_cap_raw": 935729627136.0, "is_etf": false}, {"ticker": "CSL", "full_name": "Carlisle Companies Incorporated", "sector": "Industry", "market_cap_formatted": "$12.80B", "market_cap_raw": 12796552192.0, "is_etf": false}, {"ticker": "FDX", "full_name": "FedEx Corporation", "sector": "Industry", "market_cap_formatted": "$58.00B", "market_cap_raw": 58004361216.0, "is_etf": false}, {"ticker": "GE", "full_name": "General Electric Company", "sector": "Industry", "market_cap_formatted": "$105.08B", "market_cap_raw": 105084002304.0, "is_etf": false}, {"ticker": "HON", "full_name": "Honeywell International Inc.", "sector": "Industry", "market_cap_formatted": "$133.54B", "market_cap_raw": 133542674432.0, "is_etf": false}, {"ticker": "MMM", "full_name": "3M Company", "sector": "Industry", "market_cap_formatted": "$84.71B", "market_cap_raw": 84705558528.0, "is_etf": false}, {"ticker": "NLSN", "full_name": "Nielsen Holdings plc", "sector": "Industry", "market_cap_formatted": "$8.79B", "market_cap_raw": 8785813504.0, "is_etf": false}, {"ticker": "RHI", "full_name": "Robert Half International Inc.", "sector": "Industry", "market_cap_formatted": "$13.32B", "market_cap_raw": 13321060352.0, "is_etf": false}, {"ticker": "UPS", "full_name": "United Parcel Service, Inc.", "sector": "Industry", "market_cap_formatted": "$175.45B", "market_cap_raw": 175445098496.0, "is_etf": false}, {"ticker": "MPC", "full_name": "Marathon Petroleum Corporation", "sector": "Energy", "market_cap_formatted": "$45.05B", "market_cap_raw": 45047865344.0, "is_etf": false}, {"ticker": "CLR", "full_name": "Continental Resources, Inc.", "sector": "Energy", "market_cap_formatted": "$22.29B", "market_cap_raw": 22289037312.0, "is_etf": false}, {"ticker": "HFC", "full_name": "HF Sinclair Corporation", "sector": "Energy", "market_cap_formatted": "$5.93B", "market_cap_raw": 5931642880.0, "is_etf": false}, {"ticker": "MRO", "full_name": "Marathon Oil Corporation", "sector": "Energy", "market_cap_formatted": "$16.94B", "market_cap_raw": 16939173888.0, "is_etf": false}, {"ticker": "PXD", "full_name": "Pioneer Natural Resources Company", "sector": "Energy", "market_cap_formatted": "$58.26B", "market_cap_raw": 58258157568.0, "is_etf": false}, {"ticker": "TRGP", "full_name": "Targa Resources Corp.", "sector": "Energy", "market_cap_formatted": "$16.05B", "market_cap_raw": 16051697664.0, "is_etf": false}, {"ticker": "DVN", "full_name": "Devon Energy Corporation", "sector": "Energy", "market_cap_formatted": "$39.46B", "market_cap_raw": 39456538624.0, "is_etf": false}, {"ticker": "NEE", "full_name": "NextEra Energy, Inc.", "sector": "Energy", "market_cap_formatted": "$161.67B", "market_cap_raw": 161670889472.0, "is_etf": false}, {"ticker": "EOG", "full_name": "EOG Resources, Inc.", "sector": "Energy", "market_cap_formatted": "$67.79B", "market_cap_raw": 67788046336.0, "is_etf": false}, {"ticker": "XOM", "full_name": "Exxon Mobil Corporation", "sector": "Energy", "market_cap_formatted": "$358.11B", "market_cap_raw": 358105841664.0, "is_etf": false}, {"ticker": "JPM", "full_name": "JPMorgan Chase & Co.", "sector": "Financial", "market_cap_formatted": "$413.69B", "market_cap_raw": 413688692736.0, "is_etf": false}, {"ticker": "V", "full_name": "Visa Inc.", "sector": "Financial", "market_cap_formatted": "$425.98B", "market_cap_raw": 425984884736.0, "is_etf": false}, {"ticker": "MA", "full_name": "Mastercard Incorporated", "sector": "Financial", "market_cap_formatted": "$339.49B", "market_cap_raw": 339492438016.0, "is_etf": false}, {"ticker": "C", "full_name": "Citigroup Inc.", "sector": "Financial", "market_cap_formatted": "$113.60B", "market_cap_raw": 113604034560.0, "is_etf": false}, {"ticker": "BAC", "full_name": "Bank of America Corporation", "sector": "Financial", "market_cap_formatted": "$345.98B", "market_cap_raw": 345982500864.0, "is_etf": false}, {"ticker": "WFC", "full_name": "Wells Fargo & Company", "sector": "Financial", "market_cap_formatted": "$196.14B", "market_cap_raw": 196144660480.0, "is_etf": false}, {"ticker": "SCHW", "full_name": "The Charles Schwab Corporation", "sector": "Financial", "market_cap_formatted": "$163.32B", "market_cap_raw": 163315810304.0, "is_etf": false}, {"ticker": "MET", "full_name": "MetLife, Inc.", "sector": "Financial", "market_cap_formatted": "$56.48B", "market_cap_raw": 56476585984.0, "is_etf": false}, {"ticker": "BLK", "full_name": "BlackRock, Inc.", "sector": "Financial", "market_cap_formatted": "$112.30B", "market_cap_raw": 112296706048.0, "is_etf": false}, {"ticker": "RY", "full_name": "Royal Bank of Canada", "sector": "Financial", "market_cap_formatted": "$159.91B", "market_cap_raw": 159908069376.0, "is_etf": false}];
const sectors = ["Energy", "Financial", "Industry", "Information Technology"];

const width = 800;
const height = 600;

const svg = d3.select("#chart")
    .append("svg")
    .attr("width", width)
    .attr("height", height)
    .attr("viewBox", `0 0 ${width} ${height}`);

const colorScale = d3.scaleOrdinal().domain(sectors).range(d3.schemeCategory10);

// Legend as a single div
const legend = d3.select("#legend");
sectors.forEach(sector => {
    const item = legend.append("div").attr("class", "legend-item");
    item.append("span").attr("class", "legend-color").style("background-color", colorScale(sector));
    item.append("span").text(sector);
});

const marketCaps = individualStocks.map(s => s.market_cap_raw).filter(v => v !== null);
const minCap = Math.min(...marketCaps);
const maxCap = Math.max(...marketCaps);
const sizeScale = d3.scaleSqrt().domain([minCap, maxCap]).range([10, 40]);

const sectorCenters = {};
sectors.forEach((sector, i) => {
    const angle = (i / sectors.length) * 2 * Math.PI;
    const radius = 180;
    sectorCenters[sector] = { x: width/2 + Math.cos(angle)*radius, y: height/2 + Math.sin(angle)*radius };
});

const nodes = individualStocks.map((stock, i) => ({
    ...stock,
    x: width/2 + (Math.random()-0.5)*50,
    y: height/2 + (Math.random()-0.5)*50,
    vx: 0, vy: 0,
    radius: sizeScale(stock.market_cap_raw)
}));

const simulation = d3.forceSimulation(nodes)
    .force("charge", d3.forceManyBody().strength(-50))
    .force("collide", d3.forceCollide().radius(d => d.radius + 2).iterations(2))
    .force("x", d3.forceX(d => sectorCenters[d.sector].x).strength(0.8))
    .force("y", d3.forceY(d => sectorCenters[d.sector].y).strength(0.8))
    .on("tick", ticked);

const bubbles = svg.selectAll(".bubble")
    .data(nodes)
    .enter()
    .append("circle")
    .attr("class", "bubble")
    .attr("r", d => d.radius)
    .attr("fill", d => colorScale(d.sector))
    .attr("stroke", "#fff")
    .attr("stroke-width", 1)
    .attr("data-ticker", d => d.ticker)
    .on("mouseover", function(event, d) {
        if(d.is_etf) return;
        const tooltip = d3.select("#tooltip");
        tooltip.classed("visible", true)
            .html(`<strong>${d.ticker}</strong><br/>${d.full_name}<br/>Sector: ${d.sector}`)
            .style("left", (event.pageX + 10) + "px")
            .style("top", (event.pageY - 10) + "px");
    })
    .on("mouseout", function() {
        d3.select("#tooltip").classed("visible", false);
    })
    .on("click", function(event, d) {
        event.stopPropagation();
        highlightSelection(d.ticker);
    });

svg.on("click", function() { clearSelection(); });

function ticked() {
    bubbles.attr("cx", d => d.x).attr("cy", d => d.y);
}

setTimeout(() => simulation.stop(), 1500);

// Table
const tableBody = d3.select("#table-body");
allStocks.forEach(stock => {
    const row = tableBody.append("tr")
        .attr("data-ticker", stock.ticker)
        .on("click", function() { highlightSelection(stock.ticker); });
    row.append("td").text(stock.ticker);
    row.append("td").text(stock.full_name);
    row.append("td").text(stock.sector);
    row.append("td").text(stock.market_cap_formatted);
});

function highlightSelection(ticker) {
    clearSelection();
    const tableRow = d3.select(`tr[data-ticker="${ticker}"]`);
    if (!tableRow.empty()) {
        tableRow.classed("selected", true);
        tableRow.node().scrollIntoView({behavior: "smooth", block: "center"});
    }
    const bubble = d3.select(`circle[data-ticker="${ticker}"]`);
    if (!bubble.empty()) bubble.classed("selected", true);
}

function clearSelection() {
    d3.selectAll("tr").classed("selected", false);
    d3.selectAll(".bubble").classed("selected", false);
}

d3.select("#table-container").on("click", function(event) { event.stopPropagation(); });
