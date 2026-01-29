import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# Regex to find Wiki links pointing to anchors: [[Text|#anchor]]
# We want to convert to standard markdown: [Text](#anchor)

wiki_anchor_regex = re.compile(r'\[\[(.*?)\|(#.*?)\]\]')
count = 0

def replacement(match):
    text = match.group(1)
    anchor = match.group(2)
    return f"[{text}]({anchor})"

print("Fixing anchor links [[Text|#anchor]] -> [Text](#anchor)...")

for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            file_path = os.path.join(root, file)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                new_content = wiki_anchor_regex.sub(replacement, content)
                
                if new_content != content:
                    with open(file_path, 'w', encoding='utf-8') as f_out:
                         f_out.write(new_content)
                    count += 1
                    print(f"Fixed {file}")
            except Exception as e:
                print(f"Error {file}: {e}")

print(f"Finished. Fixed {count} files.")
