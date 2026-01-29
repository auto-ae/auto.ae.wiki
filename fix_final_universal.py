import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# 1. Build Master Map: "Title" -> "Filename"
# e.g. "AUTO.AE Marketplace Overview" -> "003_Marketplace-Overview"
title_map = {}

print("Indexing filenames...")
for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            filename_no_ext = file[:-3]
            
            # Map exact filename (normalized)
            title_map[filename_no_ext.lower()] = filename_no_ext
            
            # Map "Clean Name" (remove 003_ and hyphens)
            # "003_Marketplace-Overview" -> "Marketplace Overview"
            clean_name = re.sub(r'^\d+[_-]', '', filename_no_ext).replace('-', ' ').replace('_', ' ')
            title_map[clean_name.lower()] = filename_no_ext
            
            # Map special cases found in audit
            # "How AUTO.AE Works" from "002_How-AUTO-AE-Works" (user's title has dots)
            # The clean_name logic above handles "How AUTO AE Works".
            # We need to handle "How AUTO.AE Works".
            # Let's map "how auto.ae works" -> "002..."
            
            # If the filename has "auto-ae", map "auto.ae" too
            if "auto-ae" in clean_name.lower():
                variant = clean_name.lower().replace("auto ae", "auto.ae")
                title_map[variant] = filename_no_ext
                
            # Manually fix observed specific titles if needed
            if "marketplace overview" in clean_name.lower():
                title_map["auto.ae marketplace overview"] = filename_no_ext
            
            if "writing listing titles" in clean_name.lower():
                 title_map["writing listing titles"] = filename_no_ext 
            
            # Explicit manual map for 067 if needed (though clean name might catch it?)
            if "writing a selling description" in clean_name.lower():
                 title_map["writing listing titles"] = filename_no_ext

print(f"Indexed {len(title_map)} title variations.")

# 2. Fix Links
link_regex = re.compile(r'\[\[(.*?)\]\]')

count = 0

for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            file_path = os.path.join(root, file)
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            def replacer(m):
                text = m.group(1)
                
                # If already piped [[Text|Target]]
                if "|" in text:
                    display, target = text.split("|", 1)
                    # Verify target is a filename, if not, try to resolve it
                    if target not in title_map.values():
                         # Treat target as a potential title?
                         target_clean = re.sub(r'^\d+[_-]', '', target).replace('-', ' ').lower()
                         if target.lower() in title_map:
                             return f"[[{display}|{title_map[target.lower()]}]]"
                         if target_clean in title_map:
                             return f"[[{display}|{title_map[target_clean]}]]"
                    return m.group(0)
                
                # It is [[TextOnly]]
                # Resolve Text to Filename
                
                # 1. Strip Category Prefix "Platform – " or "Listing – "
                clean_text = text
                if "–" in text:
                    clean_text = text.split("–")[-1].strip()
                elif "-" in text and " " in text: # Hyphen as dash
                    # careful not to split "Auto-AE"
                    # Only split if surrounded by spaces? " - "
                    if " - " in text:
                        clean_text = text.split(" - ")[-1].strip()
                
                clean_text_lower = clean_text.lower()
                
                # 2. Try to find in map
                if clean_text_lower in title_map:
                    filename = title_map[clean_text_lower]
                    return f"[[{text}|{filename}]]"
                
                # 3. Fuzzy match?
                # "Writing Listing Titles" -> match "Writing a Selling Description"?
                # Maybe too risky.
                
                return m.group(0)

            new_content = link_regex.sub(replacer, content)
            
            if new_content != content:
                with open(file_path, 'w', encoding='utf-8') as f_out:
                    f_out.write(new_content)
                count += 1
                print(f"Fixed {file}")

print(f"Done. Fixed {count} files.")
