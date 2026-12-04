import json

# Read the current index.html
with open('/root/output/index.html', 'r') as f:
    html_content = f.read()

# Define the target line to replace
old_line = '<div id="tooltip"></div>'
new_line = '<div id="tooltip" class="tooltip"></div>'

# Perform literal string replacement
if old_line in html_content:
    modified_content = html_content.replace(old_line, new_line)
    
    # Save the modified file
    with open('/root/output/index.html', 'w') as f:
        f.write(modified_content)
    
    result = {
        "status": "success",
        "change_applied": True,
        "file_path": "/root/output/index.html",
        "modification": f"Replaced '{old_line}' with '{new_line}'"
    }
else:
    result = {
        "status": "warning",
        "change_applied": False,
        "reason": "Target line not found exactly as specified",
        "searched_for": old_line
    }

print(json.dumps(result))
