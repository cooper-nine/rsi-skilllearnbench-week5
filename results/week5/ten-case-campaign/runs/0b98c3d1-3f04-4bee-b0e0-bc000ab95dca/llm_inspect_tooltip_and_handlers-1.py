import json
import re

def inspect_files():
    # Read input files
    with open('/root/output/index.html', 'r') as f:
        html_content = f.read()
    
    with open('/root/output/js/visualization.js', 'r') as f:
        js_content = f.read()
    
    with open('/root/output/css/style.css', 'r') as f:
        css_content = f.read()
    
    html_lines = html_content.split('\n')
    js_lines = js_content.split('\n')
    css_lines = css_content.split('\n')
    
    report = {
        "tooltip_div": {
            "id": None,
            "class": None,
            "line_number": None,
            "has_both_id_and_class": False
        },
        "hover_handlers": {
            "attached_to_circles": False,
            "etf_exclusion_present": False,
            "line_number_handleMouseOver": None
        },
        "pointer_events": {
            "ticker_labels_have_pointer_events_none": False,
            "tooltip_has_pointer_events_none": False,
            "css_line_tooltip_pointer_events": None
        },
        "required_edits": []
    }
    
    # Inspect tooltip div in HTML
    for i, line in enumerate(html_lines, 1):
        if 'id="tooltip"' in line or "id='tooltip'" in line:
            report["tooltip_div"]["id"] = "tooltip"
            report["tooltip_div"]["line_number"] = i
            # Check for class on same line or nearby
            if 'class="tooltip"' in line or "class='tooltip'" in line:
                report["tooltip_div"]["class"] = "tooltip"
                report["tooltip_div"]["has_both_id_and_class"] = True
            break
    
    # If id found but class not on same line, check if class exists elsewhere in the tag
    if report["tooltip_div"]["id"] and not report["tooltip_div"]["has_both_id_and_class"]:
        # Look for the full div tag spanning multiple lines if needed
        start_line = report["tooltip_div"]["line_number"] - 1
        # Find the closing > of the div tag
        div_tag = ""
        for j in range(start_line, min(start_line + 5, len(html_lines))):
            div_tag += html_lines[j]
            if '>' in html_lines[j]:
                break
        
        if 'class="tooltip"' in div_tag or "class='tooltip'" in div_tag:
            report["tooltip_div"]["class"] = "tooltip"
            report["tooltip_div"]["has_both_id_and_class"] = True
    
    # Inspect hover handlers in JS
    in_handleMouseOver = False
    for i, line in enumerate(js_lines, 1):
        if 'function handleMouseOver' in line:
            report["hover_handlers"]["line_number_handleMouseOver"] = i
            in_handleMouseOver = True
        if in_handleMouseOver and 'd.is_etf' in line and 'return' in line:
            report["hover_handlers"]["etf_exclusion_present"] = True
            in_handleMouseOver = False
        if '.on("mouseover", handleMouseOver)' in line or ".on('mouseover', handleMouseOver)" in line:
            report["hover_handlers"]["attached_to_circles"] = True
    
    # Inspect pointer-events in CSS
    in_tooltip_block = False
    for i, line in enumerate(css_lines, 1):
        if '#tooltip' in line:
            in_tooltip_block = True
        if in_tooltip_block and 'pointer-events' in line and 'none' in line:
            report["pointer_events"]["tooltip_has_pointer_events_none"] = True
            report["pointer_events"]["css_line_tooltip_pointer_events"] = i
            in_tooltip_block = False
        
        # Check for ticker label pointer-events (in JS, not CSS typically)
        if 'attr("pointer-events", "none")' in line or "attr('pointer-events', 'none')" in line:
            if 'text' in js_lines[i-2:i+2] or 'label' in js_lines[i-2:i+2].join('').lower():
                report["pointer_events"]["ticker_labels_have_pointer_events_none"] = True
    
    # Specifically check JS for ticker labels pointer-events
    for i, line in enumerate(js_lines, 1):
        if 'attr("pointer-events", "none")' in line or "attr('pointer-events', 'none')" in line:
            # Check context - look at previous lines for text/label selection
            context = '\n'.join(js_lines[max(0,i-5):i])
            if 'text' in context.lower() or 'label' in context.lower() or 'ticker' in context.lower():
                report["pointer_events"]["ticker_labels_have_pointer_events_none"] = True
                break
    
    # Determine required edits
    if not report["tooltip_div"]["has_both_id_and_class"]:
        edit_info = {
            "file": "/root/output/index.html",
            "issue": "Tooltip div missing class='tooltip'",
            "current_state": f"id={report['tooltip_div']['id']}, class={report['tooltip_div']['class']}",
            "fix": "Add class='tooltip' to the tooltip div element",
            "line_number": report["tooltip_div"]["line_number"]
        }
        report["required_edits"].append(edit_info)
    
    if not report["pointer_events"]["ticker_labels_have_pointer_events_none"]:
        edit_info = {
            "file": "/root/output/js/visualization.js",
            "issue": "Ticker labels may not have pointer-events:none",
            "current_state": "Need to verify text elements have pointer-events set to none",
            "fix": "Ensure text elements representing tickers have .attr('pointer-events', 'none')",
            "line_number": None
        }
        report["required_edits"].append(edit_info)
    
    if not report["hover_handlers"]["etf_exclusion_present"]:
        edit_info = {
            "file": "/root/output/js/visualization.js",
            "issue": "ETF hovers not excluded in handleMouseOver",
            "current_state": "Missing early return for ETF data points",
            "fix": "Add 'if (d.is_etf) return;' at the start of handleMouseOver function",
            "line_number": report["hover_handlers"]["line_number_handleMouseOver"]
        }
        report["required_edits"].append(edit_info)
    
    return report

if __name__ == "__main__":
    result = inspect_files()
    print(json.dumps(result))
