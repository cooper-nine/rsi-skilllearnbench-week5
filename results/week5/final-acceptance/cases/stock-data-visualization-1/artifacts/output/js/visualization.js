// D3 v6 Bubble Chart and Table Visualization
(function() {
  // Configuration
  const width = 500;
  const height = 500;
  const margin = { top: 20, right: 20, bottom: 20, left: 20 };
  
  // Color scale for sectors
  const sectorColors = d3.scaleOrdinal()
    .domain(['ETF', 'Energy', 'Financial', 'Industry', 'Information Technology'])
    .range(['#9e9e9e', '#ff7043', '#42a5f5', '#66bb6a', '#ab47bc']);
  
  // Format market cap
  function formatMarketCap(value) {
    if (!value || value === 'N/A') return 'N/A';
    const num = parseFloat(value);
    if (isNaN(num)) return 'N/A';
    if (num >= 1e12) return (num / 1e12).toFixed(2) + 'T';
    if (num >= 1e9) return (num / 1e9).toFixed(2) + 'B';
    if (num >= 1e6) return (num / 1e6).toFixed(2) + 'M';
    if (num >= 1e3) return (num / 1e3).toFixed(2) + 'K';
    return num.toFixed(2);
  }
  
  // Load data
  Promise.all([
    d3.csv('data/stock-descriptions.csv')
  ]).then(function(data) {
    const stocks = data[0];
    
    // Sort stocks deterministically by ticker
    stocks.sort((a, b) => a.ticker.localeCompare(b.ticker));
    
    // Separate ETFs and non-ETFs
    const etfs = stocks.filter(s => s.sector === 'ETF');
    const nonEtfs = stocks.filter(s => s.sector !== 'ETF');
    
    // Calculate bubble sizes
    const maxMarketCap = d3.max(nonEtfs, s => parseFloat(s.marketCap) || 0);
    const minRadius = 15;
    const maxRadius = 50;
    
    stocks.forEach(stock => {
      if (stock.sector === 'ETF') {
        stock.radius = 25; // Uniform size for ETFs
      } else {
        const marketCap = parseFloat(stock.marketCap) || 0;
        stock.radius = minRadius + (marketCap / maxMarketCap) * (maxRadius - minRadius);
      }
    });
    
    // Create SVG
    const svg = d3.select('#bubble-chart')
      .append('svg')
      .attr('width', width)
      .attr('height', height)
      .attr('viewBox', `0 0 ${width} ${height}`);
    
    // Group sectors for clustering
    const sectorGroups = {};
    const sectors = ['ETF', 'Energy', 'Financial', 'Industry', 'Information Technology'];
    sectors.forEach((sector, i) => {
      const angle = (i / sectors.length) * 2 * Math.PI;
      const clusterRadius = 150;
      sectorGroups[sector] = {
        x: width / 2 + Math.cos(angle) * clusterRadius,
        y: height / 2 + Math.sin(angle) * clusterRadius
      };
    });
    
    // Create force simulation
    const simulation = d3.forceSimulation(stocks)
      .force('charge', d3.forceManyBody().strength(-50))
      .force('collide', d3.forceCollide(d => d.radius + 2).iterations(3))
      .force('x', d3.forceX(d => sectorGroups[d.sector].x).strength(2))
      .force('y', d3.forceY(d => sectorGroups[d.sector].y).strength(2))
      .stop();
    
    // Run simulation for fixed ticks for determinism
    for (let i = 0; i < 300; i++) {
      simulation.tick();
    }
    
    // Draw bubbles (only circles for stocks)
    const bubbles = svg.selectAll('.bubble')
      .data(stocks)
      .enter()
      .append('g')
      .attr('class', 'bubble')
      .attr('transform', d => `translate(${d.x},${d.y})`);
    
    bubbles.append('circle')
      .attr('r', d => d.radius)
      .attr('fill', d => sectorColors(d.sector))
      .attr('stroke', '#fff')
      .attr('stroke-width', 2)
      .attr('class', 'stock-bubble')
      .on('mouseover', function(event, d) {
        if (d.sector !== 'ETF') {
          const tooltip = d3.select('#tooltip');
          tooltip.classed('visible', true)
            .attr('aria-hidden', 'false')
            .html(`<strong>${d.ticker}</strong><br>${d['full name']}<br>Sector: ${d.sector}`)
            .style('left', (event.pageX + 10) + 'px')
            .style('top', (event.pageY - 10) + 'px');
        }
      })
      .on('mouseout', function() {
        const tooltip = d3.select('#tooltip');
        tooltip.classed('visible', false)
          .attr('aria-hidden', 'true');
      })
      .on('click', function(event, d) {
        highlightStock(d.ticker);
      });
    
    // Add labels inside bubbles
    bubbles.append('text')
      .attr('class', 'bubble-label')
      .text(d => d.ticker);
    
    // Create legend as div
    const legendContainer = d3.select('#legend');
    sectors.forEach(sector => {
      const item = legendContainer.append('div').attr('class', 'legend-item');
      item.append('div')
        .attr('class', 'legend-color')
        .style('background-color', sectorColors(sector));
      item.append('span').text(sector);
    });
    
    // Create table
    const tableContainer = d3.select('#stock-table-container');
    const table = tableContainer.append('table').attr('class', 'stock-table');
    
    // Table header
    const thead = table.append('thead');
    const headerRow = thead.append('tr');
    headerRow.append('th').text('Ticker symbol');
    headerRow.append('th').text('Full company name');
    headerRow.append('th').text('Sector');
    headerRow.append('th').text('Market cap');
    
    // Table body
    const tbody = table.append('tbody');
    stocks.forEach(stock => {
      const row = tbody.append('tr')
        .attr('data-ticker', stock.ticker)
        .on('click', function() {
          highlightStock(stock.ticker);
        });
      row.append('td').text(stock.ticker);
      row.append('td').text(stock['full name']);
      row.append('td').text(stock.sector);
      row.append('td').text(formatMarketCap(stock.marketCap));
    });
    
    // Highlight function
    function highlightStock(ticker) {
      // Highlight table row
      d3.selectAll('.stock-table tr').classed('highlighted', false);
      d3.selectAll(`.stock-table tr[data-ticker="${ticker}"]`).classed('highlighted', true);
      
      // Highlight bubble
      d3.selectAll('.stock-bubble')
        .attr('stroke-width', d => d.ticker === ticker ? 4 : 2)
        .attr('stroke', d => d.ticker === ticker ? '#ffd700' : '#fff');
      
      // Scroll to highlighted row
      const row = document.querySelector(`.stock-table tr[data-ticker="${ticker}"]`);
      if (row) {
        row.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    }
    
  }).catch(function(error) {
    console.error('Error loading data:', error);
  });
})();
