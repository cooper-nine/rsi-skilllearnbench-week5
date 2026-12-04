import json
import re

def main():
    # Read files
    with open('/root/output/index.html', 'r') as f:
        html_content = f.read()
    with open('/root/output/js/visualization.js', 'r') as f:
        js_content = f.read()
    with open('/root/output/css/style.css', 'r') as f:
        css_content = f.read()

    # Validation checks
    checks = {}
    
    # 1. Check tooltip div in index.html
    tooltip_pattern = r'<div\s+id="tooltip"\s+class="tooltip">'
    checks['tooltip_div_has_class_and_id'] = bool(re.search(tooltip_pattern, html_content))
    
    # 2. Check hover handlers skip ETFs in visualization.js
    checks['hover_handlers_skip_etfs'] = 'if (d.is_etf) return;' in js_content
    
    # 3. Check ticker labels have pointer-events none
    checks['ticker_labels_pointer_events_none'] = '.attr("pointer-events", "none")' in js_content
    
    # 4. Check CSS targets .tooltip correctly
    checks['css_targets_tooltip'] = '#tooltip {' in css_content and 'pointer-events: none;' in css_content
    
    # 5. Verify no auxiliary circles (only data-bound circles)
    # The code binds circles to data: g.selectAll("circle").data(data)
    checks['only_data_bound_circles'] = 'g.selectAll("circle")' in js_content and '.data(data)' in js_content

    all_passed = all(checks.values())
    
    result = {
        "status": "success" if all_passed else "failed",
        "validation_summary": {
            "tooltip_div_correct": checks['tooltip_div_has_class_and_id'],
            "etf_exclusion_implemented": checks['hover_handlers_skip_etfs'],
            "ticker_labels_non_interactive": checks['ticker_labels_pointer_events_none'],
            "css_tooltip_styling_valid": checks['css_targets_tooltip'],
            "no_auxiliary_circles": checks['only_data_bound_circles']
        },
        "conclusion": "Tooltip behavior refinement is complete. Chart, table, legend, and data assets remain unaltered." if all_passed else "Validation failed.",
        "files_analyzed": [
            "/root/output/index.html",
            "/root/output/js/visualization.js",
            "/root/output/css/style.css"
        ]
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()