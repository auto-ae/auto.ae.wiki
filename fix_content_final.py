import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# 1. Build File Map (Clean Title -> Filename)
file_map = {}
valid_filenames = set()

print("Building file map...")
sorted_files = []
for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md") and file not in ["Home.md", "_Sidebar.md", "fix_links.py", "convert_to_wiki.py", "fix_anchors.py"]:
            filename_no_ext = file[:-3]
            valid_filenames.add(filename_no_ext)
            
            # Key: "001-What-is-AUTO-AE" -> "what is auto ae"
            # Key: "What is AUTO AE"
            # Key: "Platform – How AUTO.AE Works" (Extract "How AUTO.AE Works")
            
            # Simple normalization
            clean_name = re.sub(r'^\d+-', '', filename_no_ext).replace('-', ' ').lower()
            file_map[clean_name] = filename_no_ext
            
            # Also map exact filename parts
            file_map[filename_no_ext.lower()] = filename_no_ext
            
            sorted_files.append(filename_no_ext)

sorted_files.sort()

# Helper to resolve link text to filename
def resolve_link(text_content):
    # text_content could be "Platform – How AUTO.AE Works" or "008-Website..."
    text_lower = text_content.lower().strip()
    
    # 1. Check exact match
    if text_content in valid_filenames:
        return text_content
        
    # 2. Check simple map
    if text_lower in file_map:
        return file_map[text_lower]
        
    # 3. Fuzzy suffix match (e.g. "Platform – Website vs Mobile App")
    # Clean the text: remove category prefix if present?
    # e.g. "Buying – Car Listing Page"
    if "–" in text_content:
        parts = text_content.split("–")
        suffix = parts[-1].strip().lower()
        if suffix in file_map:
            return file_map[suffix]
            
    # 4. Check against clean names
    # remove special chars
    clean_text = re.sub(r'[^a-zA-Z0-9\s]', '', text_content).lower()
    # Try finding this in file_map keys
    for key, val in file_map.items():
        if key in clean_text or clean_text in key:
            # Dangerous, but better than nothing?
            # Let's stick to suffix match mostly
            pass
            
    return None

# Regexes
header_regex = re.compile(r'^(##+)\s+([^a-zA-Z0-9\s(]+)\s*(.*)') # Matches ## 🎯 Title
toc_next_step_regex = re.compile(r'-\s*\[Next step\]\(#next-step\)')
wiki_link_regex = re.compile(r'\[\[(.*?)\]\]')

count = 0

print("Processing files...")
for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            file_path = os.path.join(root, file)
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            new_lines = []
            next_page_filename = None
            
            # First pass: Identify the "Next step" link at the bottom
            # It's usually under "## Next step" (or cleaned version)
            # Find the link inside [[...]] or [...]
            
            # We can also just find *any* link in the file and resolve it to be sure
            
            for line in lines:
                # 1. Strip Emojis from Headers
                # ## 🎯 Overview -> ## Overview
                # Check if line is header
                if line.strip().startswith("#"):
                    # Use simple regex: remove non-alphanumeric at start of title
                    # ## ➡ Next step -> ## Next step
                    match = header_regex.match(line)
                    if match:
                        level = match.group(1)
                        # emoji = match.group(2)
                        title = match.group(3)
                        line = f"{level} {title}\n"
                
                # 2. Fix Wiki Links: [[Text]] -> [[Text|Filename]]
                # Also capture if this is the "Next step" section link
                def link_replacer(m):
                    content = m.group(1)
                    if "|" in content:
                        text, target = content.split("|", 1)
                        # Verify target
                        if target not in valid_filenames:
                            resolved = resolve_link(target) # maybe target is a text title?
                            if resolved:
                                return f"[[{text}|{resolved}]]"
                            resolved_text = resolve_link(text)
                            if resolved_text:
                                return f"[[{text}|{resolved_text}]]"
                        return m.group(0) # Already correct or unresolvable
                    else:
                        # [[Text Only]]
                        resolved = resolve_link(content)
                        if resolved:
                            return f"[[{content}|{resolved}]]"
                        return m.group(0)

                # Only apply to line if it has [[
                if "[[" in line:
                    line = wiki_link_regex.sub(link_replacer, line)
                    
                    # Capture next page link if we are near end of file?
                    # Or just find the last Wiki link in the file?
                    # The "Next step" link is usually the last one.
                    links_in_line = re.findall(r'\[\[.*?\|(.*?)\]\]', line)
                    if links_in_line:
                        next_page_filename = links_in_line[-1]
                
                new_lines.append(line)
            
            # 3. Update TOC "Next step" to link to next_page_filename
            # We need to do this AFTER processing lines, or in a second pass?
            # We can do it in the loop if we knew the next page. 
            # But the next page link is at the bottom.
            
            # Let's verify next_page_filename
            # If we didn't find one, maybe rely on sorted_files list?
            # 001 -> 002
            current_filename_no_ext = file[:-3]
            if current_filename_no_ext in sorted_files:
                idx = sorted_files.index(current_filename_no_ext)
                if idx + 1 < len(sorted_files):
                    next_page_filename = sorted_files[idx+1]
            
            # Second pass on lines to fix TOC
            final_lines = []
            for line in new_lines:
                if next_page_filename and "Next step" in line and "(#next-step)" in line:
                    # Replace [Next step](#next-step) with [[Next step|filename]]
                    line = line.replace("[Next step](#next-step)", f"[[Next step|{next_page_filename}]]")
                final_lines.append(line)
            
            if final_lines != lines:
                with open(file_path, 'w', encoding='utf-8') as f_out:
                    f_out.writelines(final_lines)
                count += 1
                print(f"Fixed {file}")

print(f"Done. Fixed {count} files.")
