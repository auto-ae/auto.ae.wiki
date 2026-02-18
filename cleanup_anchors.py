"""
Remove all <a id="..."></a> anchor tags from every markdown file.
Also cleans up any resulting double --- or blank line artifacts.
"""
import os
import re

WIKI_DIR = os.path.dirname(os.path.abspath(__file__))

def clean_file(filepath):
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        content = f.read()
    
    original = content
    
    # Remove lines that are ONLY an <a id="..."></a> tag (with optional whitespace)
    content = re.sub(r'^[ \t]*<a id="[^"]*"></a>[ \t]*\r?\n', '', content, flags=re.MULTILINE)
    
    # Clean up triple+ blank lines left behind → double blank line
    content = re.sub(r'\n{3,}', '\n\n', content)
    # Same for \r\n
    content = re.sub(r'(\r\n){3,}', '\r\n\r\n', content)
    
    # Clean up --- followed by blank line then --- (double HRs)
    content = re.sub(r'---\s*\r?\n\s*\r?\n\s*---', '---', content)
    
    if content != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False

total = 0
modified = 0
for dp, dn, fn in os.walk(WIKI_DIR):
    dn[:] = [d for d in dn if not d.startswith('.') and d != 'images']
    for f in sorted(fn):
        if not f.endswith('.md'):
            continue
        total += 1
        fp = os.path.join(dp, f)
        if clean_file(fp):
            modified += 1
            print(f"  ✅ {os.path.relpath(fp, WIKI_DIR)}")

print(f"\nTotal: {total}, Cleaned: {modified}")
