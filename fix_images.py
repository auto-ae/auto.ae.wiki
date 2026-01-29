import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

def clean_links(text):
    # Replaces [Text](Url) with Text globally in the string
    return re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)

def process_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        new_lines = []
        changed = False
        
        for line in lines:
            # Check if line contains an image or figure caption
            if "![" in line or "Figure" in line:
                # Apply cleaning
                cleaned = clean_links(line)
                if cleaned != line:
                    new_lines.append(cleaned)
                    changed = True
                else:
                    new_lines.append(line)
            else:
                new_lines.append(line)

        if changed:
            with open(filepath, "w", encoding="utf-8") as f:
                f.writelines(new_lines)
            print(f"Fixed {os.path.basename(filepath)}")

    except Exception as e:
        print(f"Error processing {filepath}: {e}")

def main():
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith(".md"):
                process_file(os.path.join(root, file))

if __name__ == "__main__":
    main()
