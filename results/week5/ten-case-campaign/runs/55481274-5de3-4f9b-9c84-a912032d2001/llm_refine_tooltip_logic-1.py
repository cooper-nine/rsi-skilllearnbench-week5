import json

def main():
    # Read the current visualization.js to verify state and plan edits
    with open('/root/output/js/visualization.js', 'r') as f:
        js_content = f.read()
    
    # Read the inspection report
    with open('/tmp/checkpoint.json', 'r') as f:
        checkpoint = json.load(f)
    
    report = checkpoint.get('hover-inspection-report.json', {})
    
    plan = {
        "file": "/root/output/js/visualization.js",
        "edits": [
            {
                "function": "handleMouseOver",
                "action": "verify_or_insert",
                "line_check": "if (d.is_etf) return;",
                "description": "Ensure the function begins with an explicit check to return early if d.is_etf is true, preventing tooltip and visual state changes for ETFs."
            },
            {
                "function": "handleMouseOut",
                "action": "verify",
                "requirements": [
                    "tooltip.style('opacity', 0)",
                    "d3.select(this).attr('stroke', '#fff').attr('stroke-width', 1.5)"
                ],
                "description": "Verify that opacity is reset to 0 and stroke highlights are removed correctly."
            },
            {
                "function": "handleClick",
                "action": "verify",
                "requirements": [
                    "No tooltip manipulation (no .style('opacity') or .html() calls on tooltip)"
                ],
                "description": "Ensure the click handler only manages selection highlighting and does not trigger tooltip behavior."
            }
        ],
        "constraints": [
            "Do not alter bubble sizing logic (getRadius function)",
            "Do not alter force simulation parameters",
            "Do not alter data loading logic",
            "ETF bubbles must have default cursor behavior and no visual state change on hover"
        ],
        "verification_status": {
            "etf_exclusion_present": "if (d.is_etf) return;" in js_content,
            "mouseout_resets_opacity": "tooltip.style(\"opacity\", 0)" in js_content,
            "mouseout_resets_stroke": "attr(\"stroke\", \"#fff\")" in js_content,
            "click_no_tooltip": "handleClick" in js_content and "tooltip" not in js_content.split("function handleClick")[1].split("}")[0] if "function handleClick" in js_content else True
        }
    }
    
    print(json.dumps(plan))

if __name__ == "__main__":
    main()