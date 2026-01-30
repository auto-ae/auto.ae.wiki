import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# Define replacements (Old -> New)
# Order matters! More specific first.
REPLACEMENTS = [
    # Fix broken nested syntax first if possible, though regex might be better for that.
    # We will do simple string replacements for the requested URLs.
    
    # Showrooms
    ("https://auto.ae/showroom/", "https://auto.ae/showrooms/all/"),
    ("https://auto.ae/showroom", "https://auto.ae/showrooms/all/"), # Catch without slash if strictly that
    
    # Blog
    ("https://auto.ae/blog/car/", "https://auto.ae/blog/car/"), # specific one, leave as is
    ("https://auto.ae/blog/", "https://auto.ae/blog/car/"),      # General /blog/ -> /blog/car/
    ("https://auto.ae/blog", "https://auto.ae/blog/car/"),       # General /blog -> /blog/car/
    
    # Clean up potentially double slashes from naive replaces (optional, but good practice)
    ("https://auto.ae/showrooms/all//", "https://auto.ae/showrooms/all/"),
    ("https://auto.ae/blog/car//", "https://auto.ae/blog/car/"),

    # Fix nested bracket mess specifically for the grep result seen: 
    # [Showrooms](https://auto.ae/[showrooms](https://auto.ae/showroom/)/)
    # This is a bit complex for simple replace. Let's use regex for cleaning nested links.
]

def clean_nested_links(content):
    # Fix: [Showrooms](https://auto.ae/[showrooms](https://auto.ae/showroom/)/)
    # The inner link seems to be: [showrooms](https://auto.ae/showroom/)
    # We want: [Showrooms](https://auto.ae/showrooms/all/)
    
    # Regex for explicitly broken "https://auto.ae/[...](...)" pattern
    # It looks like: https://auto.ae/[text](url)/
    
    # Pattern to find: https://auto.ae/[words](url)
    # We want to keep just the URL part if it helps, or reconstruction.
    
    # Actually, scanning the grep output:
    # [Find Near Me](https://auto.ae/[showrooms](https://auto.ae/showroom/)/)
    # This effectively evaluates to a link pointing to "https://auto.ae/" followed by a markdown link text. This is broken markdown.
    
    # Let's try to strip the markdown syntax from within the URL parenthesis text.
    # Finds "https://... [...](inner_url) ..." and replaces with "inner_url"
    
    # A robust way: Remove all `[` and `]` and `(inner_url)` from the path if it looks like a markdown thing inside a URL?
    # Simpler: Just searching for the specific broken string seen in greps.
    
    content = content.replace("(https://auto.ae/[showrooms](https://auto.ae/showroom/)/)", "(https://auto.ae/showrooms/all/)")
    content = content.replace("(https://auto.ae/[showrooms](https://auto.ae/showroom/))", "(https://auto.ae/showrooms/all/)")
    content = content.replace("(https://auto.ae/[catalog](https://auto.ae/catalog/)/)", "(https://auto.ae/catalog/)")
    content = content.replace("(https://auto.ae/[catalog](https://auto.ae/catalog/))", "(https://auto.ae/catalog/)")
    
    return content

def process_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        
        original_content = content
        
        # 1. Clean nested junk first
        content = clean_nested_links(content)
        
        # 2. Apply URL replacements
        for old, new in REPLACEMENTS:
            if old in content:
                content = content.replace(old, new)
                
        # 3. Specific check for /sale/car/all/ consistency if needed
        # User said: https://auto.ae/sale/car/all/ is correct.
        # If we have https://auto.ae/sale/car/ (without all), maybe update?
        # User didn't explicitly say /sale/car/ is wrong, but /sale/car/all/ is "correct".
        # Let's be safe and only touch what was explicitly wrong or broken.
        
        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Updated: {os.path.basename(filepath)}")

    except Exception as e:
        print(f"Error processing {filepath}: {e}")

def main():
    print("Fixing URLs...")
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith(".md"):
                process_file(os.path.join(root, file))

if __name__ == "__main__":
    main()
