import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

def repair_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        
        original_content = content
        
        # 1. Fix collapsed tables
        # Pattern: "|...||...|" -> "|...|\n|...|"
        # We look for "||" inside table context.
        # Simplest fix: replace "||" with "|\n|" globally?
        # Markdown tables shouldn't have double pipes unless empty cell? Empty cell is usually "| |".
        # Let's be safer: replace "|| :" with "|\n| :" (header separator)
        # And "|| **" with "|\n| **" (row start)
        # And "| ||" with "|\n||" ? No.
        
        # The specific artifact is "Definition || :---" and " :--- || **" and "Desc || **"
        
        # Replace header split
        content = content.replace("|| :---", "|\n| :---")
        
        # Replace row splits
        content = content.replace("|| **", "|\n| **")
        
        # 2. Fix merged links/headers
        # Pattern: "...](...)## Related" -> "...](...)\n\n## Related"
        # Look for "##" that is NOT at start of line
        # Regex: `(?<!\n)##` means "##" not preceded by newline.
        # We want to replace it with `\n\n##`
        
        def header_replacer(match):
            return "\n\n" + match.group(0)
            
        content = re.sub(r"(?<!\n)## ", header_replacer, content)
        
        # 3. Fix merged list items
        # Pattern: "...](...)- [" -> "...](...)\n- ["
        content = re.sub(r"(?<!\n)- \[", "\n- [", content)

        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Repaired {os.path.basename(filepath)}")
        
    except Exception as e:
        print(f"Error repairing {filepath}: {e}")

def main():
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith(".md"):
                repair_file(os.path.join(root, file))

if __name__ == "__main__":
    main()
