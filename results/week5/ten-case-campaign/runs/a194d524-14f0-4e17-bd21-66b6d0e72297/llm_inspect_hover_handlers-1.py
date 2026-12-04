import json
import re

def main():
    # Read visualization.js
    with open('/root/output/js/visualization.js', 'r') as f:
        js_content = f.read()

    # Read style.css
    with open('/root/output/css/style.css', 'r') as f:
        css_content = f.read()

    report = {
        "etf_exclusion_in_mouseover": False,
        "tooltip_pointer_events_none": False,
        "tooltip_opacity_transition": False,
        "ticker_text_pointer_events_none": False,
        "issues": []
    }

    # Check handleMouseOver for ETF exclusion
    # Look for the function definition and check for d.is_etf check
    mouse_over_match = re.search(r'function\s+handleMouseOver\s*\([^)]*\)\s*\{([^}]*(?:\{[^}]*\}[^}]*)*)\}', js_content, re.DOTALL)
    if mouse_over_match:
        func_body = mouse_over_match.group(1)
        if 'd.is_etf' in func_body and 'return' in func_body:
            # Verify the logic: if (d.is_etf) return;
            if re.search(r'if\s*\(\s*d\.is_etf\s*\)\s*return', func_body):
                report["etf_exclusion_in_mouseover"] = True
            else:
                report["issues"].append("ETF check exists in handleMouseOver but logic may be incorrect.")
        else:
            report["issues"].append("ETFs are not explicitly excluded in handleMouseOver function.")
    else:
        report["issues"].append("handleMouseOver function not found.")

    # Check CSS for #tooltip pointer-events:none
    tooltip_css_match = re.search(r'#tooltip\s*\{([^}]*)\}', css_content, re.DOTALL)
    if tooltip_css_match:
        tooltip_styles = tooltip_css_match.group(1)
        if 'pointer-events' in tooltip_styles and 'none' in tooltip_styles:
            report["tooltip_pointer_events_none"] = True
        else:
            report["issues"].append("#tooltip is missing pointer-events: none.")
        
        # Check for opacity transitions
        if 'transition' in tooltip_styles and 'opacity' in tooltip_styles:
            report["tooltip_opacity_transition"] = True
        else:
            report["issues"].append("#tooltip is missing opacity transition.")
    else:
        report["issues"].append("#tooltip style rule not found in CSS.")

    # Check if ticker text elements have pointer-events:none
    # In JS, look for .attr("pointer-events", "none") on text elements
    if 'attr("pointer-events", "none")' in js_content or "attr('pointer-events', 'none')" in js_content:
        # Verify it's applied to text/labels
        if re.search(r'append\("text"\)[^;]*?attr\("pointer-events",\s*"none"\)', js_content, re.DOTALL):
            report["ticker_text_pointer_events_none"] = True
        else:
            # Check alternative order
            if re.search(r'attr\("pointer-events",\s*"none"\)[^;]*?append\("text"\)', js_content):
                 report["ticker_text_pointer_events_none"] = True
            else:
                report["issues"].append("pointer-events:none is present but may not be correctly applied to ticker text elements.")
    else:
        report["issues"].append("Ticker text elements are missing pointer-events: none setting.")

    print(json.dumps(report))

if __name__ == "__main__":
    main()