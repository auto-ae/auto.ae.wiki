import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# 1. Index all real files (name -> path relative to root? No, just name for Wiki links)
# Wiki links in GitHub are usually flattened?
# Actually, if we use [[Filename]], GitHub finds it even in subfolders?
# If not, we should use relative paths?
# User's Home.md used "01_Platform/001..." and it worked.
# But internal links [[002-How...]] are failing?
# If the file is in a subdir, [[Filename]] *should* work on refined GitHub Wikis, but let's be safe.
# If we use [[Text|Path/To/File]], it is safest.

# Let's map "filename_no_ext" -> "Relative/Path/To/Filename" (NO extension)
real_file_map = {}
filename_map = {} # just filename -> relpath

print("Indexing real files...")
for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md") and not file.startswith("."):
            path_rel = os.path.relpath(os.path.join(root, file), ROOT_DIR).replace("\\", "/")
            path_no_ext = path_rel[:-3]  # "01_Platform/001_What-is..."
            
            filename_no_ext = file[:-3] # "001_What-is..."
            
            real_file_map[filename_no_ext] = path_no_ext
            filename_map[filename_no_ext] = filename_no_ext # Map self
            
            # Also map normalized versions to find fuzzy matches
            # e.g. "004_Supported..." (wrong) -> "004-Supported..." (right)
            norm = filename_no_ext.replace("_", "-").replace(" ", "-").lower()
            filename_map[norm] = filename_no_ext

print(f"Indexed {len(real_file_map)} markdowns.")

# Regexes
# 1. Image: ![[Alt|File]]  (Obsidian style we accidentally created?)
obsidian_image_regex = re.compile(r'!\[\[(.*?)\|(.*?)\]\]')

# 2. Wiki Link: [[Text|Target]]
wiki_link_regex = re.compile(r'\[\[(.*?)\|(.*?)\]\]')

count_fixed = 0

print("Fixing files...")
for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            file_path = os.path.join(root, file)
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original_content = content
            
            # --- FIX IMAGES ---
            # ![[Alt|File.png]] -> ![Alt](images/File.png)
            def fix_image(m):
                alt = m.group(1)
                img_file = m.group(2)
                # Ensure img_file is just filename
                img_file = os.path.basename(img_file)
                return f"![{alt}](images/{img_file})"
            
            content = obsidian_image_regex.sub(fix_image, content)
            
            # --- FIX LINKS ---
            # [[Text|Target]] -> [[Text|CorrectTarget]]
            # If Target contains "/", assume it's a path.
            # If Target is just filename, verify it.
            
            def fix_link(m):
                text = m.group(1)
                target = m.group(2)
                
                # If target starts with #, it's an anchor (local), ignore (we fixed these before to standard markdown, but if any remain as [[|#]], we should fix to standard)
                if target.startswith("#"):
                    return f"[{text}]({target})"
                
                # Check directly
                base_target = os.path.basename(target)
                
                # Try to fuzzy match base_target in our map
                norm_target = base_target.replace("_", "-").replace(" ", "-").lower()
                
                if norm_target in filename_map:
                    real_name = filename_map[norm_target]
                    # We have the real filename: e.g. "004-Supported-Countries"
                    # We also have the full path: "01_Platform/004-Supported-Countries"
                    
                    # Should we use Full Path or just Filename?
                    # The user's sidebar uses Full Path: "01_Platform/..."
                    # So let's use the Full Relative Path from real_file_map
                    if real_name in real_file_map:
                        full_path = real_file_map[real_name]
                        return f"[[{text}|{full_path}]]"
                
                # If still here, maybe it matches one of the values (already a path?)
                # If we cannot resolve, return original
                return m.group(0)

            content = wiki_link_regex.sub(fix_link, content)
            
            if content != original_content:
                with open(file_path, 'w', encoding='utf-8') as f_out:
                    f_out.write(content)
                count_fixed += 1
                print(f"Fixed {file}")

print(f"Done. Fixed {count_fixed} files.")
