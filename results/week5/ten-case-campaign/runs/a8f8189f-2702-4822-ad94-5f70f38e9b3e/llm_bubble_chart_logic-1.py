import json
import os

def main():
    # Read the previous checkpoint to get the data path and metadata
    with open('/tmp/checkpoint.json', 'r') as f:
        prev_checkpoint = json.load(f)
    
    data_prep = prev_checkpoint.get('checkpoint-data-prepared', {})
    data_path = data_prep.get('data_path')
    
    if not data_path or not os.path.exists(data_path):
        raise FileNotFoundError(f"Data file not found at {data_path}")
    
    with open(data_path, 'r') as f:
        stocks = json.load(f)
    
    # Extract unique sectors for color scale definition
    # Exclude 'ETF' from the categorical color scale if it's treated as a separate group without specific sector color,
    # or include it if we want a color for it. The prompt says "mapping sectors to distinct colors".
    # Usually ETFs are grayed out or given a neutral color. Let's include all unique sectors found.
    unique_sectors = list(set(s['sector'] for s in stocks if s['sector']))
    unique_sectors.sort()  # Deterministic order
    
    # Define D3 Force Simulation Parameters logic
    # We will construct a JSON object that represents the configuration and logic needed for the D3 script.
    
    # 1. Force Simulation Configuration
    force_config = {
        "forceX_strength": 0.1,
        "forceY_strength": 0.1,
        "forceCollide_strength": 1.0,
        "forceManyBody_strength": -50, # Optional: slight repulsion to spread clusters
        "velocityDecay": 0.4,
        "alphaTarget": 0.05,
        "iterations": 300 # Fixed iterations for determinism
    }
    
    # 2. Clustering Logic (Pseudo-code representation for the D3 generator)
    # In D3: 
    # forceX(d => xScale(sectorCenters[d.sector]))
    # forceY(d => yScale(sectorCenters[d.sector]))
    # We need to define how centers are calculated. 
    # Strategy: Divide SVG width/height by number of sectors or use a grid.
    clustering_strategy = "grid" # or "linear"
    
    # 3. Radius Scale Logic
    # Stocks: sqrt(marketCap) scaled
    # ETFs: fixed radius
    radius_config = {
        "stock_scale_type": "sqrt",
        "stock_domain_field": "marketCap",
        "stock_range_min": 5,
        "stock_range_max": 40,
        "etf_fixed_radius": 15
    }
    
    # 4. Color Scale Logic
    # Categorical scale mapping sector to color
    # D3 schemeCategory10 or similar
    color_config = {
        "scale_type": "ordinal",
        "scheme": "d3.schemeCategory10",
        "domain": unique_sectors,
        "default_color": "#cccccc" # For ETFs or unknown
    }
    
    # 5. Tooltip Logic
    # Filter: Only non-ETF stocks
    # Content: ticker, full_name, sector
    tooltip_config = {
        "filter_condition": "d.isETF === false",
        "content_fields": ["ticker", "full_name", "sector"],
        "html_template": "<strong>{{ticker}}</strong><br/>{{full_name}}<br/><em>{{sector}}</em>"
    }
    
    # 6. SVG Rendering Constraints
    # Only stock bubbles use <circle>. No auxiliary circles.
    # ETFs might be represented differently or just as circles with fixed radius but no tooltip?
    # Prompt: "Ensure no auxiliary SVG circles are created; only stock bubbles use <circle> elements."
    # This implies ETFs might NOT be circles, or if they are, they are the "stock bubbles" (data points).
    # Re-reading: "assign a uniform radius for ETFs". So ETFs ARE circles.
    # The constraint "no auxiliary SVG circles" likely means don't create extra decorative circles.
    # "only stock bubbles use <circle> elements" -> This is slightly ambiguous. 
    # Interpretation: All data points (Stocks + ETFs) are circles. "Stock bubbles" refers to the data entities.
    # However, the tooltip filter says "only appear for non-ETF stocks".
    # Let's assume both are circles, but interaction differs.
    
    rendering_config = {
        "element_type": "circle",
        "bind_data_to": "all_nodes", # Stocks and ETFs
        "auxiliary_circles_allowed": False
    }
    
    # Construct the final logic payload
    bubble_logic = {
        "forces": force_config,
        "clustering": clustering_strategy,
        "radius": radius_config,
        "color": color_config,
        "tooltip": tooltip_config,
        "rendering": rendering_config,
        "data_summary": {
            "total_nodes": len(stocks),
            "sectors": unique_sectors
        }
    }
    
    # Save the logic configuration to a file for the next stage (HTML generation)
    output_path = "/tmp/bubble_logic_config.json"
    with open(output_path, 'w') as f:
        json.dump(bubble_logic, f, indent=2)
    
    # Print the checkpoint payload
    print(json.dumps({
        "config_path": output_path,
        "logic_summary": {
            "sectors_count": len(unique_sectors),
            "force_params_set": True,
            "tooltip_filter_active": True
        }
    }))

if __name__ == "__main__":
    main()