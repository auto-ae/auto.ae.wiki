import os
import re

# Range of files to process
# Renting: 029-034
# VIP: 035-044
# Showrooms: 045-054
TARGET_FILES_PREFIXES = []
for i in range(29, 55): # 29 to 54 inclusive
    TARGET_FILES_PREFIXES.append(f"{i:03d}")

WIKI_DIR = r"c:/Users/craft/OneDrive/Рабочий стол/TZ50K/wiki_content"

def fix_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Regex to capture the Visual Example section
    # Matches ## Visual example ... until the next ## Header
    visual_pattern = re.compile(r'(## Visual example\n.*?)(?=\n## |$)', re.DOTALL)
    match = visual_pattern.search(content)

    if not match:
        print(f"Skipping {os.path.basename(filepath)}: No Visual example section found.")
        return

    visual_section = match.group(1)
    
    # Remove the section from its current place
    new_content = content.replace(visual_section, '', 1)

    # Clean up double empty lines potentially left behind
    new_content = re.sub(r'\n{3,}', '\n\n', new_content)

    # Find position to insert: After ## Step-by-step guide section
    # We look for the end of Step-by-step guide section, which is usually before ## Important tips or ## Common mistakes
    # Or just find "## Important tips" and insert before it
    
    insert_marker = "\n## Important tips"
    if insert_marker in new_content:
        new_content = new_content.replace(insert_marker, f"\n{visual_section.strip()}\n{insert_marker}")
        print(f"Fixed {os.path.basename(filepath)}")
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
    else:
        print(f"Warning {os.path.basename(filepath)}: Could not find insertion point '## Important tips'")

def main():
    print("Starting fix...")
    for root, dirs, files in os.walk(WIKI_DIR):
        for file in files:
            if any(file.startswith(prefix) for prefix in TARGET_FILES_PREFIXES) and file.endswith(".md"):
                fix_file(os.path.join(root, file))
    print("Done.")

if __name__ == "__main__":
    main()
