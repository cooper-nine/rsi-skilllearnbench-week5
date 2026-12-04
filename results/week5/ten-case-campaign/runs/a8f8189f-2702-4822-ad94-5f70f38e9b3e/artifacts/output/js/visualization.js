
(function() {
    const stocks = [{"ticker": "AAPL", "sector": "Information Technology", "full_name": "Apple Inc.", "marketCap": 2676055080960.0, "isETF": false}, {"ticker": "AMD", "sector": "Information Technology", "full_name": "Advanced Micro Devices, Inc.", "marketCap": 184640258048.0, "isETF": false}, {"ticker": "AMZN", "sector": "Information Technology", "full_name": "Amazon.com, Inc.", "marketCap": 1641026945024.0, "isETF": false}, {"ticker": "BA", "sector": "Industry", "full_name": "The Boeing Company", "marketCap": 113843945472.0, "isETF": false}, {"ticker": "BAC", "sector": "Financial", "full_name": "Bank of America Corporation", "marketCap": 345982500864.0, "isETF": false}, {"ticker": "BLK", "sector": "Financial", "full_name": "BlackRock, Inc.", "marketCap": 112296706048.0, "isETF": false}, {"ticker": "C", "sector": "Financial", "full_name": "Citigroup Inc.", "marketCap": 113604034560.0, "isETF": false}, {"ticker": "CLR", "sector": "Energy", "full_name": "Continental Resources, Inc.", "marketCap": 22289037312.0, "isETF": false}, {"ticker": "CSCO", "sector": "Information Technology", "full_name": "Cisco Systems, Inc.", "marketCap": 232508899328.0, "isETF": false}, {"ticker": "CSL", "sector": "Industry", "full_name": "Carlisle Companies Incorporated", "marketCap": 12796552192.0, "isETF": false}, {"ticker": "DVN", "sector": "Energy", "full_name": "Devon Energy Corporation", "marketCap": 39456538624.0, "isETF": false}, {"ticker": "EOG", "sector": "Energy", "full_name": "EOG Resources, Inc.", "marketCap": 67788046336.0, "isETF": false}, {"ticker": "FB", "sector": "Information Technology", "full_name": "Meta Platforms, Inc.", "marketCap": 589272776704.0, "isETF": false}, {"ticker": "FDX", "sector": "Industry", "full_name": "FedEx Corporation", "marketCap": 58004361216.0, "isETF": false}, {"ticker": "GE", "sector": "Industry", "full_name": "General Electric Company", "marketCap": 105084002304.0, "isETF": false}, {"ticker": "GLD", "sector": "ETF", "full_name": "SPDR Gold Shares", "marketCap": null, "isETF": true}, {"ticker": "HFC", "sector": "Energy", "full_name": "HF Sinclair Corporation", "marketCap": 5931642880.0, "isETF": false}, {"ticker": "HON", "sector": "Industry", "full_name": "Honeywell International Inc.", "marketCap": 133542674432.0, "isETF": false}, {"ticker": "INTC", "sector": "Information Technology", "full_name": "Intel Corporation", "marketCap": 193216397312.0, "isETF": false}, {"ticker": "JPM", "sector": "Financial", "full_name": "JPMorgan Chase & Co.", "marketCap": 413688692736.0, "isETF": false}, {"ticker": "MA", "sector": "Financial", "full_name": "Mastercard Incorporated", "marketCap": 339492438016.0, "isETF": false}, {"ticker": "MET", "sector": "Financial", "full_name": "MetLife, Inc.", "marketCap": 56476585984.0, "isETF": false}, {"ticker": "MMM", "sector": "Industry", "full_name": "3M Company", "marketCap": 84705558528.0, "isETF": false}, {"ticker": "MPC", "sector": "Energy", "full_name": "Marathon Petroleum Corporation", "marketCap": 45047865344.0, "isETF": false}, {"ticker": "MRO", "sector": "Energy", "full_name": "Marathon Oil Corporation", "marketCap": 16939173888.0, "isETF": false}, {"ticker": "MSFT", "sector": "Information Technology", "full_name": "Microsoft Corporation", "marketCap": 2252284624896.0, "isETF": false}, {"ticker": "NEE", "sector": "Energy", "full_name": "NextEra Energy, Inc.", "marketCap": 161670889472.0, "isETF": false}, {"ticker": "NFLX", "sector": "Information Technology", "full_name": "Netflix, Inc.", "marketCap": 168972320768.0, "isETF": false}, {"ticker": "NLSN", "sector": "Industry", "full_name": "Nielsen Holdings plc", "marketCap": 8785813504.0, "isETF": false}, {"ticker": "NVDA", "sector": "Information Technology", "full_name": "NVIDIA Corporation", "marketCap": 659208732672.0, "isETF": false}, {"ticker": "PXD", "sector": "Energy", "full_name": "Pioneer Natural Resources Company", "marketCap": 58258157568.0, "isETF": false}, {"ticker": "QQQ", "sector": "ETF", "full_name": "Invesco QQQ Trust", "marketCap": null, "isETF": true}, {"ticker": "RHI", "sector": "Industry", "full_name": "Robert Half International Inc.", "marketCap": 13321060352.0, "isETF": false}, {"ticker": "RY", "sector": "Financial", "full_name": "Royal Bank of Canada", "marketCap": 159908069376.0, "isETF": false}, {"ticker": "SCHW", "sector": "Financial", "full_name": "The Charles Schwab Corporation", "marketCap": 163315810304.0, "isETF": false}, {"ticker": "SPY", "sector": "ETF", "full_name": "SPDR S&P 500 ETF Trust", "marketCap": null, "isETF": true}, {"ticker": "TRGP", "sector": "Energy", "full_name": "Targa Resources Corp.", "marketCap": 16051697664.0, "isETF": false}, {"ticker": "TSLA", "sector": "Industry", "full_name": "Tesla, Inc.", "marketCap": 935729627136.0, "isETF": false}, {"ticker": "TSM", "sector": "Information Technology", "full_name": "Taiwan Semiconductor Manufacturing Company Limited", "marketCap": 553428582400.0, "isETF": false}, {"ticker": "UPS", "sector": "Industry", "full_name": "United Parcel Service, Inc.", "marketCap": 175445098496.0, "isETF": false}, {"ticker": "V", "sector": "Financial", "full_name": "Visa Inc.", "marketCap": 425984884736.0, "isETF": false}, {"ticker": "VEA", "sector": "ETF", "full_name": "Vanguard FTSE Developed Markets Index Fund ETF Shares", "marketCap": null, "isETF": true}, {"ticker": "VOO", "sector": "ETF", "full_name": "Vanguard S&P 500 ETF", "marketCap": null, "isETF": true}, {"ticker": "VTV", "sector": "ETF", "full_name": "Vanguard Value Index Fund ETF Shares", "marketCap": null, "isETF": true}, {"ticker": "VWO", "sector": "ETF", "full_name": "Vanguard FTSE Emerging Markets Index Fund ETF Shares", "marketCap": null, "isETF": true}, {"ticker": "WFC", "sector": "Financial", "full_name": "Wells Fargo & Company", "marketCap": 196144660480.0, "isETF": false}, {"ticker": "XLF", "sector": "ETF", "full_name": "Financial Select Sector SPDR Fund", "marketCap": null, "isETF": true}, {"ticker": "XLU", "sector": "ETF", "full_name": "Utilities Select Sector SPDR Fund", "marketCap": null, "isETF": true}, {"ticker": "XLV", "sector": "ETF", "full_name": "The Select Sector SPDR Trust - The Health Care Select Sector SPDR Fund", "marketCap": null, "isETF": true}, {"ticker": "XOM", "sector": "Energy", "full_name": "Exxon Mobil Corporation", "marketCap": 358105841664.0, "isETF": false}];
    const sectors = ["ETF", "Energy", "Financial", "Industry", "Information Technology"];
    const colors = {"ETF": "#1f77b4", "Energy": "#ff7f0e", "Financial": "#2ca02c", "Industry": "#d62728", "Information Technology": "#9467bd"};
    
    // Sort stocks deterministically
    stocks.sort((a, b) => a.ticker.localeCompare(b.ticker));
    
    // Create legend
    const legendDiv = document.getElementById('legend');
    sectors.forEach(sector => {
        const item = document.createElement('div');
        item.className = 'legend-item';
        item.innerHTML = `<div class="legend-color" style="background-color: ${colors[sector]}"></div>${sector}`;
        legendDiv.appendChild(item);
    });
    
    // Chart dimensions
    const width = 700;
    const height = 600;
    
    // Create SVG
    const svg = d3.select('#chart-container')
        .append('svg')
        .attr('width', width)
        .attr('height', height)
        .attr('viewBox', [0, 0, width, height]);
    
    // Force simulation
    const simulation = d3.forceSimulation(stocks)
        .force('charge', d3.forceManyBody().strength(-50))
        .force('collide', d3.forceCollide(d => Math.sqrt(d.radius * d.radius) + 2))
        .force('x', d3.forceX(width / 2).strength(0.1))
        .force('y', d3.forceY(height / 2).strength(0.1))
        .force('sector', d3.forceManyBody().strength(200))
        .stop();
    
    // Initialize positions deterministically
    const sectorGroups = {};
    stocks.forEach(s => {
        if (!sectorGroups[s.sector]) sectorGroups[s.sector] = [];
        sectorGroups[s.sector].push(s);
    });
    
    let angle = 0;
    const sectorList = Object.keys(sectorGroups).sort();
    sectorList.forEach((sector, si) => {
        const group = sectorGroups[sector];
        const groupAngle = (si / sectorList.length) * 2 * Math.PI;
        const radius = 150;
        group.forEach((s, i) => {
            const offsetAngle = (i / group.length) * 2 * Math.PI;
            s.x = width/2 + Math.cos(groupAngle) * radius + Math.cos(offsetAngle) * 50;
            s.y = height/2 + Math.sin(groupAngle) * radius + Math.sin(offsetAngle) * 50;
        });
    });
    
    // Run fixed ticks
    for (let i = 0; i < 300; i++) {
        simulation.tick();
    }
    
    // Draw bubbles (only circles for stocks)
    const circles = svg.selectAll('circle')
        .data(stocks)
        .enter()
        .append('circle')
        .attr('r', d => d.radius)
        .attr('fill', d => colors[d.sector])
        .attr('cx', d => d.x)
        .attr('cy', d => d.y)
        .attr('id', d => `bubble-${d.ticker}`);
    
    // Add labels
    svg.selectAll('text')
        .data(stocks)
        .enter()
        .append('text')
        .attr('x', d => d.x)
        .attr('y', d => d.y)
        .text(d => d.ticker);
    
    // Tooltip
    const tooltip = d3.select('#tooltip');
    
    circles
        .on('mouseover', function(event, d) {
            if (d.isETF) return;
            tooltip.classed('visible', true)
                .html(`<strong>${d.ticker}</strong><br/>${d.full_name}<br/>${d.sector}`)
                .style('left', (event.pageX + 10) + 'px')
                .style('top', (event.pageY - 10) + 'px');
        })
        .on('mouseout', function() {
            tooltip.classed('visible', false);
        })
        .on('click', function(event, d) {
            highlightStock(d.ticker);
        });
    
    // Table generation
    const tableBody = document.querySelector('#stock-table tbody');
    const formatCap = d3.format('.2s');
    
    stocks.forEach(s => {
        const row = document.createElement('tr');
        row.id = `row-${s.ticker}`;
        row.innerHTML = `
            <td>${s.ticker}</td>
            <td>${s.full_name}</td>
            <td>${s.sector}</td>
            <td>${s.marketCap ? formatCap(s.marketCap) : 'N/A'}</td>
        `;
        row.addEventListener('click', () => highlightStock(s.ticker));
        tableBody.appendChild(row);
    });
    
    // Highlight function
    function highlightStock(ticker) {
        // Clear previous
        d3.selectAll('circle').classed('selected', false);
        d3.selectAll('tr').classed('selected', false);
        
        // Highlight new
        d3.select(`#bubble-${ticker}`).classed('selected', true);
        const row = document.getElementById(`row-${ticker}`);
        if (row) {
            row.classList.add('selected');
            row.scrollIntoView({behavior: 'smooth', block: 'center'});
        }
    }
    
    // Stop simulation
    simulation.stop();
})();
