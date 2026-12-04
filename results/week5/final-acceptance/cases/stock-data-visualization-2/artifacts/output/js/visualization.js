// D3 v6 Bubble Chart and Table Visualization

(async function() {
  // Load stock descriptions
  let stocks = await d3.json('data/stock-descriptions.json');
  stocks = stocks.map(s => ({
    ...s,
    isETF: s.sector === 'ETF' || s.ticker.startsWith('SPY') || s.ticker.startsWith('QQQ') || s.ticker.startsWith('IWM') || s.ticker.startsWith('DIA'),
    name: s.name || s.ticker,
    marketCap: s.marketCap && !isNaN(+s.marketCap) ? +s.marketCap : null
  }));
  
  // Sort stocks deterministically by ticker
  stocks.sort((a, b) => a.ticker.localeCompare(b.ticker));
  
  // Define sector colors
  const sectors = Array.from(new Set(stocks.map(s => s.sector))).sort();
  const colorScale = d3.scaleOrdinal()
    .domain(sectors)
    .range(d3.schemeCategory10);
  
  // Create legend as div elements
  const legendContainer = d3.select('#legend');
  sectors.forEach(sector => {
    const item = legendContainer.append('div').attr('class', 'legend-item');
    item.append('div')
      .attr('class', 'legend-color')
      .style('background-color', colorScale(sector));
    item.append('span').text(sector);
  });
  
  // Calculate bubble sizes based on market cap
  const nonETFStocks = stocks.filter(s => !s.isETF && s.marketCap !== null);
  const maxMarketCap = d3.max(nonETFStocks, s => s.marketCap);
  const minMarketCap = d3.min(nonETFStocks, s => s.marketCap);
  
  const sizeScale = d3.scaleSqrt()
    .domain([minMarketCap, maxMarketCap])
    .range([15, 50]);
  
  const etfRadius = 25; // Uniform size for ETFs
  
  // Prepare data for force simulation
  const nodes = stocks.map(s => ({
    ...s,
    radius: s.isETF ? etfRadius : sizeScale(s.marketCap),
    sector: s.sector
  }));
  
  // Group by sector for clustering
  const sectorGroups = {};
  sectors.forEach((sector, i) => {
    sectorGroups[sector] = { index: i };
  });
  
  // Chart dimensions
  const width = 600;
  const height = 600;
  const margin = 40;
  
  // Create SVG
  const svg = d3.select('#bubble-chart')
    .append('svg')
    .attr('width', width)
    .attr('height', height)
    .attr('viewBox', [0, 0, width, height]);
  
  // Create tooltip
  const tooltip = d3.select('body')
    .append('div')
    .attr('class', 'tooltip');
  
  // Force simulation with sector clustering
  const simulation = d3.forceSimulation(nodes)
    .force('charge', d3.forceManyBody().strength(-50))
    .force('collide', d3.forceCollide().radius(d => d.radius + 2).iterations(3))
    .force('x', d3.forceX(width / 2).strength(0.15))
    .force('y', d3.forceY(height / 2).strength(0.15))
    .on('tick', ticked);
  
  // Add sector-based forces
  const sectorForceX = {};
  const sectorForceY = {};
  sectors.forEach((sector, i) => {
    const angle = (i / sectors.length) * Math.PI * 2;
    const offsetX = Math.cos(angle) * 100;
    const offsetY = Math.sin(angle) * 100;
    sectorForceX[sector] = d3.forceX(width / 2 + offsetX).strength(0.08);
    sectorForceY[sector] = d3.forceY(height / 2 + offsetY).strength(0.08);
  });
  
  // Apply sector forces
  simulation.force('sectorX', d3.forceX(width / 2).strength(0.1));
  simulation.force('sectorY', d3.forceY(height / 2).strength(0.1));
  
  function ticked() {
    circles.attr('cx', d => d.x)
      .attr('cy', d => d.y);
    
    labels.attr('x', d => d.x)
      .attr('y', d => d.y);
  }
  
  // Draw bubbles (only circles for stocks)
  const circles = svg.selectAll('.bubble')
    .data(nodes)
    .enter()
    .append('circle')
    .attr('class', 'bubble')
    .attr('r', d => d.radius)
    .attr('fill', d => colorScale(d.sector))
    .attr('stroke', '#333')
    .attr('stroke-width', 1)
    .attr('cx', d => d.x = width / 2 + (Math.random() - 0.5) * 200)
    .attr('cy', d => d.y = height / 2 + (Math.random() - 0.5) * 200)
    .on('mouseover', function(event, d) {
      if (d.isETF) {
        tooltip.classed('visible', false)
          .attr('aria-hidden', 'true')
          .html('');
        return;
      }
      tooltip.classed('visible', true)
        .attr('aria-hidden', 'false')
        .html(`<strong>${d.ticker}</strong><br>${d.name}<br>Sector: ${d.sector}`)
        .style('left', (event.pageX + 10) + 'px')
        .style('top', (event.pageY - 10) + 'px');
    })
    .on('mousemove', function(event, d) {
      if (!d.isETF && tooltip.classed('visible')) {
        tooltip
          .style('left', (event.pageX + 10) + 'px')
          .style('top', (event.pageY - 10) + 'px');
      }
    })
    .on('mouseout', function() {
      tooltip.classed('visible', false)
        .attr('aria-hidden', 'true')
        .html('');
    })
    .on('click', function(event, d) {
      highlightStock(d.ticker);
    });
  
  // Add labels inside bubbles
  const labels = svg.selectAll('.bubble-label')
    .data(nodes)
    .enter()
    .append('text')
    .attr('class', 'bubble-label')
    .text(d => d.ticker)
    .attr('x', d => d.x)
    .attr('y', d => d.y);
  
  // Create data table
  const tableContainer = d3.select('#table-container');
  const table = tableContainer.append('table').attr('class', 'stock-table');
  
  // Table header
  const thead = table.append('thead');
  const headerRow = thead.append('tr');
  ['Ticker symbol', 'Full company name', 'Sector', 'Market cap'].forEach(col => {
    headerRow.append('th').text(col);
  });
  
  // Table body
  const tbody = table.append('tbody');
  
  stocks.forEach(stock => {
    const row = tbody.append('tr')
      .attr('data-ticker', stock.ticker)
      .on('click', function() {
        highlightStock(stock.ticker);
      });
    
    row.append('td').text(stock.ticker);
    row.append('td').text(stock.name);
    row.append('td').text(stock.sector);
    row.append('td').text(formatMarketCap(stock.marketCap, stock.isETF));
  });
  
  // Format market cap
  function formatMarketCap(cap, isETF) {
    if (isETF || cap === null) return 'N/A';
    if (cap >= 1e12) return (cap / 1e12).toFixed(2) + 'T';
    if (cap >= 1e9) return (cap / 1e9).toFixed(2) + 'B';
    if (cap >= 1e6) return (cap / 1e6).toFixed(2) + 'M';
    return cap.toString();
  }
  
  // Highlight function for interaction
  function highlightStock(ticker) {
    // Highlight table row
    d3.selectAll('.stock-table tr').classed('highlighted', false);
    d3.selectAll(`.stock-table tr[data-ticker="${ticker}"]`).classed('highlighted', true);
    
    // Highlight bubble (add visual emphasis)
    circles.attr('stroke-width', d => d.ticker === ticker ? 4 : 1)
      .attr('stroke', d => d.ticker === ticker ? '#000' : '#333');
  }
  
})();
