import os
import re
import json
import difflib

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"
SITE_MAP_FILE = "site_map.json"
OUTPUT_FILE = "verification_report.md"

def load_site_map():
    with open(SITE_MAP_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def get_all_ui_elements(site_data):
    # Flatten all text from buttons, links, headers into one set for easy checking
    elements = set()
    for page, data in site_data.items():
        elements.update(data.get("buttons", []))
        elements.update(data.get("links", []))
        elements.update(data.get("headers", []))
        elements.update(data.get("inputs", []))
    return elements

def extract_instruction_terms(text):
    # Look for bold text which usually indicates UI elements like **Buy a Car**
    return re.findall(r'\*\*(.*?)\*\*', text)

def verify_steps(site_map):
    ui_elements = get_all_ui_elements(site_map)
    # Lowercase for case-insensitive matching
    ui_elements_lower = {e.lower(): e for e in ui_elements}
    
    report = "# Wikipedia Instruction Verification Report\n\n"
    report += "Auto-generated report comparing specific wiki instructions against scraped website data.\n\n"
    
    issues_found = 0
    
    for root, dirs, files in os.walk(ROOT_DIR):
        sorted_files = sorted([f for f in files if f.endswith(".md")])
        for file in sorted_files:
            filepath = os.path.join(root, file)
            with open(filepath, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Extract step-by-step section
            match = re.search(r'## Step-by-step guide\s*(.*?)\s*(?=## |\Z)', content, re.DOTALL)
            if match:
                steps_text = match.group(1).strip()
                terms = extract_instruction_terms(steps_text)
                
                file_issues = []
                
                for term in terms:
                    # Ignore common non-UI bold terms (e.g., "Note", "start", numbers)
                    if term.lower() in ['note', 'start', 'end', 'important']:
                        continue
                    if len(term) < 2: 
                        continue
                        
                    # 1. Exact match check
                    if term in ui_elements:
                        continue
                        
                    # 2. Case-insensitive match
                    if term.lower() in ui_elements_lower:
                        continue
                        
                    # 3. Fuzzy match (allow slight variations like "Filters" vs "All filters")
                    # We check if the term is a substring of any UI element or vice versa
                    found_sub = False
                    for ui_el in ui_elements_lower:
                        if term.lower() in ui_el or ui_el in term.lower():
                            found_sub = True
                            break
                    if found_sub:
                        continue
                        
                    # If we get here, the term might be wrong
                    file_issues.append(f"- Instruction mentions **'{term}'**, but this element was not found on the Home/Search pages.")

                if file_issues:
                    report += f"### 📄 {file}\n"
                    for issue in file_issues:
                        report += f"{issue}\n"
                    report += "\n"
                    issues_found += 1
            
    if issues_found == 0:
        report += "✅ No major instruction mismatches found.\n"
    else:
        report += f"\nFound issues in {issues_found} files.\n"
        
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(report)
        
    print(f"Verification complete. Report saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    data = load_site_map()
    verify_steps(data)
