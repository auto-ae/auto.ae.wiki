import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

def fix_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            
        # Problem: [[Text [Link](Url) Text|Target]] or [[Text|Target [Link](Url)]]
        # We want to remove the [Link](Url) wrapper inside [[...]] but keep text?
        # Or remove the Markdown link entirely and keep just the Text?
        # Example: [[055-[Catalog](...)-Overview]] -> [[055-Catalog-Overview]] ??
        # Wait, the example in Step 2034 was: `[[Overview|055-[Catalog](https://auto.ae/catalog/)-Overview]]`
        # The target filename got nuked! `055-Catalog-Overview` became `055-[Catalog](...)-Overview`.
        # This breaks the link target.
        # We must strip `[` `](url)` from the Target part of wiki link.
        
        # Regex for Wiki link: `\[\[(.*?)\|(.*?)\]\]`
        # We need to process the 2nd group (Target).
        
        def link_cleaner(match):
            text = match.group(1)
            target = match.group(2)
            
            # Remove markdown links from target: [Text](Url) -> Text
            # Regex: `\[([^\]]+)\]\([^\)]+\)` -> `\1`
            target_clean = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", target)
            
            # Also clean text part if needed
            text_clean = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)
            
            return f"[[{text_clean}|{target_clean}]]"
            
        # Apply globally
        new_content = re.sub(r"\[\[(.*?)\|(.*?)\]\]", link_cleaner, content)
        
        # Also clean up Sidebar header links which might look like `## [Catalog](...)`
        # Actually that's fine if it's a Markdown link header.
        # But `[[Overview|055-[Catalog](...)-Overview]]` is definitely broken.
        
        if new_content != content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(new_content)
            print(f"Fixed {os.path.basename(filepath)}")
            
    except Exception as e:
        print(f"Error fixing {filepath}: {e}")

def main():
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith(".md"):
                fix_file(os.path.join(root, file))

if __name__ == "__main__":
    main()
