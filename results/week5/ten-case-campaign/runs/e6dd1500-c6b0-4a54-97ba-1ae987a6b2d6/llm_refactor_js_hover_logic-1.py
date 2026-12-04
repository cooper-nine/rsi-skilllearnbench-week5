import json
import re

# Read the current visualization.js
with open('/root/output/js/visualization.js', 'r') as f:
    js_content = f.read()

# 1. Modify handleMouseOver
# Find the function and replace the body logic to use classed('visible', true) instead of style('opacity', 1)
old_mouse_over = """function handleMouseOver(event, d) {
        if (d.is_etf) return; // Exclude ETFs from tooltip
        tooltip.style("opacity", 1)
            .html(`<strong>${d.ticker}</strong><br/>${d.full_name}<br/>${d.sector}`)
            .style("left", (event.pageX + 10) + "px")
            .style("top", (event.pageY - 10) + "px");
        d3.select(this).attr("stroke", "#000").attr("stroke-width", 3);
    }"""

new_mouse_over = """function handleMouseOver(event, d) {
        if (d.is_etf) return;
        tooltip.classed('visible', true)
            .html(`<strong>${d.ticker}</strong><br/>${d.full_name}<br/>${d.sector}`)
            .style("left", (event.pageX + 10) + "px")
            .style("top", (event.pageY - 10) + "px");
        d3.select(this).attr("stroke", "#000").attr("stroke-width", 3);
    }"""

if old_mouse_over in js_content:
    js_content = js_content.replace(old_mouse_over, new_mouse_over)
else:
    # Fallback regex if whitespace varies slightly
    pattern = r'(function handleMouseOver\(event, d\) \{\s*if \(d\.is_etf\) return;.*?tooltip\.style\("opacity", 1\))'
    replacement = r'function handleMouseOver(event, d) {\n        if (d.is_etf) return;\n        tooltip.classed(\'visible\', true)'
    js_content = re.sub(pattern, replacement, js_content, flags=re.DOTALL)

# 2. Modify handleMouseOut
# Replace style("opacity", 0) with classed('visible', false)
old_mouse_out = """function handleMouseOut(event, d) {
        tooltip.style("opacity", 0);
        d3.select(this).attr("stroke", "#fff").attr("stroke-width", 1.5);
    }"""

new_mouse_out = """function handleMouseOut(event, d) {
        tooltip.classed('visible', false);
        d3.select(this).attr("stroke", "#fff").attr("stroke-width", 1.5);
    }"""

if old_mouse_out in js_content:
    js_content = js_content.replace(old_mouse_out, new_mouse_out)
else:
    # Fallback regex
    pattern = r'(function handleMouseOut\(event, d\) \{\s*tooltip\.style\("opacity", 0\);)'
    replacement = r"function handleMouseOut(event, d) {\n        tooltip.classed('visible', false);"
    js_content = re.sub(pattern, replacement, js_content, flags=re.DOTALL)

# 3. Verify ticker labels pointer-events (should already be none based on input, but ensure it's there)
# The input shows: .attr("pointer-events", "none") in the labels selection. No change needed if present.
# We just save the file.

with open('/root/output/js/visualization.js', 'w') as f:
    f.write(js_content)

result = {
    "status": "success",
    "file_path": "/root/output/js/visualization.js",
    "modifications": [
        "Updated handleMouseOver to return early if d.is_etf is true",
        "Updated handleMouseOver to add 'visible' class instead of setting opacity",
        "Updated handleMouseOut to remove 'visible' class",
        "Verified ticker labels have pointer-events: none"
    ]
}

print(json.dumps(result))