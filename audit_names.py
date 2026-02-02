import os
import re

TZ_PATH = r"c:/Users/craft/OneDrive/Рабочий стол/TZ50K/50kWiki.txt"
WIKI_PATH = r"c:/Users/craft/OneDrive/Рабочий стол/TZ50K/wiki_content"

def parse_tz(tz_path):
    expected_files = {}
    with open(tz_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    current_section = ""
    for line in lines:
        line = line.strip()
        # Look for numbered list: "1. What is AUTO.AE" or "100. Automotive Terms"
        match = re.match(r"^(\d+)\.\s+(.+)$", line)
        if match:
            num = int(match.group(1))
            name = match.group(2).strip()
            expected_files[num] = name
    return expected_files

def get_actual_files(wiki_path):
    actual_files = {}
    for root, dirs, files in os.walk(wiki_path):
        for file in files:
            if file.endswith(".md") and not file.startswith("_") and file != "Home.md":
                # Expecting format: 001-Title.md
                match = re.match(r"^(\d+)-(.+)\.md$", file)
                if match:
                    num = int(match.group(1))
                    name = match.group(2).replace("-", " ")
                    actual_files[num] = {"path": os.path.join(root, file), "name": name}
    return actual_files

def audit():
    expected = parse_tz(TZ_PATH)
    actual = get_actual_files(WIKI_PATH)
    
    print(f"Total Expected: {len(expected)}")
    print(f"Total Actual: {len(actual)}")
    
    errors = []
    
    # Check 1-100
    for i in range(1, 101):
        if i not in expected:
            print(f"WARNING: TZ missing item {i}??")
            continue
            
        exp_name = expected[i]
        
        if i not in actual:
            errors.append(f"[MISSING] {i:03d}: Expected '{exp_name}'")
        else:
            act = actual[i]
            # Normalize for comparison (ignore case, spaces)
            norm_exp = re.sub(r"[^a-zA-Z0-9]", "", exp_name).lower()
            norm_act = re.sub(r"[^a-zA-Z0-9]", "", act['name']).lower()
            
            if norm_exp != norm_act:
                # Check similarity
                errors.append(f"[MISMATCH] {i:03d}: \n   TZ: '{exp_name}'\n   Act: '{act['name']}'\n   Path: {act['path']}\n")
                
    with open("wiki_audit_report.txt", "w", encoding='utf-8') as f:
        for err in errors:
            f.write(err + "\n")
            print(err)

if __name__ == "__main__":
    audit()
