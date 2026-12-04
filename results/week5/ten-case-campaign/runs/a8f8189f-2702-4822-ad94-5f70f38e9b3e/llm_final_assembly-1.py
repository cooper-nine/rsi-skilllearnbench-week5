import json
import os
import shutil

def main():
    # Read previous checkpoints
    with open('/tmp/checkpoint.json', 'r') as f:
        prev = json.load(f)
    
    data_path = prev['checkpoint-data-prepared']['data_path']
    with open(data_path, 'r') as f:
        stocks = json.load(f)
    
    # Ensure output directories exist
    os.makedirs('/root/output/css', exist_ok=True)
    os.makedirs('/root/output/js', exist_ok=True)
    os.makedirs('/root/output/data/indiv-stock', exist_ok=True)
    
    # Copy D3 library
    shutil.copy('/tmp/d3.v6.min.js', '/root/output/js/d3.v6.min.js')
    
    # Copy input data
    if os.path.exists('/root/data/stock-descriptions.csv'):
        shutil.copy('/root/data/stock-descriptions.csv', '/root/output/data/')
    if os.path.exists('/root/data/indiv-stock'):
        for f in os.listdir('/root/data/indiv-stock'):
            src = os.path.join('/root/data/indiv-stock', f)
            if os.path.isfile(src):
                shutil.copy(src, '/root/output/data/indiv-stock/')
    
    # Generate CSS
    css_content = """
body { font-family: Arial, sans-serif; margin: 20px; display: flex; gap: 20px; }
#chart-container { flex: 2; position: relative; }
#table-container { flex: 1; overflow-y: auto; max-height: 800px; }
#legend { margin-bottom: 15px; display: flex; flex-wrap: wrap; gap: 10px; }
.legend-item { display: flex; align-items: center; font-size: 14px; }
.legend-color { width: 15px; height: 15px; border-radius: 50%; margin-right: 5px; }
table { width: 100%; border-collapse: collapse; font-size: 12px; }
th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
th { background-color: #f2f2f2; position: sticky; top: 0; }
tr:hover { background-color: #f5f5f5; cursor: pointer; }
tr.selected { background-color: #e3f2fd; font-weight: bold; }
circle { stroke: #fff; stroke-width: 1.5px; cursor: pointer; transition: all 0.2s; }
circle.selected { stroke: #000; stroke-width: 3px; }
text { pointer-events: none; font-size: 10px; fill: #000; text-anchor: middle; dominant-baseline: middle; }
.tooltip { position: absolute; padding: 10px; background: rgba(0,0,0,0.8); color: #fff; border-radius: 4px; pointer-events: none; opacity: 0; transition: opacity 0.2s; z-index: 1000; font-size: 12px; }
.tooltip.visible { opacity: 1; }
"""
    with open('/root/output/css/style.css', 'w') as f:
        f.write(css_content)
    
    # Prepare JS data
    sectors = sorted(list(set(s['sector'] for s in stocks)))
    sector_colors = {s: d3_color(i, len(sectors)) for i, s in enumerate(sectors)}
    
    js_data = {
        "stocks": stocks,
        "sectors": sectors,
        "colors": sector_colors
    }
    
    # Generate Visualization JS
    js_content = generate_js(js_data)
    with open('/root/output/js/visualization.js', 'w') as f:
        f.write(js_content)
    
    # Generate HTML
    html_content = generate_html()
    with open('/root/output/index.html', 'w') as f:
        f.write(html_content)
    
    print(json.dumps({
        "html_path": "/root/output/index.html",
        "css_path": "/root/output/css/style.css",
        "js_path": "/root/output/js/visualization.js",
        "d3_path": "/root/output/js/d3.v6.min.js",
        "data_path": "/root/output/data"
    }))

def d3_color(i, n):
    # Simple categorical color scheme
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf"]
    return colors[i % len(colors)]

