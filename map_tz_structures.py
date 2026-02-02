import os
import re
import json

TZ_PATH = r"c:/Users/craft/OneDrive/Рабочий стол/TZ50K/50kWiki.txt"
WIKI_PATH = r"c:/Users/craft/OneDrive/Рабочий стол/TZ50K/wiki_content"

def parse_tz_strict(tz_path):
    targets = {}
    with open(tz_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Extract lines 154 to 269 approx (based on previous view)
    # Or just look for the list section
    in_list = False
    for line in lines:
        if "Список из 100 тем" in line:
            in_list = True
            continue
        if "Критерии приёмки" in line:
            break
            
        if in_list:
            # Match " 1. Title" or "100. Title"
            match = re.search(r"^\s*(\d+)\.\s+(.+)$", line)
            if match:
                num = int(match.group(1))
                title = match.group(2).strip()
                targets[num] = title
    return targets

def get_current_files(wiki_path):
    current = {}
    for root, dirs, files in os.walk(wiki_path):
        for file in files:
            if file.endswith(".md"):
                # Match "001-Title.md"
                match = re.match(r"^(\d{3})-(.+)\.md$", file)
                if match:
                    num = int(match.group(1))
                    path = os.path.join(root, file)
                    current[num] = path
    return current

def generate_plan():
    targets = parse_tz_strict(TZ_PATH)
    current = get_current_files(WIKI_PATH)
    
    plan = {
        "renames": [],
        "missing": [],
        "unknown_files": []
    }
    
    # Check 1 to 100
    for i in range(1, 101):
        if i not in targets:
            print(f"Error: TZ item {i} not found in parsing!")
            continue
            
        target_title = targets[i]
        target_slug = target_title.replace(" ",("-")).replace("/", "-").replace(":", "").replace("?", "").replace("&", "and")
        target_filename = f"{i:03d}-{target_slug}.md"
        
        if i in current:
            curr_path = current[i]
            curr_dir = os.path.dirname(curr_path)
            curr_filename = os.path.basename(curr_path)
            
            # Check if name needs changing
            # We enforce the TZ Title exactly
            if curr_filename != target_filename:
                new_path = os.path.join(curr_dir, target_filename)
                plan["renames"].append({
                    "id": i,
                    "old_path": curr_path,
                    "new_path": new_path,
                    "old_name": curr_filename,
                    "new_name": target_filename,
                    "tz_title": target_title
                })
        else:
            plan["missing"].append({
                "id": i,
                "title": target_title
            })
            
    print(json.dumps(plan, indent=2))

if __name__ == "__main__":
    generate_plan()
