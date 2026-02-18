"""Remove emoji from ## headings so GitHub Wiki anchor IDs match ToC links."""
import os, re

WIKI_DIR = os.path.dirname(os.path.abspath(__file__))

EMOJI = re.compile(
    '[\U0001F300-\U0001F9FF\U00002600-\U000027BF\U0000FE00-\U0000FE0F'
    '\U0000200D\U00002700-\U000027BF\U0000231A-\U0000231B\U00002328'
    '\U000023CF\U000023E9-\U000023F3\U000023F8-\U000023FA'
    '\U000025AA-\U000025AB\U000025B6\U000025C0\U000025FB-\U000025FE'
    '\U00002614-\U00002615\U00002648-\U00002653\U0000267F'
    '\U00002692-\U000026FF\U00002702-\U00002757\U00002934-\U00002935'
    '\U00002B05-\U00002B07\U00002B1B-\U00002B1C\U00002B50\U00002B55'
    '\U00003030\U0000303D\U00003297\U00003299'
    '\U0001FA00-\U0001FA6F\U0001FA70-\U0001FAFF]+', re.UNICODE)

modified = 0
for dp, dn, fn in os.walk(WIKI_DIR):
    dn[:] = [d for d in dn if not d.startswith('.') and d != 'images']
    for f in sorted(fn):
        if not f.endswith('.md'): continue
        fp = os.path.join(dp, f)
        with open(fp, 'r', encoding='utf-8-sig') as fh:
            lines = fh.readlines()
        changed = False
        new_lines = []
        for line in lines:
            # Only modify ## headings (h2+), NOT # h1 title
            m = re.match(r'^(#{2,6})\s+(.+)$', line.rstrip('\r\n'))
            if m:
                level = m.group(1)
                text = m.group(2)
                clean = EMOJI.sub('', text).strip()
                clean = re.sub(r'\s+', ' ', clean)  # collapse double spaces
                ending = '\r\n' if line.endswith('\r\n') else '\n'
                new_line = f"{level} {clean}{ending}"
                if new_line != line:
                    changed = True
                    line = new_line
            new_lines.append(line)
        if changed:
            with open(fp, 'w', encoding='utf-8') as fh:
                fh.writelines(new_lines)
            modified += 1
            print(f"  ✅ {os.path.relpath(fp, WIKI_DIR)}")

print(f"\nModified: {modified} files")
