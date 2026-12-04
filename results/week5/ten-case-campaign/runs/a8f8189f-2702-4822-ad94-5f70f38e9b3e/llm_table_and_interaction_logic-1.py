import json
import os

def main():
    # Read the previous checkpoint to get the data path and logic config
    with open('/tmp/checkpoint.json', 'r') as f:
        prev_checkpoint = json.load(f)
    
    data_prep = prev_checkpoint.get('checkpoint-data-prepared', {})
    data_path = data_prep.get('data_path')
    
    if not data_path or not os.path.exists(data_path):
        raise FileNotFoundError(f"Data file not found at {data_path}")
    
    with open(data_path, 'r') as f:
        stocks = json.load(f)
    
    # Define the HTML table structure and interaction logic configuration
    table_config = {
        "columns": [
            {"key": "ticker", "label": "Ticker symbol"},
            {"key": "full_name", "label": "Full company name"},
            {"key": "sector", "label": "Sector"},
            {"key": "marketCap", "label": "Market cap", "format": "compact"}
        ],
        "interaction": {
            "bidirectional_linking": True,
            "selection_criterion": "exact_ticker_match",
            "events": {
                "bubble_click": "highlight_table_row",
                "row_click": "highlight_bubble"
            }
        },
        "styling": {
            "selected_state_class": "selected",
            "tooltip_transition_class": "visible",
            "tooltip_default_opacity": 0,
            "tooltip_visible_opacity": 1,
            "transition_duration": "0.2s"
        },
        "number_formatting": {
            "market_cap_rule": "d3.format('.2s')",
            "examples": ["1.64T", "500.00B", "2.50M"]
        }
    }
    
    # Prepare CSS styles snippet for the next stage
    css_snippet = """
    /* Table Row Selection */
    tr.selected {
        background-color: #e3f2fd;
        font-weight: bold;
        cursor: pointer;
    }
    
    /* Bubble Selection */
    circle.selected {
        stroke: #000;
        stroke-width: 3px;
        filter: drop-shadow(0px 0px 2px rgba(0,0,0,0.5));
    }
    
    /* Tooltip Visibility Transitions */
    .tooltip {
        position: absolute;
        padding: 10px;
        background: rgba(0, 0, 0, 0.8);
        color: white;
        border-radius: 4px;
        pointer-events: none;
        opacity: 0; /* Default hidden */
        transition: opacity 0.2s ease-in-out;
        z-index: 1000;
        font-size: 12px;
    }
    
    .tooltip.visible {
        opacity: 1; /* Visible when class added */
    }
    """
    
    # Save the table logic configuration
    output_path = "/tmp/table_logic_config.json"
    with open(output_path, 'w') as f:
        json.dump({
            "config": table_config,
            "css_snippet": css_snippet,
            "data_columns": [c['key'] for c in table_config['columns']]
        }, f, indent=2)
    
    # Print the checkpoint payload
    print(json.dumps({
        "config_path": output_path,
        "table_columns": [c['label'] for c in table_config['columns']],
        "interaction_enabled": table_config['interaction']['bidirectional_linking'],
        "formatting_rule": table_config['number_formatting']['market_cap_rule']
    }))

if __name__ == "__main__":
    main()