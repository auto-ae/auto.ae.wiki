import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# 1. Index REAL filenames (flat)
# Map "normalized name" -> "actual filename"
real_files = {}
valid_filenames = set()

print("Indexing actual files...")
for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            name_no_ext = file[:-3]
            valid_filenames.add(name_no_ext)
            
            # Key 1: Exact match
            real_files[name_no_ext] = name_no_ext
            
            # Key 2: Normalized (hyphens to underscores, lower)
            norm_u = name_no_ext.replace("-", "_").lower()
            real_files[norm_u] = name_no_ext
            
            # Key 3: Normalized (underscores to hyphens, lower)
            norm_h = name_no_ext.replace("_", "-").lower()
            real_files[norm_h] = name_no_ext
            
            # Key 4: "clean title" (remove 001_, replace - with space) -> filename
            # e.g. "How AUTO.AE Works" -> "002_How-AUTO-AE-Works"
            clean_title = re.sub(r'^\d+[_-]', '', name_no_ext).replace('-', ' ').replace('_', ' ').lower()
            real_files[clean_title] = name_no_ext
            
            # Key 5: Exact lower
            real_files[name_no_ext.lower()] = name_no_ext

def resolve_filename(text):
    text = text.strip()
    # 1. Check if text is already a filename
    if text in valid_filenames:
        return text
    
    # 2. Check normalized map
    text_lower = text.lower()
    if text_lower in real_files:
        return real_files[text_lower]
        
    # 3. Check clean title stripping functionality
    # "Platform – How AUTO.AE Works" -> "How AUTO.AE Works"
    if "–" in text:
        suffix = text.split("–")[-1].strip().lower()
        if suffix in real_files:
            return real_files[suffix]
            
    # 4. Check fuzzy clean
    clean_text = re.sub(r'[^a-zA-Z0-9\s]', '', text).lower()
    # "how autoae works"
    # This might be expensive/risky to loop all, stick to map lookups
    
    return None

# Match [[...]]
# Non-greedy match, but tricky if multiple on one line. 
# best to use capturing group.
wiki_regex = re.compile(r'\[\[(.*?)\]\]')

count = 0

print("Fixing ALL links...")

for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            file_path = os.path.join(root, file)
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            def fix_link_match(m):
                inner = m.group(1)
                
                if "|" in inner:
                    # Case A: [[Text|Target]]
                    text, target = inner.split("|", 1)
                    
                    if target.startswith("#"): return m.group(0) # Anchor
                    
                    # Flatten target
                    flat_target = os.path.basename(target)
                    
                    # Resolve to correct filename
                    resolved = resolve_filename(flat_target)
                    if resolved:
                        return f"[[{text}|{resolved}]]"
                    
                    # If assume flat_target is right (just typo), stick with flat
                    return f"[[{text}|{flat_target}]]"
                else:
                    # Case B: [[TextOnly]]
                    text = inner
                    # Try to resolve text to a filename
                    resolved = resolve_filename(text)
                    if resolved:
                        return f"[[{text}|{resolved}]]"
                    
                    # If we can't resolve, leave it (might be a red link but we can't guess)
                    # OR check if text itself is a filename?
                    return m.group(0)

            new_content = wiki_regex.sub(fix_link_match, content)
            
            if new_content != content:
                with open(file_path, 'w', encoding='utf-8') as f_out:
                    f_out.write(new_content)
                count += 1
                # print(f"Fixed {file}")

print(f"Done. Fixed {count} files.")
