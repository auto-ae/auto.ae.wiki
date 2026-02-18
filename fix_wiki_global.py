"""
Global Wiki Fixer Script
========================
Fixes 3 issues across all markdown files:
1. ToC anchors: adds <a id="..."></a> before emoji headings
2. Useful Links: adds/replaces standard block with 8 AUTO.AE URLs
3. [[Next step|...]] in ToC: converts to [Next step](#next-step)
4. Support email: ensures only help@auto.ae is used
"""

import os
import re
import sys

WIKI_DIR = os.path.dirname(os.path.abspath(__file__))

USEFUL_LINKS_BLOCK = """## 🔗 Useful links
- [Buy a Car](https://auto.ae/sale/car/all/)
- [Rent a Car](https://auto.ae/rent/car/)
- [Buy a License Plate](https://auto.ae/sale/vrp/)
- [Showrooms](https://auto.ae/showrooms/all/)
- [Catalog](https://auto.ae/catalog/)
- [Blog](https://auto.ae/blog/car/)
- [My Ads](https://auto.ae/sale/my/)
- [Compare Cars](https://auto.ae/compare/cars/)
"""

# Emoji pattern for headings (common emoji used in the wiki)
EMOJI_PATTERN = re.compile(
    r'[\U0001F300-\U0001F9FF'   # Misc Symbols, Emoticons, etc.
    r'\U00002600-\U000027BF'     # Misc symbols (⚠️, ⚡, etc.)
    r'\U0000FE00-\U0000FE0F'     # Variation selectors
    r'\U0000200D'                 # Zero width joiner
    r'\U00002700-\U000027BF'     # Dingbats
    r'\U0000231A-\U0000231B'     # Watch, Hourglass
    r'\U00002328'                 # Keyboard
    r'\U000023CF'                 # Eject
    r'\U000023E9-\U000023F3'     # Various
    r'\U000023F8-\U000023FA'     # Various
    r'\U000025AA-\U000025AB'     # Squares
    r'\U000025B6'                 # Play
    r'\U000025C0'                 # Reverse
    r'\U000025FB-\U000025FE'     # Squares
    r'\U00002614-\U00002615'     # Umbrella, Coffee
    r'\U00002648-\U00002653'     # Zodiac
    r'\U0000267F'                 # Wheelchair
    r'\U00002692-\U000026FF'     # Various symbols  
    r'\U00002702-\U00002757'     # Various symbols
    r'\U00002934-\U00002935'     # Arrows
    r'\U00002B05-\U00002B07'     # Arrows
    r'\U00002B1B-\U00002B1C'     # Squares
    r'\U00002B50'                 # Star
    r'\U00002B55'                 # Circle
    r'\U00003030'                 # Wavy dash
    r'\U0000303D'                 # Part alternation
    r'\U00003297'                 # Circled Ideograph
    r'\U00003299'                 # Circled Ideograph
    r'\U0001FA00-\U0001FA6F'     # Chess symbols, etc.
    r'\U0001FA70-\U0001FAFF'     # Symbols extended
    r']+', re.UNICODE
)

def slug_from_text(text):
    """Generate a GitHub-style anchor slug from heading text (without emoji)."""
    # Remove emoji
    text = EMOJI_PATTERN.sub('', text)
    # Lowercase
    text = text.lower().strip()
    # Remove special chars except spaces, hyphens, alphanumeric
    text = re.sub(r'[^\w\s-]', '', text)
    # Replace spaces with hyphens
    text = re.sub(r'\s+', '-', text)
    # Remove leading/trailing hyphens
    text = text.strip('-')
    return text


def fix_toc_next_step(lines):
    """Replace [[Next step|...]] in ToC with [Next step](#next-step)."""
    fixed = []
    for line in lines:
        # Match ToC entry like: - [[Next step|...]]
        if re.match(r'\s*-\s*\[\[Next step\|', line, re.IGNORECASE):
            line = re.sub(
                r'\[\[Next step\|[^\]]*\]\]',
                '[Next step](#next-step)',
                line,
                flags=re.IGNORECASE
            )
        fixed.append(line)
    return fixed


def add_anchor_ids(lines):
    """Add <a id="slug"></a> before headings that contain emoji."""
    result = []
    for i, line in enumerate(lines):
        stripped = line.rstrip('\r\n')
        # Match ## or ### headings
        m = re.match(r'^(#{2,6})\s+(.+)$', stripped)
        if m:
            level = m.group(1)
            heading_text = m.group(2)
            slug = slug_from_text(heading_text)
            if slug:
                # Check if heading contains emoji
                has_emoji = bool(EMOJI_PATTERN.search(heading_text))
                # Check if previous line already has an anchor for this slug
                already_has = False
                if result:
                    prev = result[-1].rstrip('\r\n')
                    if f'id="{slug}"' in prev:
                        already_has = True
                
                if has_emoji and not already_has:
                    # Detect line ending
                    ending = '\r\n' if line.endswith('\r\n') else '\n'
                    result.append(f'<a id="{slug}"></a>{ending}')
        result.append(line)
    return result


