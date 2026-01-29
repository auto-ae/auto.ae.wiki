import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# Regex for a simple Markdown Link: [Text](Url)
# We exclude containing [ or ] to ensure it's innermost.
MD_LINK_REGEX = re.compile(r"\[([^\[\]]+)\]\([^\(\)]+\)")

# Regex for a simple Wiki Link: [[Label|Target]]
# Exclude [ or ] to ensure innermost.
WIKI_LINK_REGEX = re.compile(r"\[\[([^\[\]|]+)\|([^\[\]|]+)\]\]")

def simplify_content(content):
    # This function iteratively fixes nested artifacts.
    # It repeats until no more changes are made (handling multiple naming layers).
    
    max_loops = 10
    for _ in range(max_loops):
        original = content
        
        # 1. Fix Nested Wiki Links inside Wiki Links or Images
        # We search for [[Label|Target]] that appears to be nested.
        # How do we know it's nested?
        # A simple check: If we have `[[ Prefix [[Label|Target]] Suffix ]]`
        # OR `[[ Prefix [[Label|Target]] | ... ]]`
        
        # Heuristic: Find a Wiki Link. Check if it's "safe" or "nested".
        # Safe link should be at "Top Level".
        # We can detect nesting by looking at surrounding context? No, regex is stateless.
        
        # Better approach used in "Parse" logic:
        # Find ALL Wiki Links `[[L|T]]`.
        # For each match, check if it's enclosed in `[[...]]`.
        # This is expensive.
        
        # Let's try the "Innermost" replacement strategy.
        # We look for `[[L|T]]`.
        # We replace it with `L` IF it is immediately followed by `]]` or `-` or other text that implies it's part of a filename? 
        # OR checking if it's preceded by `[[` or `|` or `![`?
        
        # Let's match: `( \[\[ | \| | \!\[ | - ) \[\[  ([^|\]]+) \| ([^|\]]+) \]\]`
        # Capture the prefix char.
        # If prefix is `[[` or `|` or `![` or `-`, it's likely nested or corrupted filename.
        # (e.g. `006-[[..]]` contains `-`).
        
        def nested_wiki_replacer(match):
            prefix = match.group(1)
            label = match.group(2)
            target = match.group(3)
            # Return prefix + label (stripping the Wiki Link wrapper)
            return prefix + label

        # Regex: (prefix_char) [[ (label) | (target) ]]
        # We look for prefix chars: [ | -
        # And also `![` but regex char class can handle `[` `|` `-`.
        # `!\[` is `![`
        
        content = re.sub(
            r'([\[|\!-])\[\[([^\[\]|]+)\|([^\[\]|]+)\]\]',
            nested_wiki_replacer,
            content
        )
        
        # 2. Fix Nested Markdown Links inside Images or Wiki Links
        # Pattern: `( !\[ | \[\[ | \| ) ... [Text](Url)`
        # If we see `[Text](Url)` preceded by `![` (start of img) or `|` (target of wiki) or `[[` (label of wiki)?
        # Let's just fix `[Text](Url)` if it is contained in...
        
        # Actually, standard MD links `[T](U)` are valid text.
        # We only want to strip them if they are inside `![...]` (Alt) or `[[...]]` (Wiki).
        
        # Let's use the regex: `!\[ (.*?) \[[^\]]+\]\([^\)]+\) (.*?) \]` -> Fix.
        # This fixes Image Alt.
        
        def md_link_stripper(match):
            # match.group(0) is [Text](Url)
            return match.group(1) # Return Text group from regex
            
        # Global replace of [T](U) -> T 
        # ONLY if we match the Image Context `![ ... ]`
        # Regex: `!\[([^\]]*?)\[([^\]]+)\]\(([^\)]+)\)([^\]]*?)\]`
        # Groups: 1=Pre, 2=Text, 3=Url, 4=Post
        # Replace with `![\1\2\4]`
        
        content = re.sub(
            r'!\[([^\]]*?)\[([^\]]+)\]\(([^\)]+)\)([^\]]*?)\]',
            r'![\1\2\4]',
            content
        )
        
        # 3. Fix Link in Wiki Label/Target
        # `[[ ... [T](U) ... ]]` -> `[[ ... T ... ]]`
        # Regex: `\[\[([^\]]*?)\[([^\]]+)\]\(([^\)]+)\)([^\]]*?)\]\]`
        # Replace with `[[\1\2\4]]`
        content = re.sub(
            r'\[\[([^\]]*?)\[([^\]]+)\]\(([^\)]+)\)([^\]]*?)\]\]',
            r'[[\1\2\4]]',
            content
        )
        
        if content == original:
            break
            
    return content

def process_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        
        fixed_content = simplify_content(content)
        
        if fixed_content != content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(fixed_content)
            print(f"Fixed {os.path.basename(filepath)}")

    except Exception as e:
        print(f"Error fixing {filepath}: {e}")

def main():
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith(".md"):
                process_file(os.path.join(root, file))

if __name__ == "__main__":
    main()
