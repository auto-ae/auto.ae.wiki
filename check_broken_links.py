"""
Broken Links Checker
====================
Scans all markdown files for [[Title|PageName]] wiki-style links
and verifies that the target page file exists.
"""
import os
import re

WIKI_DIR = os.path.dirname(os.path.abspath(__file__))

# Build index of all existing page filenames (without extension)
existing_pages = set()
file_map = {}  # basename_no_ext -> relative_path

for dp, dn, fn in os.walk(WIKI_DIR):
    dn[:] = [d for d in dn if not d.startswith('.') and d != 'images']
    for f in fn:
        if f.endswith('.md'):
            name = os.path.splitext(f)[0]
            existing_pages.add(name)
            file_map[name] = os.path.relpath(os.path.join(dp, f), WIKI_DIR)

# Scan for wiki links
WIKI_LINK = re.compile(r'\[\[([^|]+)\|([^\]]+)\]\]')

total_links = 0
broken_links = 0
broken_details = []

for dp, dn, fn in os.walk(WIKI_DIR):
    dn[:] = [d for d in dn if not d.startswith('.') and d != 'images']
    for f in sorted(fn):
        if not f.endswith('.md'):
            continue
        fp = os.path.join(dp, f)
        rel = os.path.relpath(fp, WIKI_DIR)
        with open(fp, 'r', encoding='utf-8-sig') as fh:
            for i, line in enumerate(fh, 1):
                for match in WIKI_LINK.finditer(line):
                    total_links += 1
                    title = match.group(1)
                    target = match.group(2).strip()
                    if target not in existing_pages:
                        broken_links += 1
                        broken_details.append((rel, i, title, target))

print(f"Total wiki links found: {total_links}")
print(f"Broken links: {broken_links}")
print()

if broken_details:
    print("BROKEN LINKS:")
    print("-" * 80)
    for rel, line_num, title, target in broken_details:
        print(f"  {rel}:{line_num}")
        print(f"    Link: [[{title}|{target}]]")
        # Suggest closest match
        matches = [p for p in existing_pages if target.split('-')[-1].lower() in p.lower()
                   or p.split('-')[-1].lower() in target.lower()]
        if matches:
            print(f"    Did you mean: {', '.join(matches[:3])}")
        print()
else:
    print("SUCCESS: All wiki links point to existing pages!")
