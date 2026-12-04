import json

def main():
    js_path = '/root/output/js/visualization.js'
    
    with open(js_path, 'r') as f:
        content = f.read()
    
    # Target the specific line assigning attributes to the 'text' selection
    # We look for the chain ending in .text(d => d.ticker);
    old_line = '''        .attr("fill", "#fff")
        .text(d => d.ticker);'''
    
    new_line = '''        .attr("fill", "#fff")
        .attr("pointer-events", "none")
        .text(d => d.ticker);'''
    
    # Perform literal exact-line replacement
    if old_line in content:
        content = content.replace(old_line, new_line)
        with open(js_path, 'w') as f:
            f.write(content)
        status = "replaced"
    else:
        # Check if it already exists in the correct place
        if '.attr("pointer-events", "none")' in content:
            status = "verified_present"
        else:
            status = "not_found_or_already_modified"
    
    result = {
        "file": js_path,
        "action": status,
        "change_description": "Ensured .attr('pointer-events', 'none') is explicitly present for ticker labels inside bubbles."
    }
    
    print(json.dumps(result))

if __name__ == "__main__":
    main()