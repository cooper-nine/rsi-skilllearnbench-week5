import json

def generate_edit_plan():
    html_path = '/root/output/index.html'
    
    with open(html_path, 'r') as f:
        lines = f.readlines()
    
    target_line_number = 17
    # Adjust for 0-based indexing
    line_index = target_line_number - 1
    
    original_line = lines[line_index]
    
    # Verify the line contains id="tooltip" and lacks class="tooltip"
    if 'id="tooltip"' in original_line and 'class=' not in original_line:
        # Construct the replacement line preserving existing styles and id
        # Original: <div id="tooltip"></div>
        # Target:   <div id="tooltip" class="tooltip"></div>
        new_line = original_line.replace('<div id="tooltip">', '<div id="tooltip" class="tooltip">')
        
        edit_plan = {
            "file": html_path,
            "edits": [
                {
                    "line_number": target_line_number,
                    "action": "replace",
                    "original": original_line.rstrip('\n'),
                    "replacement": new_line.rstrip('\n')
                }
            ]
        }
    else:
        # Fallback if exact match fails, though inspection confirmed state
        edit_plan = {
            "file": html_path,
            "edits": [],
            "note": "No changes required or pattern not found exactly as expected"
        }
    
    print(json.dumps(edit_plan))

if __name__ == "__main__":
    generate_edit_plan()