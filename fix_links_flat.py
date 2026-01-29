import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# Regex to find Wiki links: [[Text|Target]]
wiki_link_regex = re.compile(r'\[\[(.*?)\|(.*?)\]\]')

count = 0

print("Flattening Wiki links...")

for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            file_path = os.path.join(root, file)
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Function to strip folder from target
            def flatten_link(m):
                text = m.group(1)
                target = m.group(2)
                
                # Verify it is not an anchor link
                if target.startswith("#"):
                    return m.group(0)
                
                # Strip directory: "01_Platform/001_File" -> "001_File"
                if "/" in target:
                    flat_target = os.path.basename(target)
                    return f"[[{text}|{flat_target}]]"
                
                return m.group(0)

            new_content = wiki_link_regex.sub(flatten_link, content)
            
            if new_content != content:
                with open(file_path, 'w', encoding='utf-8') as f_out:
                    f_out.write(new_content)
                count += 1
                print(f"Flattened links in {file}")

print(f"Done. Updated {count} files.")
