import os

root_dir = r"c:/Users/craft/OneDrive/Рабочий стол/TZ50K/wiki_content"

def check_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    has_link = "https://auto.ae" in content
    # Simple emoji check (checking for non-ascii characters usually catches emojis in this context, 
    # but a strict ranges check is better. For simplicity I'll assume that if we edited it, we put emojis in title)
    # Actually, let's just look for headers with emojis or high-byte chars
    has_emoji = any(ord(c) > 127 for c in content)
    
    return has_link, has_emoji

def scan_wiki():
    files = []
    # Collect all numeric files 001-100
    for subdir, dirs, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.endswith(".md") and filename[:3].isdigit():
                 files.append(os.path.join(subdir, filename))
    
    files.sort()
    
    missing_links = []
    missing_emojis = []
    
    for f in files:
        has_link, has_emoji = check_file(f)
        basename = os.path.basename(f)
        
        if not has_link:
            missing_links.append(basename)
        if not has_emoji:
            missing_emojis.append(basename)
            
    print("Files missing links to auto.ae:")
    for f in missing_links:
        print(f)
        
    print("\nFiles missing Emojis:")
    for f in missing_emojis:
        print(f)

scan_wiki()
