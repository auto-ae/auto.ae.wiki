import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# Regex to find Markdown links: [Text](Url)
LINK_PATTERN = re.compile(r"\[([^\]]+)\]\([^\)]+\)")

def clean_text(text):
    # Removes markdown links, keeping only the text
    # "[Showrooms](...)" -> "Showrooms"
    return LINK_PATTERN.sub(r"\1", text)

def process_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        
        original_content = content
        
        # 1. Fix Image Alt Text
        # We look for ![...] that contains a nested link
        # This is hard with simple regex because nested brackets.
        # But we know the inner link looks like [Text](Url).
        # And the outer image looks like ![ ... [Text](Url) ... ](...)
        
        # Heuristic: Find any `![` followed by content that includes `](` before the closing `]`.
        # Actually, let's just find ALL images and clean their alt text.
        # Regex: `!\[(.*?)\]\((.*?)\)`
        # Note: This regex might fail on nested brackets if we are not careful.
        # But standard markdown images usually don't have nested brackets unless they are links.
        # The corruption created `![... [Showrooms](url) ...](image_url)`.
        # This means the string `](` appears TWICE.
        # `[Showrooms](url)` -> `](url)`
        # `](image_url)` -> `](image_url)`
        
        # Simple Replacer function for images
        def image_cleaner(match):
            alt = match.group(1)
            url = match.group(2)
            
            # Check if alt has a link pattern
            if "][" in alt or "](" in alt:
                clean_alt = clean_text(alt)
                return f"![{clean_alt}]({url})"
            return match.group(0)

        # We use a non-greedy match for the Alt Text, but we need to handle the nested `]`.
        # Standard `.*?` stops at the first `]`.
        # If we have `![Prefix [Link](Url) Suffix](ImgUrl)`, the regex `!\[(.*?)\]` will match `![Prefix [Link](Url)`.
        # Then `\((.*?)\)` tries to match `Suffix](ImgUrl)`.
        # This format is broken markdown, but python regex might match it weirdly.
        
        # Let's try to match the BROKEN pattern specifically.
        # Broken: `![Pre [Text](Url) Post](ImgUrl)`
        # We can search for `!\[([^\]]*\[[^\]]*\][^\]]*)\]\((.*?)\)` ?
        # Or just iterate through the file and look for `![` and try to reconstruct.
        
        # Simpler approach:
        # The user's screenshot suggests the browser/renderer broke.
        # In the file, it looks like `![...[...](...)...](...)`.
        # Let's use a regex that expects the nested link structure.
        # Pattern: `!\[(.*?)\[(.*?)\]\((.*?)\)(.*?)\]\((.*?)\)`
        # Group 1: Pre
        # Group 2: Text
        # Group 3: Url (inner)
        # Group 4: Post
        # Group 5: Url (outer)
        
        # Fix corruption type 1: Nested Link in Alt
        content = re.sub(
            r"!\[(.*?)\[(.*?)\]\((.*?)\)(.*?)\]\((.*?)\)", 
            r"![\1\2\4](\5)", 
            content
        )
        
        # 2. Fix Figure Captions
        # Look for `<em>Figure \d+: ... [Text](Url) ...</em>`
        # We want to remove the link from the caption too for cleanliness.
        
        def caption_cleaner(match):
            return clean_text(match.group(0))
            
        content = re.sub(r"<em>Figure \d+:.*?</em>", caption_cleaner, content)

        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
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
