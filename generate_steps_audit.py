import os
import re
import markdown

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"
OUTPUT_FILE = "steps_audit.html"

def extract_steps(content):
    # Regex to capture content specifically under "## Step-by-step guide" until the next "## " header
    # or end of file.
    match = re.search(r'## Step-by-step guide\s*(.*?)\s*(?=## |\Z)', content, re.DOTALL)
    if match:
        return match.group(1).strip()
    return None

def generate_report():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Wiki Steps Audit</title>
        <style>
            body { font-family: sans-serif; padding: 20px; background: #f5f5f5; color: #333; }
            .card { background: white; padding: 20px; margin-bottom: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            h2.filename { margin-top: 0; color: #0056b3; border-bottom: 2px solid #eee; padding-bottom: 10px; font-size: 1.2em; display: flex; justify-content: space-between; }
            .section-path { font-size: 0.8em; color: #888; font-weight: normal; }
            .content { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; }
            .empty-warning { color: red; font-weight: bold; background: #ffe6e6; padding: 10px; border-radius: 4px; }
            code { background: #f0f0f0; padding: 2px 5px; border-radius: 3px; }
        </style>
    </head>
    <body>
        <h1>Wiki Instructions Audit</h1>
        <p>Review the specific instructions from each page below.</p>
    """
    
    count = 0
    missing_count = 0
    
    for root, dirs, files in os.walk(ROOT_DIR):
        sorted_files = sorted([f for f in files if f.endswith(".md")])
        for file in sorted_files:
            filepath = os.path.join(root, file)
            rel_file_path = os.path.relpath(filepath, ROOT_DIR)
            
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            
            steps_content = extract_steps(content)
            
            html_content += f'<div class="card">'
            html_content += f'<h2 class="filename">{file} <span class="section-path">{rel_file_path}</span></h2>'
            
            if steps_content:
                # Convert markdown to html for nicer reading
                html_steps = markdown.markdown(steps_content)
                html_content += f'<div class="content">{html_steps}</div>'
            else:
                html_content += '<div class="empty-warning">⚠️ No "Step-by-step guide" section found (or empty)</div>'
                missing_count += 1
                
            html_content += '</div>'
            count += 1

    html_content += """
    </body>
    </html>
    """
    
    with open(os.path.join(ROOT_DIR, OUTPUT_FILE), "w", encoding="utf-8") as f:
        f.write(html_content)
        
    print(f"Report generated: {os.path.join(ROOT_DIR, OUTPUT_FILE)}")
    print(f"Total files: {count}")
    print(f"Files missing steps: {missing_count}")

if __name__ == "__main__":
    generate_report()
