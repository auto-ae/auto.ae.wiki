"""
Restore emoji to headings from git history (HEAD~1) and fix ToC anchors with leading hyphen.
"""
import os, re, subprocess

WIKI_DIR = os.path.dirname(os.path.abspath(__file__))

def get_old_headings(filepath):
    """Get headings from previous commit."""
    rel = os.path.relpath(filepath, WIKI_DIR).replace("\\", "/")
    try:
        result = subprocess.run(
            ["git", "show", f"HEAD~1:{rel}"],
            capture_output=True, text=True, encoding='utf-8',
            cwd=WIKI_DIR
        )
        if result.returncode != 0:
            return {}
        old_content = result.stdout
    except:
        return {}

    # Extract ## headings and their text without emoji
    emoji_re = re.compile(
        '[\U0001F300-\U0001F9FF\U00002600-\U000027BF\U0000FE00-\U0000FE0F'
        '\U0000200D\U00002700-\U000027BF\U0000231A-\U0000231B\U00002328'
        '\U000023CF\U000023E9-\U000023F3\U000023F8-\U000023FA'
        '\U000025AA-\U000025AB\U000025B6\U000025C0\U000025FB-\U000025FE'
        '\U00002614-\U00002615\U00002648-\U00002653\U0000267F'
        '\U00002692-\U000026FF\U00002702-\U00002757\U00002934-\U00002935'
        '\U00002B05-\U00002B07\U00002B1B-\U00002B1C\U00002B50\U00002B55'
        '\U00003030\U0000303D\U00003297\U00003299'
        '\U0001FA00-\U0001FA6F\U0001FA70-\U0001FAFF]+', re.UNICODE)

    heading_map = {}  # clean_text -> full_heading_with_emoji
    for line in old_content.splitlines():
        m = re.match(r'^(#{2,6})\s+(.+)$', line.strip())
        if m:
            level = m.group(1)
            full_text = m.group(2)
            clean = emoji_re.sub('', full_text).strip()
            clean = re.sub(r'\s+', ' ', clean)
            heading_map[f"{level} {clean}"] = f"{level} {full_text}"
    return heading_map


def fix_toc_anchors(content):
    """Add leading hyphen to all ToC anchor links."""
    # Match ToC-style links: - [Text](#anchor-text)
    # Only inside the Table of contents section
    lines = content.split('\n')
    in_toc = False
    new_lines = []

    for line in lines:
        stripped = line.strip()

        # Detect ToC section
        if re.match(r'^##\s+.*Table of contents', stripped, re.IGNORECASE):
            in_toc = True
            new_lines.append(line)
            continue

        # Exit ToC on next heading or ---
        if in_toc and (re.match(r'^##\s+', stripped) or stripped == '---'):
            in_toc = False

        if in_toc and re.match(r'^-\s+\[', stripped):
            # Fix anchor: (#something) -> (#-something)  but NOT if already has leading hyphen
            line = re.sub(
                r'\(#([^-\)])',  # anchor starting with non-hyphen
                r'(#-\1',
                line
            )

        new_lines.append(line)

    return '\n'.join(new_lines)


def process_file(filepath):
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        content = f.read()

    original = content
    lines = content.splitlines(True)

    # 1. Restore emoji from git history
    heading_map = get_old_headings(filepath)
    if heading_map:
        new_lines = []
        for line in lines:
            stripped = line.rstrip('\r\n')
            m = re.match(r'^(#{2,6})\s+(.+)$', stripped)
            if m:
                key = f"{m.group(1)} {m.group(2)}"
                if key in heading_map:
                    ending = '\r\n' if line.endswith('\r\n') else '\n'
                    line = heading_map[key] + ending
            new_lines.append(line)
        content = ''.join(new_lines)

    # 2. Fix ToC anchors - add leading hyphen
    content = fix_toc_anchors(content)

    if content != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False


modified = 0
for dp, dn, fn in os.walk(WIKI_DIR):
    dn[:] = [d for d in dn if not d.startswith('.') and d != 'images']
    for f in sorted(fn):
        if not f.endswith('.md'):
            continue
        fp = os.path.join(dp, f)
        if process_file(fp):
            modified += 1
            print(f"  ✅ {os.path.relpath(fp, WIKI_DIR)}")

print(f"\nModified: {modified} files")