def generate_js(data):
    stocks_json = json.dumps(data['stocks'])
    sectors_json = json.dumps(data['sectors'])
    colors_json = json.dumps(data['colors'])
    
    return f'''
(function() {{
    const stocks = {stocks_json};
    const sectors = {sectors_json};
    const colors = {colors_json};
    
    // Sort stocks deterministically
    stocks.sort((a, b) => a.ticker.localeCompare(b.ticker));
    
    // Create legend
    const legendDiv = document.getElementById('legend');
    sectors.forEach(sector => {{
        const item = document.createElement('div');
        item.className = 'legend-item';
        item.innerHTML = `<div class="legend-color" style="background-color: ${{colors[sector]}}"></div>${{sector}}`;
        legendDiv.appendChild(item);
    }});
    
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
    const sectorGroups = {{}};
    stocks.forEach(s => {{
        if (!sectorGroups[s.sector]) sectorGroups[s.sector] = [];
        sectorGroups[s.sector].push(s);
    }});
    
    let angle = 0;
    const sectorList = Object.keys(sectorGroups).sort();
    sectorList.forEach((sector, si) => {{
        const group = sectorGroups[sector];
        const groupAngle = (si / sectorList.length) * 2 * Math.PI;
        const radius = 150;
        group.forEach((s, i) => {{
            const offsetAngle = (i / group.length) * 2 * Math.PI;
            s.x = width/2 + Math.cos(groupAngle) * radius + Math.cos(offsetAngle) * 50;
            s.y = height/2 + Math.sin(groupAngle) * radius + Math.sin(offsetAngle) * 50;
        }});
    }});
    
    // Run fixed ticks
    for (let i = 0; i < 300; i++) {{
        simulation.tick();
    }}
    
    // Draw bubbles (only circles for stocks)
    const circles = svg.selectAll('circle')
        .data(stocks)
        .enter()
        .append('circle')
        .attr('r', d => d.radius)
        .attr('fill', d => colors[d.sector])
        .attr('cx', d => d.x)
        .attr('cy', d => d.y)
        .attr('id', d => `bubble-${{d.ticker}}`);
    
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
        .on('mouseover', function(event, d) {{
            if (d.isETF) return;
            tooltip.classed('visible', true)
                .html(`<strong>${{d.ticker}}</strong><br/>${{d.full_name}}<br/>${{d.sector}}`)
                .style('left', (event.pageX + 10) + 'px')
                .style('top', (event.pageY - 10) + 'px');
        }})
        .on('mouseout', function() {{
            tooltip.classed('visible', false);
        }})
        .on('click', function(event, d) {{
            highlightStock(d.ticker);
        }});
    
    // Table generation
    const tableBody = document.querySelector('#stock-table tbody');
    const formatCap = d3.format('.2s');
    
    stocks.forEach(s => {{
        const row = document.createElement('tr');
        row.id = `row-${{s.ticker}}`;
        row.innerHTML = `
            <td>${{s.ticker}}</td>
            <td>${{s.full_name}}</td>
            <td>${{s.sector}}</td>
            <td>${{s.marketCap ? formatCap(s.marketCap) : 'N/A'}}</td>
        `;
        row.addEventListener('click', () => highlightStock(s.ticker));
        tableBody.appendChild(row);
    }});
    
    // Highlight function
    function highlightStock(ticker) {{
        // Clear previous
        d3.selectAll('circle').classed('selected', false);
        d3.selectAll('tr').classed('selected', false);
        
        // Highlight new
        d3.select(`#bubble-${{ticker}}`).classed('selected', true);
        const row = document.getElementById(`row-${{ticker}}`);
        if (row) {{
            row.classList.add('selected');
            row.scrollIntoView({{behavior: 'smooth', block: 'center'}});
        }}
    }}
    
    // Stop simulation
    simulation.stop();
}})();
'''

def generate_html():
    return '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Visualization</title>
    <link rel="stylesheet" href="css/style.css">
    <script src="js/d3.v6.min.js"></script>
</head>
<body>
    <div id="chart-container">
        <div id="legend"></div>
        <div id="tooltip" class="tooltip"></div>
    </div>
    <div id="table-container">
        <h3>Stock Data</h3>
        <table id="stock-table">
            <thead>
                <tr>
                    <th>Ticker symbol</th>
                    <th>Full company name</th>
                    <th>Sector</th>
                    <th>Market cap</th>
                </tr>
            </thead>
            <tbody></tbody>
        </table>
    </div>
    <script src="js/visualization.js"></script>
</body>
</html>'''

if __name__ == "__main__":
    main()