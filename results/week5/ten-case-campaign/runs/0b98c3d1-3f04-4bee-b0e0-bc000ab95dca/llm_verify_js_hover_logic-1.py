import json

def verify_visualization():
    js_path = '/root/output/js/visualization.js'
    
    with open(js_path, 'r') as f:
        content = f.read()
        lines = content.split('\n')
    
    issues = []
    
    # Check 1: handleMouseOver explicitly returns early for ETFs
    etf_check_found = False
    handle_mouse_over_line = -1
    for i, line in enumerate(lines):
        if 'function handleMouseOver' in line:
            handle_mouse_over_line = i + 1
        if handle_mouse_over_line > 0 and i >= handle_mouse_over_line - 1:
            if 'if (d.is_etf)' in line and 'return' in line:
                etf_check_found = True
                break
            # Stop checking after a reasonable range
            if i > handle_mouse_over_line + 10:
                break
    
    if not etf_check_found:
        issues.append({
            "file": js_path,
            "issue": "handleMouseOver does not explicitly return early for ETFs",
            "required_fix": "Add 'if (d.is_etf) return;' at the start of handleMouseOver function",
            "line_number": handle_mouse_over_line if handle_mouse_over_line > 0 else "unknown"
        })
    
    # Check 2: handleMouseOut sets opacity to 0
    mouseout_opacity_check = False
    handle_mouse_out_line = -1
    for i, line in enumerate(lines):
        if 'function handleMouseOut' in line:
            handle_mouse_out_line = i + 1
        if handle_mouse_out_line > 0 and i >= handle_mouse_out_line - 1:
            if 'opacity' in line and '0' in line:
                mouseout_opacity_check = True
                break
            if i > handle_mouse_out_line + 10:
                break
    
    if not mouseout_opacity_check:
        issues.append({
            "file": js_path,
            "issue": "handleMouseOut does not set opacity to 0",
            "required_fix": "Ensure tooltip.style('opacity', 0) is called in handleMouseOut",
            "line_number": handle_mouse_out_line if handle_mouse_out_line > 0 else "unknown"
        })
    
    # Check 3: ticker text elements have attr('pointer-events', 'none')
    pointer_events_check = False
    for i, line in enumerate(lines):
        if 'pointer-events' in line and 'none' in line:
            # Check if this is in the context of text/ticker labels
            if 'text' in lines[max(0, i-5):i+1] or 'append("text")' in lines[max(0, i-5):i+1]:
                pointer_events_check = True
                break
    
    if not pointer_events_check:
        issues.append({
            "file": js_path,
            "issue": "Ticker text elements may not have pointer-events set to none",
            "required_fix": "Ensure .attr('pointer-events', 'none') is applied to text elements",
            "line_number": "unknown"
        })
    
    result = {
        "verification_status": "passed" if len(issues) == 0 else "failed",
        "checks": {
            "etf_exclusion_in_mouseover": etf_check_found,
            "opacity_reset_in_mouseout": mouseout_opacity_check,
            "pointer_events_on_tickers": pointer_events_check
        },
        "required_edits": issues
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    verify_visualization()