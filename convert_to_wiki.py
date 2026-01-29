import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# Regex to find standard links: [Text](Path)
# We want to convert to: [[Text|PageName]]

link_regex = re.compile(r'\[(.*?)\]\((.*?)\)')
count = 0

def replacement(match):
    text = match.group(1)
    path = match.group(2)
    
    if path.startswith("http") or path.startswith("mailto"): 
        return match.group(0)
    
    filename = os.path.basename(path)
    if filename.endswith(".md"):
        filename = filename[:-3]
        
    return f"[[{text}|{filename}]]"

print("Converting links to Wiki format [[Text|PageName]]...")

for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md") and file != "convert_to_wiki.py" and file != "fix_links.py":
            file_path = os.path.join(root, file)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                new_content = link_regex.sub(replacement, content)
                
                if new_content != content:
                    with open(file_path, 'w', encoding='utf-8') as f_out:
                         f_out.write(new_content)
                    count += 1
                    print(f"Updated {file}")
            except Exception as e:
                print(f"Error {file}: {e}")

print(f"Finished. Updated {count} files.")
