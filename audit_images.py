import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

def check_images():
    print(f"{'FILE':<50} | {'IMAGE FILE':<40} | {'CAPTION / ALT'}")
    print("-" * 120)

    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith(".md"):
                filepath = os.path.join(root, file)
                rel_path = os.path.relpath(filepath, ROOT_DIR)
                
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()

                # Find standard markdown images ![Alt](Path)
                # We also want to capture the "Figure" caption if it exists immediately after
                
                # Regex for image: !\[(.*?)\]\((.*?)\)
                # Regex for caption: <p><em>Figure \d+:(.*?)</em></p>
                
                # We'll split by lines to associate captions roughly with previous images
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    img_match = re.search(r'!\[(.*?)\]\((.*?)\)', line)
                    if img_match:
                        alt_text = img_match.group(1)
                        img_path = img_match.group(2)
                        
                        # Look ahead a few lines for a caption
                        caption = "No Caption Found"
                        for j in range(1, 5): # check next 4 lines
                            if i + j < len(lines):
                                next_line = lines[i+j].strip()
                                cap_match = re.search(r'Figure \d+:(.*?)<', next_line) # Simple check for Figure text
                                if cap_match:
                                    caption = cap_match.group(1).strip()
                                    break
                                # If we hit another image or header, stop
                                if next_line.startswith('#') or next_line.startswith('!['):
                                    break
                        
                        # Clean up alt text if needed
                        display_text = caption if caption != "No Caption Found" else alt_text
                        
                        print(f"{os.path.basename(file)[:48]:<50} | {os.path.basename(img_path)[:38]:<40} | {display_text}")

if __name__ == "__main__":
    check_images()
