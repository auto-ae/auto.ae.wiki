import os
import re

WIKI_PATH = r"c:/Users/craft/OneDrive/Рабочий стол/TZ50K/wiki_content"

def get_h1(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.startswith("# "):
                return line.strip("# ").strip()
    return None

def audit_headers():
    mismatches = []
    
    for root, dirs, files in os.walk(WIKI_PATH):
        for file in files:
            if file.endswith(".md") and not file.startswith("_"):
                # Parse filename: 090-Electric-Cars-Basics.md -> Electric Cars Basics
                match = re.match(r"^\d{3}-(.+)\.md$", file)
                if match:
                    slug = match.group(1).replace("-", " ")
                    full_path = os.path.join(root, file)
                    h1 = get_h1(full_path)
                    
                    if not h1:
                        print(f"[NO HEADER] {file}")
                        continue
                        
                    # Remove "Guides - ", "Buying - " prefixes from H1 for comparison
                    clean_h1 = re.sub(r"^(Guides|Buying|Renting|VIP|Showrooms|Catalog|Listings Quality|Safety) – ", "", h1)
                    clean_h1 = clean_h1.replace(":", "")
                    
                    # Simple fuzzy check
                    if slug.lower() not in clean_h1.lower() and clean_h1.lower() not in slug.lower():
                        mismatches.append({
                            "file": file,
                            "slug": slug,
                            "h1": h1,
                            "path": full_path
                        })

    print(f"Found {len(mismatches)} potential content mismatches.")
    for m in mismatches:
        print(f"File: {m['file']}")
        print(f"  Exp: {m['slug']}")
        print(f"  Act: {m['h1']}")
        print("-" * 20)

if __name__ == "__main__":
    audit_headers()
