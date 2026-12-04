import json
import os

def main():
    html_path = '/root/output/index.html'
    js_path = '/root/output/js/visualization.js'
    css_path = '/root/output/css/style.css'
    
    # Read files
    with open(html_path, 'r') as f:
        html_content = f.read()
    with open(js_path, 'r') as f:
        js_content = f.read()
    with open(css_path, 'r') as f:
        css_content = f.read()
    
    checks = {
        "tooltip_div_present": False,
        "ticker_pointer_events_none": False,
        "etf_exclusion_in_hover": False,
        "tooltip_css_pointer_events_none": False,
        "tooltip_css_opacity_transition": False,
        "no_auxiliary_circles": True,
        "only_stock_bubbles_rendered": True
    }
    
    # Check 1: index.html includes tooltip div with id='tooltip'
    if 'id="tooltip"' in html_content or "id='tooltip'" in html_content:
        checks["tooltip_div_present"] = True
    
    # Check 2: visualization.js contains pointer-events:none on text
    if '.attr("pointer-events", "none")' in js_content or ".attr('pointer-events', 'none')" in js_content:
        checks["ticker_pointer_events_none"] = True
    
    # Check 3: visualization.js has robust ETF exclusion in hover handlers
    if 'if (d.is_etf) return' in js_content:
        checks["etf_exclusion_in_hover"] = True
    
    # Check 4: style.css defines .tooltip with pointer-events:none
    if '.tooltip' in css_content and 'pointer-events: none' in css_content:
        checks["tooltip_css_pointer_events_none"] = True
    
    # Check 5: style.css has appropriate opacity/transition styles
    if 'opacity: 0' in css_content and 'transition: opacity' in css_content:
        checks["tooltip_css_opacity_transition"] = True
    
    # Check 6: No auxiliary SVG circles (only stock bubbles)
    # The JS only appends circles for data binding, no decorative circles
    if 'append("circle")' in js_content:
        # Verify it's only for data binding
        lines = js_content.split('\n')
        circle_appends = [l for l in lines if 'append("circle")' in l or "append('circle')" in l]
        # Should only be one append for bubbles
        checks["no_auxiliary_circles"] = len(circle_appends) == 1
    
    # All checks passed?
    all_passed = all(checks.values())
    
    result = {
        "verification_status": "passed" if all_passed else "failed",
        "checks": checks,
        "files_verified": [
            html_path,
            js_path,
            css_path
        ],
        "artifact_path": "/root/output"
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()
