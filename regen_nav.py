import os
import re

WIKI_PATH = r"c:/Users/craft/OneDrive/Рабочий стол/TZ50K/wiki_content"

SECTIONS = {
    "01_Platform": "Platform",
    "02_Buying": "Buying Cars",
    "03_Renting": "Renting Cars",
    "04_VIP": "VIP Plates",
    "05_Showrooms": "Showrooms",
    "06_Catalog": "Catalog",
    "07_Listings_Quality": "Listings Quality",
    "08_Safety": "Safety & Trust",
    "09_Guides": "Guides & Glossary"
}

def generate_navigation():
    # 1. Collect all files
    files_map = {}
    for root, dirs, files in os.walk(WIKI_PATH):
        folder = os.path.basename(root)
        if folder in SECTIONS:
            files_map[folder] = []
            for file in files:
                if file.endswith(".md"):
                    # 001-Title.md
                    files_map[folder].append(file)
            files_map[folder].sort()

    # 2. Generate Sidebar
    sidebar_lines = []
    sidebar_lines.append("# Navigation")
    sidebar_lines.append("")
    sidebar_lines.append("- [Home](Home)")
    sidebar_lines.append("")

    # 3. Generate Home Body
    home_lines = []
    home_lines.append("# Welcome to AUTO.AE Wiki")
    home_lines.append("")
    home_lines.append("The official documentation and guide for the AUTO.AE marketplace.")
    home_lines.append("")
    home_lines.append("## start Here")
    home_lines.append("- [[What is AUTO.AE|001-What-is-AUTO.AE]]")
    home_lines.append("- [[How AUTO.AE Works|002-How-AUTO.AE-Works]]")
    home_lines.append("- [[Common Scams|075-Common-Scams]]")
    home_lines.append("")
    home_lines.append("## Sections")
    home_lines.append("")

    for folder_key in sorted(SECTIONS.keys()):
        section_name = SECTIONS[folder_key]
        
        # Sidebar Entry
        sidebar_lines.append(f"### {section_name}")
        
        # Home Entry
        home_lines.append(f"### {section_name}")
        
        if folder_key in files_map:
            for filename in files_map[folder_key]:
                # 001-Title.md -> Title
                title = filename.replace(".md", "")
                parts = title.split("-", 1)
                clean_title = parts[1].replace("-", " ") if len(parts) > 1 else title
                
                # Link: [Title](filename-without-extension)
                link_name = filename.replace(".md", "")
                
                sidebar_lines.append(f"- [{clean_title}]({link_name})")
                home_lines.append(f"- [[{clean_title}|{link_name}]]")
        
        sidebar_lines.append("")
        home_lines.append("")

    # Write Sidebar
    with open(os.path.join(WIKI_PATH, "_Sidebar.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(sidebar_lines))

    # Write Home
    with open(os.path.join(WIKI_PATH, "Home.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(home_lines))

    print("Regenerated Home.md and _Sidebar.md")

if __name__ == "__main__":
    generate_navigation()