def add_or_replace_useful_links(lines):
    """Add or replace the Useful links section."""
    # Detect line ending
    ending = '\r\n' if (lines and lines[0].endswith('\r\n')) else '\n'
    
    useful_block_lines = [l + ending for l in USEFUL_LINKS_BLOCK.strip().split('\n')]
    
    # Find existing Useful links section
    ul_start = None
    ul_end = None
    for i, line in enumerate(lines):
        stripped = line.strip().rstrip('\r\n')
        # Match various Useful links heading formats
        if re.match(r'^##\s*(🔗\s*)?Useful links\s*$', stripped, re.IGNORECASE):
            ul_start = i
            # Find the end: next ## heading or --- 
            for j in range(i + 1, len(lines)):
                s = lines[j].strip().rstrip('\r\n')
                if s.startswith('## ') or s == '---':
                    ul_end = j
                    break
            if ul_end is None:
                ul_end = len(lines)
            break
    
    if ul_start is not None:
        # Replace existing section
        # Check if there's a --- before it
        has_hr_before = ul_start > 0 and lines[ul_start - 1].strip().rstrip('\r\n') == '---'
        
        new_lines = lines[:ul_start]
        new_lines.extend(useful_block_lines)
        new_lines.append(ending)  # blank line after
        new_lines.extend(lines[ul_end:])
        return new_lines
    
    # No existing section - find where to insert (before Related pages or before Next step or before Last updated)
    insert_before = None
    for i, line in enumerate(lines):
        stripped = line.strip().rstrip('\r\n')
        if re.match(r'^##\s*(📚\s*)?Related pages\s*$', stripped, re.IGNORECASE):
            insert_before = i
            break
    
    if insert_before is None:
        for i, line in enumerate(lines):
            stripped = line.strip().rstrip('\r\n')
            if re.match(r'^##\s*(➡️\s*)?Next step\s*$', stripped, re.IGNORECASE):
                insert_before = i
                break
    
    if insert_before is None:
        for i, line in enumerate(lines):
            stripped = line.strip().rstrip('\r\n')
            if re.match(r'^##\s*(🕒\s*)?Last updated\s*$', stripped, re.IGNORECASE):
                insert_before = i
                break
    
    if insert_before is not None:
        # Check if there's a --- before the insertion point
        actual_insert = insert_before
        if actual_insert > 0 and lines[actual_insert - 1].strip().rstrip('\r\n') == '---':
            actual_insert = actual_insert - 1
        
        new_lines = lines[:actual_insert]
        new_lines.append(f'---{ending}')
        new_lines.append(ending)
        new_lines.extend(useful_block_lines)
        new_lines.append(ending)
        new_lines.extend(lines[actual_insert:])
        return new_lines
    
    # Fallback: append at end
    new_lines = list(lines)
    new_lines.append(ending)
    new_lines.append(f'---{ending}')
    new_lines.append(ending)
    new_lines.extend(useful_block_lines)
    return new_lines


def fix_support_emails(content):
    """Replace fabricated support emails with help@auto.ae."""
    # Replace common fake patterns
    fake_emails = [
        'support@auto.ae',
        'info@auto.ae',
        'contact@auto.ae',
        'sales@auto.ae',
        'feedback@auto.ae',
        'admin@auto.ae',
        'service@auto.ae',
        'complaints@auto.ae',
    ]
    for fake in fake_emails:
        content = content.replace(fake, 'help@auto.ae')
        content = content.replace(fake.title(), 'help@auto.ae')
    return content


def process_file(filepath):
    """Process a single markdown file."""
    changes = []
    
    try:
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            content = f.read()
    except Exception as e:
        print(f"  ERROR reading: {e}")
        return changes
    
    lines = content.splitlines(True)
    original_content = content
    
    # 1. Fix [[Next step|...]] in ToC
    lines = fix_toc_next_step(lines)
    
    # 2. Add anchor IDs before emoji headings
    lines = add_anchor_ids(lines)
    
    # 3. Add/replace Useful links
    lines = add_or_replace_useful_links(lines)
    
    # Rejoin
    new_content = ''.join(lines)
    
    # 4. Fix support emails
    new_content = fix_support_emails(new_content)
    
    if new_content != original_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        if '[[Next step' not in new_content and '[[Next step' in original_content:
            changes.append('Fixed [[Next step]] in ToC')
        if '<a id=' in new_content and '<a id=' not in original_content:
            changes.append('Added anchor IDs')
        if 'Useful links' in new_content and 'Useful links' not in original_content:
            changes.append('Added Useful links section')
        elif 'compare/cars' in new_content and 'compare/cars' not in original_content:
            changes.append('Updated Useful links section')
        if original_content != new_content and not changes:
            changes.append('Minor fixes')
    
    return changes


def main():
    total = 0
    modified = 0
    
    print(f"Scanning: {WIKI_DIR}")
    print("=" * 60)
    
    for dirpath, dirnames, filenames in os.walk(WIKI_DIR):
        # Skip hidden dirs
        dirnames[:] = [d for d in dirnames if not d.startswith('.')]
        if 'images' in dirnames:
            dirnames.remove('images')
        
        for filename in sorted(filenames):
            if not filename.endswith('.md'):
                continue
            
            filepath = os.path.join(dirpath, filename)
            total += 1
            
            rel = os.path.relpath(filepath, WIKI_DIR)
            changes = process_file(filepath)
            
            if changes:
                modified += 1
                print(f"  ✅ {rel}: {', '.join(changes)}")
            else:
                print(f"  ⬜ {rel}: No changes needed")
    
    print("=" * 60)
    print(f"Total: {total} files, Modified: {modified} files")


if __name__ == '__main__':
    main()
