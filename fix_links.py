import os
import re

# Configuration
ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

file_map = {}
keyword_map = {}

print("Indexing files...")
for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md") and not file.startswith("_") and file != "Home.md":
            rel_dir = os.path.relpath(root, ROOT_DIR).replace("\\", "/")
            if rel_dir == ".": rel_dir = ""
            
            # 046-Finding-Dealers.md -> 046-Finding-Dealers
            filename_no_ext = file[:-3]
            
            # Store full relative path for linking (WITHOUT .md as requested)
            if rel_dir:
                full_link_path = f"{rel_dir}/{filename_no_ext}"
            else:
                full_link_path = filename_no_ext
            
            # Keys to match against
            file_map[filename_no_ext.lower()] = full_link_path
            
            # Textified filename: "Finding Dealers"
            text_name = re.sub(r'^\d+-', '', filename_no_ext)
            text_name = text_name.replace('-', ' ')
            
            keyword_map[text_name.lower()] = full_link_path


print(f"Indexed {len(list(keyword_map.keys()))} keywords.")

# Helper to find best match
def find_link_target(link_text):
    text_clean = link_text.lower().strip()
    
    # Try exact match
    if text_clean in keyword_map:
        return keyword_map[text_clean]
    
    # Try removing Category prefix e.g. "Showrooms – Finding Dealers" -> "Finding Dealers"
    if "–" in text_clean:
        parts = text_clean.split("–")
        suffix = parts[-1].strip()
        if suffix in keyword_map:
            return keyword_map[suffix]
    
    return None

# 2. Process all files and replace links
print("Processing files...")

link_regex = re.compile(r'\[\[(.*?)\]\]')
count_files_changed = 0

for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md") and not file.startswith(".") and file != "fix_links.py":
            file_path = os.path.join(root, file)
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if "[[" in content:
                     def context_aware_replace(m):
                         text = m.group(1)
                         tgt = find_link_target(text)
                         if tgt:
                             # Calculate relative path
                             abs_target = os.path.join(ROOT_DIR, tgt)
                             abs_current_dir = root
                             
                             # We use normal relative path logic
                             rel_path = os.path.relpath(abs_target, abs_current_dir)
                             rel_path = rel_path.replace("\\", "/")
                             return f"[{text}]({rel_path})"

                         # If not found, keep as is
                         return m.group(0)

                     new_content = link_regex.sub(context_aware_replace, content)
                     
                     if new_content != content:
                         with open(file_path, 'w', encoding='utf-8') as f_out:
                             f_out.write(new_content)
                         count_files_changed += 1
                         print(f"Updated {file}")

            except Exception as e:
                print(f"Error processing {file}: {e}")

print(f"Done. Updated {count_files_changed} files.")
