import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

REPLACEMENTS = [
    # Triple car
    ("https://auto.ae/blog/car/car/car/", "https://auto.ae/blog/car/"),
    # Double car
    ("https://auto.ae/blog/car/car/", "https://auto.ae/blog/car/"),
    # Just in case
    ("https://auto.ae/blog/car/car", "https://auto.ae/blog/car/"),
]

def process_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            
        original_content = content
        
        for old, new in REPLACEMENTS:
            while old in content: # Use loop to catch multiple occurrences or recursive issues if simple replace misses
                content = content.replace(old, new)
        
        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"cleaned blog in: {os.path.basename(filepath)}")

    except Exception as e:
        print(f"Error processing {filepath}: {e}")

def main():
    print("Cleaning BLOG URLs...")
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith(".md"):
                process_file(os.path.join(root, file))

if __name__ == "__main__":
    main()
