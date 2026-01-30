import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

def check_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Find the Step-by-step guide section
        match = re.search(r'## Step-by-step guide\s*(.*?)\s*##', content, re.DOTALL)
        if match:
            section_content = match.group(1).strip()
            # Check if it has list items or substantial content
            if not section_content or (len(section_content) < 10 and not "-" in section_content and not "1." in section_content):
                print(f"Empty or sparse section in: {os.path.basename(filepath)}")
                # print(f"Content found: '{section_content}'")
        else:
            # Maybe it's the last section?
            match_last = re.search(r'## Step-by-step guide\s*(.*)', content, re.DOTALL)
            if match_last:
                section_content = match_last.group(1).strip()
                if not section_content or len(section_content) < 10:
                     print(f"Empty (end of file) section in: {os.path.basename(filepath)}")

    except Exception as e:
        print(f"Error reading {filepath}: {e}")

def main():
    print("Scanning for empty 'Step-by-step guide' sections...")
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith(".md"):
                check_file(os.path.join(root, file))

if __name__ == "__main__":
    main()
