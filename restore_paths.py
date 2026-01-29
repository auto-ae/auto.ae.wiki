import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# 1. Map Filename -> Relative Path (without extension)
# e.g. "003_Marketplace-Overview" -> "01_Platform/003_Marketplace-Overview"
file_path_map = {}

print("Indexing files...")
for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md") and not file.startswith("."): # ignore hidden
             filename_no_ext = file[:-3]
             rel_dir = os.path.relpath(root, ROOT_DIR).replace("\\", "/")
             
             if rel_dir == ".": 
                 rel_dir = ""
             
             if rel_dir:
                 full_path = f"{rel_dir}/{filename_no_ext}"
             else:
                 full_path = filename_no_ext
                 
             file_path_map[filename_no_ext] = full_path

print(f"Indexed {len(file_path_map)} files.")

# 2. Regex to find Wiki links: [[Text|Target]]
wiki_link_regex = re.compile(r'\[\[(.*?)\|(.*?)\]\]')

count = 0

print("Restoring folder paths in links...")

for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            file_path = os.path.join(root, file)
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            def restore_path(m):
                text = m.group(1)
                target = m.group(2)
                
                # Check if target is just a filename (no slash) and not an anchor
                if "/" not in target and not target.startswith("#"):
                    # Try to find the full path for this filename
                    if target in file_path_map:
                        full_path = file_path_map[target]
                        return f"[[{text}|{full_path}]]"
                
                return m.group(0)

            new_content = wiki_link_regex.sub(restore_path, content)
            
            if new_content != content:
                with open(file_path, 'w', encoding='utf-8') as f_out:
                    f_out.write(new_content)
                count += 1
                # print(f"Restored paths in {file}")

print(f"Done. Updated {count} files.")
