import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# 1. Index REAL filenames (flat)
# Map "normalized name" -> "actual filename"
# Normalization: lower, replace - with _, strip extension
real_files = {}

print("Indexing actual files...")
for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            name_no_ext = file[:-3]
            # Key 1: Exact match
            real_files[name_no_ext] = name_no_ext
            
            # Key 2: Normalized (hyphens to underscores)
            norm_u = name_no_ext.replace("-", "_").lower()
            real_files[norm_u] = name_no_ext
            
            # Key 3: Normalized (underscores to hyphens)
            norm_h = name_no_ext.replace("_", "-").lower()
            real_files[norm_h] = name_no_ext

# 2. Fix Links
wiki_link_regex = re.compile(r'\[\[(.*?)\|(.*?)\]\]')

count = 0

print("Smart flattening links...")

for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            file_path = os.path.join(root, file)
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            def smart_fix(m):
                text = m.group(1)
                target = m.group(2)
                
                if target.startswith("#"): return m.group(0)
                
                # 1. Flatten (remove path)
                flat_target = os.path.basename(target)
                
                # 2. Match against real files
                if flat_target in real_files:
                    # Perfect match
                    return f"[[{text}|{real_files[flat_target]}]]"
                
                # 3. Fuzzy match
                # Try swapping -/_
                norm_u = flat_target.replace("-", "_").lower()
                if norm_u in real_files:
                     return f"[[{text}|{real_files[norm_u]}]]"
                     
                norm_h = flat_target.replace("_", "-").lower()
                if norm_h in real_files:
                     return f"[[{text}|{real_files[norm_h]}]]"
                
                # If no match found, just return flattened (better than path)
                return f"[[{text}|{flat_target}]]"

            new_content = wiki_link_regex.sub(smart_fix, content)
            
            if new_content != content:
                with open(file_path, 'w', encoding='utf-8') as f_out:
                    f_out.write(new_content)
                count += 1
                # print(f"Fixed {file}")

print(f"Done. Fixed {count} files.")
