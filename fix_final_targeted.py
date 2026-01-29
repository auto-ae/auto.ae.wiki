import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# Map "Clean Title" (e.g. "How AUTO.AE Works") -> "Actual Filename" (e.g. "002_How-AUTO-AE-Works")
title_to_file = {}

print("Indexing files...")
for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            filename_no_ext = file[:-3]
            
            # Logic: Remove "002_" or "002-" prefix
            # Replace "-" and "_" with spaces? Or just keep as is?
            # "How-AUTO-AE-Works" -> "How AUTO.AE Works"
            
            # 1. Strip digital prefix
            clean_name = re.sub(r'^\d+[_-]', '', filename_no_ext)
            
            # 2. Replace hyphens with spaces (assuming title matches filename words)
            # "How-AUTO-AE-Works" -> "How AUTO AE Works" (Close enough?)
            # But the user has "How AUTO.AE Works".
            # The file is "002_How-AUTO-AE-Works".
            # If we replace - with space: "How AUTO AE Works".
            # User text: "How AUTO.AE Works".
            # This is hard to match exactly without fuzzy search.
            
            # BETTER APPROACH:
            # Map "How-AUTO-AE-Works" (normalized) -> filename
            # Map "How AUTO.AE Works" (normalized) -> filename
            
            norm_f = clean_name.replace("-", "").replace("_", "").replace(" ", "").replace(".", "").lower()
            title_to_file[norm_f] = filename_no_ext
            
            # Also just map the stripped version
            title_to_file[clean_name] = filename_no_ext

print("Fixing links pattern: [[Category – Title]]")

wiki_regex = re.compile(r'\[\[(.*?)\]\]')
count = 0

for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            file_path = os.path.join(root, file)
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            def replacer(m):
                text = m.group(1)
                
                # Check if it's already pipe-linked
                if "|" in text:
                    return m.group(0)
                
                # It is [[TextOnly]]
                # Check for "Category – Title" format (En-dash)
                if "–" in text:
                    parts = text.split("–")
                    title_part = parts[-1].strip()
                elif "-" in text and " " in text: # Maybe hyphen used as dash?
                    parts = text.split("-")
                    title_part = parts[-1].strip()
                else:
                    title_part = text.strip()
                
                # Try to fuzzy match `title_part` to our file map
                norm_t = title_part.replace("-", "").replace("_", "").replace(" ", "").replace(".", "").lower()
                
                if norm_t in title_to_file:
                    target_file = title_to_file[norm_t]
                    # Make it [[Text|Target]]
                    return f"[[{text}|{target_file}]]"
                
                # Warning: Couldn't resolve
                # print(f"Could not resolve: {text} (Norm: {norm_t})")
                return m.group(0)

            new_content = wiki_regex.sub(replacer, content)
            
            if new_content != content:
                with open(file_path, 'w', encoding='utf-8') as f_out:
                    f_out.write(new_content)
                count += 1
                print(f"Fixed {file}")

print(f"Done. Fixed {count} files.")
