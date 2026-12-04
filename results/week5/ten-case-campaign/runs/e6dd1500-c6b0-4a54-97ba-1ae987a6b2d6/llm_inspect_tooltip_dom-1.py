import json
import re

# Read index.html
with open('/root/output/index.html', 'r') as f:
    html_content = f.read()

# Read style.css
with open('/root/output/css/style.css', 'r') as f:
    css_content = f.read()

# Read visualization.js
with open('/root/output/js/visualization.js', 'r') as f:
    js_content = f.read()

# Inspect tooltip div in HTML
tooltip_div_match = re.search(r'<div\s+id="tooltip"(?:\s+class="([^"]*)")?\s*>', html_content)
has_id_tooltip = tooltip_div_match is not None
has_class_tooltip = False
current_classes = ""

if tooltip_div_match:
    if tooltip_div_match.group(1):
        current_classes = tooltip_div_match.group(1)
        has_class_tooltip = 'tooltip' in current_classes.split()

# Check CSS for .tooltip selector with opacity transition
css_has_tooltip_selector = '.tooltip' in css_content
css_has_opacity_transition = 'opacity' in css_content and 'transition' in css_content

# Analyze hover handlers in JS regarding ETF exclusion and pointer-events
etf_exclusion_present = 'if (d.is_etf) return;' in js_content or 'd.is_etf' in js_content and 'handleMouseOver' in js_content
ticker_pointer_events_none = 'pointer-events", "none"' in js_content or 'attr("pointer-events", "none")' in js_content

# Document findings
result = {
    "tooltip_div": {
        "found": has_id_tooltip,
        "has_id_tooltip": has_id_tooltip,
        "has_class_tooltip": has_class_tooltip,
        "current_classes": current_classes,
        "needs_class_addition": has_id_tooltip and not has_class_tooltip
    },
    "css_tooltip": {
        "selector_exists": css_has_tooltip_selector,
        "has_opacity_transition": css_has_opacity_transition
    },
    "js_hover_handlers": {
        "etf_exclusion_implemented": etf_exclusion_present,
        "ticker_label_pointer_events_none": ticker_pointer_events_none
    }
}

print(json.dumps(result))
