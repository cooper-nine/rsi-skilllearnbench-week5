
// visualization.js
(function() {
    const DATA_PATH = 'data/stock-descriptions-cleaned.json';
    
    // Configuration
    const width = 800;
    const height = 600;
    const margin = { top: 20, right: 20, bottom: 20, left: 20 };
    
    // Color scale for sectors
    const colorScale = d3.scaleOrdinal(d3.schemeCategory10);
    
    // Load data
    d3.json(DATA_PATH).then(data => {
        // Preprocess data
        const stocks = data.map(d => ({
            ticker: d.ticker,
            name: d['full name'],
            sector: d.sector,
            marketCap: d.marketCap ? parseFloat(d.marketCap) : null,
            isETF: !d.marketCap || isNaN(parseFloat(d.marketCap))
        }));
        
        // Sort deterministically for consistent rendering
        stocks.sort((a, b) => a.ticker.localeCompare(b.ticker));
        
        // Initialize scales
        // Radius scale: sqrt of market cap for area proportionality
        const maxCap = d3.max(stocks.filter(d => !d.isETF), d => d.marketCap);
        const minCap = d3.min(stocks.filter(d => !d.isETF), d => d.marketCap);
        
        const radiusScale = d3.scaleSqrt()
            .domain([minCap || 0, maxCap || 1])
            .range([10, 40]); // Min and max radius
            
        // Assign colors to sectors
        const sectors = Array.from(new Set(stocks.map(d => d.sector))).sort();
        sectors.forEach(sector => colorScale(sector)); // Initialize scale
        
        // Create SVG
        const svg = d3.select('#bubble-chart')
            .attr('width', width)
            .attr('height', height)
            .attr('viewBox', `0 0 ${width} ${height}`);
            
        // Group for bubbles
        const g = svg.append('g')
            .attr('transform', `translate(${margin.left},${margin.top})`);
            
        // Force simulation
        const simulation = d3.forceSimulation(stocks)
            .force('charge', d3.forceManyBody().strength(-50))
            .force('center', d3.forceCenter(width / 2, height / 2))
            .force('collide', d3.forceCollide().radius(d => (d.isETF ? 20 : radiusScale(d.marketCap)) + 2).iterations(2))
            .force('x', d3.forceX(width / 2).strength(d => sectors.indexOf(d.sector) % 2 === 0 ? 0.1 : 0.05))
            .force('y', d3.forceY(height / 2).strength(d => sectors.indexOf(d.sector) % 2 === 0 ? 0.05 : 0.1))
            .stop();
            
        // Run simulation for fixed ticks for determinism
        const ticks = 300;
        for (let i = 0; i < ticks; ++i) {
            simulation.tick();
        }
        
        // Draw bubbles
        const circles = g.selectAll('circle')
            .data(stocks)
            .enter()
            .append('circle')
            .attr('r', d => d.isETF ? 20 : radiusScale(d.marketCap))
            .attr('fill', d => colorScale(d.sector))
            .attr('stroke', '#fff')
            .attr('stroke-width', 1)
            .attr('cx', d => d.x)
            .attr('cy', d => d.y)
            .attr('class', 'bubble')
            .on('mouseover', function(event, d) {
                if (d.isETF) return; // No tooltip for ETFs
                
                const tooltip = d3.select('#tooltip');
                tooltip.classed('visible', true)
                    .html(`<strong>${d.ticker}</strong><br/>${d.name}<br/>Sector: ${d.sector}`)
                    .style('left', (event.pageX + 10) + 'px')
                    .style('top', (event.pageY - 10) + 'px');
                    
                d3.select(this).classed('highlighted', true);
                highlightTableRow(d.ticker, true);
            })
            .on('mouseout', function(event, d) {
                if (d.isETF) return;
                
                d3.select('#tooltip').classed('visible', false);
                d3.select(this).classed('highlighted', false);
                highlightTableRow(d.ticker, false);
            })
            .on('click', function(event, d) {
                // Toggle selection
                const isSelected = d3.select(this).classed('selected');
                
                // Clear all selections
                d3.selectAll('circle').classed('selected', false);
                d3.selectAll('tr').classed('selected', false);
                
                if (!isSelected) {
                    d3.select(this).classed('selected', true);
                    highlightTableRow(d.ticker, true, true);
                }
                event.stopPropagation();
            });
            
        // Add labels (ticker inside bubble)
        const labels = g.selectAll('.bubble-label')
            .data(stocks)
            .enter()
            .append('text')
            .attr('class', 'bubble-label')
            .attr('x', d => d.x)
            .attr('y', d => d.y)
            .text(d => d.ticker);
            
        // Build Legend
        const legendContainer = d3.select('#legend-container');
        sectors.forEach(sector => {
            const item = legendContainer.append('div').attr('class', 'legend-item');
            item.append('span')
                .attr('class', 'legend-color')
                .style('background-color', colorScale(sector));
            item.append('span').text(sector);
        });
        
        // Build Data Table
        const tableBody = d3.select('#data-table tbody');
        stocks.forEach(d => {
            const row = tableBody.append('tr')
                .attr('data-ticker', d.ticker)
                .on('click', function() {
                    const ticker = d3.select(this).attr('data-ticker');
                    const isSelected = d3.select(this).classed('selected');
                    
                    // Clear all
                    d3.selectAll('tr').classed('selected', false);
                    d3.selectAll('circle').classed('selected', false);
                    
                    if (!isSelected) {
                        d3.select(this).classed('selected', true);
                        highlightBubble(ticker, true);
                    }
                });
                
            row.append('td').text(d.ticker);
            row.append('td').text(d.name);
            row.append('td').text(d.sector);
            row.append('td').text(formatMarketCap(d.marketCap));
        });
        
        // Helper functions
        function formatMarketCap(cap) {
            if (cap === null || cap === undefined) return 'N/A';
            if (cap >= 1e12) return (cap / 1e12).toFixed(2) + 'T';
            if (cap >= 1e9) return (cap / 1e9).toFixed(2) + 'B';
            if (cap >= 1e6) return (cap / 1e6).toFixed(2) + 'M';
            return cap.toFixed(2);
        }
        
        function highlightTableRow(ticker, addClass, select = false) {
            const row = d3.select(`tr[data-ticker="${ticker}"]`);
            if (select) {
                row.classed('selected', addClass);
            } else {
                row.classed('highlighted', addClass);
            }
            // Scroll into view if needed (optional)
            if (addClass && row.node()) {
                row.node().scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            }
        }
        
        function highlightBubble(ticker, select) {
            const circle = d3.selectAll('circle').filter(d => d.ticker === ticker);
            if (select) {
                circle.classed('selected', true);
            } else {
                circle.classed('highlighted', true);
                setTimeout(() => circle.classed('highlighted', false), 1000);
            }
        }
        
        // Global click to clear selection
        d3.select('body').on('click', function() {
            d3.selectAll('circle').classed('selected', false);
            d3.selectAll('tr').classed('selected', false);
        });
        
    }).catch(err => {
        console.error('Error loading data:', err);
        document.getElementById('bubble-chart').innerHTML = '<p>Error loading data.</p>';
    });
})();
