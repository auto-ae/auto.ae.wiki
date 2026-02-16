import os
import re

def verify_image_paths(root_dir):
    # Pattern to capture the path inside ![...](path)
    image_pattern = re.compile(r'!\[.*?\]\((.*?)\)')
    
    errors = []
    scanned_count = 0
    
    print(f"Scanning directory: {os.path.abspath(root_dir)}")

    for dirpath, dirnames, filenames in os.walk(root_dir):
        # Skip .git or other hidden dirs if any
        if '.git' in dirpath:
            continue
            
        for filename in filenames:
            if filename.endswith(".md"):
                scanned_count += 1
                filepath = os.path.join(dirpath, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                        for i, line in enumerate(lines):
                            matches = image_pattern.findall(line)
                            for match in matches:
                                # Check for ../images/
                                if "../images/" in match:
                                    errors.append(f"ERROR: {filepath}:{i+1} uses '../images/': {match}")
                                # Check if it uses 'images/' (optional strict check, but user asked specifically to check vs ../images/)
                                # We can also check if it starts with 'images/' vs something else
                                elif not match.startswith("http") and "/images/" in match and not match.startswith("images/"):
                                     # E.g. "some/folder/images/" - might be okay, but user said "images/picture.png"
                                     # Let's stick to the user's explicit negative constraint "not ../images/"
                                     pass
                except Exception as e:
                    print(f"Could not read {filepath}: {e}")

    print(f"Scanned {scanned_count} markdown files.")
    
    if errors:
        print(f"Found {len(errors)} issues:")
        for e in errors:
            print(e)
    else:
        print("SUCCESS: All image paths are correct (no '../images/' found).")

if __name__ == "__main__":
    # Assumes script is run from inside wiki_content or we pass it
    verify_image_paths(".")
