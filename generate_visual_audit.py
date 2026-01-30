import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"
OUTPUT_FILE = "audit_report.html"

def get_context_header(content, img_line_index):
    # Search backwards for the nearest header
    lines = content.split('\n')
    for i in range(img_line_index, -1, -1):
        if lines[i].startswith('##'):
            return lines[i].strip()
    return "No Header Found"

def generate_report():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Wiki Visual Audit</title>
        <style>
            body { font-family: sans-serif; padding: 20px; background: #f0f0f0; }
            table { border-collapse: collapse; width: 100%; background: white; }
            th, td { border: 1px solid #ddd; padding: 10px; text-align: left; vertical-align: top; }
            th { background: #333; color: white; position: sticky; top: 0; }
            img { max-width: 300px; max-height: 300px; border: 1px solid #ccc; }
            .filename { font-weight: bold; color: #0056b3; }
            .header { color: #666; font-size: 0.9em; font-style: italic; }
            .caption { font-weight: bold; color: #d9534f; }
            .ok-row { background: #fff; }
            .path { font-family: monospace; font-size: 0.8em; color: #888; }
        </style>
    </head>
    <body>
        <h1>Wiki Image Audit Report</h1>
        <p>Open this file in your browser. Scroll down to verify images match their context.</p>
        <table>
            <thead>
                <tr>
                    <th width="20%">File / Section</th>
                    <th width="40%">Image & Path</th>
                    <th width="40%">Caption & Context</th>
                </tr>
            </thead>
            <tbody>
    """
    
    count = 0
    
    for root, dirs, files in os.walk(ROOT_DIR):
        sorted_files = sorted([f for f in files if f.endswith(".md")])
        for file in sorted_files:
            filepath = os.path.join(root, file)
            # relative path for display
            rel_file_path = os.path.relpath(filepath, ROOT_DIR)
            
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            
            lines = content.split('\n')
            
            for i, line in enumerate(lines):
                # Regex for image
                img_match = re.search(r'!\[(.*?)\]\((.*?)\)', line)
                if img_match:
                    alt_text = img_match.group(1)
                    img_path_md = img_match.group(2)
                    
                    # Resolve image path for HTML (assuming images are in /images relative to root or file)
                    # In this wiki, images seem to be in a root 'images' folder or relative. 
                    # We will try to make a relative link that works from the report file location (root of wiki).
                    
                    # If regex captured something like "images/foo.png", it works if report is in root.
                    # If file is deep "01_Platform/001.md" and refers to "images/foo.png", standard markdown viewers assume relative.
                    # But for our single report in root, "images/foo.png" is correct if 'images' is in root.
                    # Let's clean the path.
                    
                    clean_img_path = img_path_md.strip()
                    if clean_img_path.startswith('/'): clean_img_path = clean_img_path[1:]
                    
                    # Context
                    header = get_context_header(content, i)
                    
                    # Caption hunt
                    caption = "<em>No specific caption found</em>"
                    # Look ahead 5 lines
                    for j in range(1, 6):
                        if i+j < len(lines):
                            next_l = lines[i+j].strip()
                            # Check for <p><em>Figure...
                            cap_match = re.search(r'(Figure \d+:.*?)<', next_l)
                            if cap_match:
                                caption = cap_match.group(1)
                                break
                            if next_l.startswith("![") or next_l.startswith("##"):
                                break
                    
                    row_class = "ok-row"
                    
                    html_content += f"""
                    <tr class="{row_class}">
                        <td>
                            <div class="filename">{rel_file_path}</div>
                            <div class="header">Section: {header}</div>
                        </td>
                        <td>
                            <a href="{clean_img_path}" target="_blank">
                                <img src="{clean_img_path}" alt="Image not found: {clean_img_path}">
                            </a>
                            <div class="path">{clean_img_path}</div>
                        </td>
                        <td>
                            <div class="caption">{caption}</div>
                            <br>
                            <small><strong>Alt Text:</strong> {alt_text}</small>
                        </td>
                    </tr>
                    """
                    count += 1

    html_content += """
            </tbody>
        </table>
    </body>
    </html>
    """
    
    with open(os.path.join(ROOT_DIR, OUTPUT_FILE), "w", encoding="utf-8") as f:
        f.write(html_content)
        
    print(f"Report generated: {os.path.join(ROOT_DIR, OUTPUT_FILE)}")
    print(f"Total images found: {count}")

if __name__ == "__main__":
    generate_report()
