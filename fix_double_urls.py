import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

REPLACEMENTS = [
    # Fix the double suffix issue
    ("https://auto.ae/showrooms/all/s/all/", "https://auto.ae/showrooms/all/"),
    ("https://auto.ae/showrooms/all/s/all", "https://auto.ae/showrooms/all/"),
    
    # Just in case of other weirdness
    ("https://auto.ae/showrooms/all//", "https://auto.ae/showrooms/all/"),
]

def process_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            
        original_content = content
        
        for old, new in REPLACEMENTS:
            if old in content:
                content = content.replace(old, new)
        
        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"cleaned: {os.path.basename(filepath)}")

    except Exception as e:
        print(f"Error processing {filepath}: {e}")

def main():
    print("Cleaning URLs...")
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith(".md"):
                process_file(os.path.join(root, file))

if __name__ == "__main__":
    main()
