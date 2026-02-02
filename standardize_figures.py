import os
import re

# Range of files to process (Renting, VIP, Showrooms)
TARGET_FILES_PREFIXES = []
for i in range(29, 55): 
    TARGET_FILES_PREFIXES.append(f"{i:03d}")

WIKI_DIR = r"c:/Users/craft/OneDrive/Рабочий стол/TZ50K/wiki_content"

def fix_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find the Visual Example section
    section_match = re.search(r'(## Visual example\n)(.*?)(\n## |$)', content, re.DOTALL)
    if not section_match:
        print(f"Skipping {os.path.basename(filepath)}: No visual section")
        return

    section_content = section_match.group(2)
    
    # Check if we have an image
    img_match = re.search(r'!\[(.*?)\]\((.*?)\)', section_content)
    if not img_match:
        print(f"Skipping {os.path.basename(filepath)}: No image in visual section")
        return

    alt_text = img_match.group(1)
    img_path = img_match.group(2)
    full_img_tag = img_match.group(0)

    # Check if already centered
    if '<div align="center">' in section_content:
        print(f"Skipping {os.path.basename(filepath)}: Already formatted")
        return

    # Create new block
    # Use Alt text as caption if it looks like a sentence, or default to "Visual Example"
    caption = alt_text if alt_text else "Visual Example"
    
    new_block = f"""
<div align="center">

![{alt_text}]({img_path})

<p><em>Figure 1: {caption}</em></p>

</div>
"""
    
    # Replace the bare image tag with the new block in the section content
    # We replace strictly the image tag part. 
    # But wait, there might be text before/after the image in the section that we want to preserve?
    # Usually in my previous edits, it was just "Text intro \n ![Img] \n".
    # I should replace the image line.
    
    new_section_content = section_content.replace(full_img_tag, new_block.strip())
    
    # Reassemble file
    new_content = content.replace(section_content, new_section_content)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print(f"Fixed {os.path.basename(filepath)}")

def main():
    print("Starting standardization...")
    for root, dirs, files in os.walk(WIKI_DIR):
        for file in files:
            if any(file.startswith(prefix) for prefix in TARGET_FILES_PREFIXES) and file.endswith(".md"):
                fix_file(os.path.join(root, file))
    print("Done.")

if __name__ == "__main__":
    main()
