import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

def process_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Regex for standalone markdown images
        # We assume they are at the start of a line (ignoring whitespace)
        # Group 1: Alt text
        # Group 2: URL
        # We deliberately exclude lines starting with | (tables) or other special chars if possible.
        image_pattern = re.compile(r'^\s*!\[(.*?)\]\((.*?)\)\s*$', re.MULTILINE)
        
        if not image_pattern.search(content):
            return

        figures_count = 0
        
        def replacer(match):
            nonlocal figures_count
            figures_count += 1
            alt_text = match.group(1)
            url = match.group(2)
            
            # Construct replacement
            # Note: We keep the markdown image syntax to ensure compatibility, 
            # but wrap it in div for centering.
            # We add <br> and the caption.
            
            # If alt_text is empty, fallback to "Figure X".
            caption_text = alt_text if alt_text else "Image"
            
            return (
                f'\n<div align="center">\n\n'
                f'![{alt_text}]({url})\n\n'
                f'<p><em>Figure {figures_count}: {caption_text}</em></p>\n\n'
                f'</div>\n'
            )

        new_content = image_pattern.sub(replacer, content)
        
        if new_content != content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(new_content)
            print(f"Processed {os.path.basename(filepath)} with {figures_count} figures")

    except Exception as e:
        print(f"Error processing {filepath}: {e}")

def main():
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            # Skip Sidebar and Home as they might have layout images/icons effectively treated as UI elements
            if file.endswith(".md") and file not in ["_Sidebar.md", "Home.md", "template.md"]:
                process_file(os.path.join(root, file))

if __name__ == "__main__":
    main()
