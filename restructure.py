# -*- coding: utf-8 -*-
import os, shutil, re

base = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# ============================================================
# PHASE 1: Rename sections (reverse order)
# ============================================================
print("Phase 1: Renaming sections...")

renames_dirs = [
    ("09_Guides", "10_Guides"),
    ("08_Safety", "09_Safety"),
    ("07_Listings_Quality", "08_Listings_Quality"),
]
for old, new in renames_dirs:
    src = os.path.join(base, old)
    dst = os.path.join(base, new)
    if os.path.exists(src):
        os.rename(src, dst)
        print(f"  {old} -> {new}")
        # Renumber files inside (+10)
        for fname in sorted(os.listdir(dst)):
            if fname.endswith('.md'):
                num = int(fname[:3])
                new_num = num + 10
                new_fname = f"{new_num:03d}{fname[3:]}"
                os.rename(os.path.join(dst, fname), os.path.join(dst, new_fname))
                print(f"    {fname} -> {new_fname}")
    else:
        print(f"  WARNING: {old} not found!")

# ============================================================
# PHASE 2: Create 07_Business and move dealer files
# ============================================================
print("\nPhase 2: Creating 07_Business...")

biz_dir = os.path.join(base, "07_Business")
os.makedirs(biz_dir, exist_ok=True)

moves = [
    ("049-Dealer-Best-Practices.md", "065-Dealer-Best-Practices.md"),
    ("050-Uploading-Inventory.md",   "066-Uploading-Inventory.md"),
    ("051-Managing-Listings.md",     "067-Managing-Listings.md"),
    ("052-Handling-Leads.md",        "068-Handling-Leads.md"),
    ("053-Dealer-Reputation.md",     "069-Dealer-Reputation.md"),
    ("054-Dealer-FAQ.md",            "070-Dealer-Packages.md"),
]

show_dir = os.path.join(base, "05_Showrooms")
for old_name, new_name in moves:
    src = os.path.join(show_dir, old_name)
    dst = os.path.join(biz_dir, new_name)
    if os.path.exists(src):
        shutil.move(src, dst)
        print(f"  {old_name} -> 07_Business/{new_name}")
    else:
        print(f"  WARNING: {old_name} not found in 05_Showrooms!")

# ============================================================
# PHASE 3: Swap 045 and 046
# ============================================================
print("\nPhase 3: Swapping 045/046...")

f045 = os.path.join(show_dir, "045-Finding-Dealers.md")
f046 = os.path.join(show_dir, "046-Showroom-Profiles.md")
ftemp = os.path.join(show_dir, "TEMP-SWAP.md")

if os.path.exists(f045) and os.path.exists(f046):
    os.rename(f045, ftemp)
    os.rename(f046, os.path.join(show_dir, "045-Showroom-Profiles.md"))
    os.rename(ftemp, os.path.join(show_dir, "046-Finding-Dealers.md"))
    print("  Done: 045-Showroom-Profiles, 046-Finding-Dealers")
else:
    print(f"  WARNING: 045 exists={os.path.exists(f045)}, 046 exists={os.path.exists(f046)}")

# ============================================================
# PHASE 4: Create placeholder files
# ============================================================
print("\nPhase 4: Creating placeholders...")

faq_buyer = os.path.join(show_dir, "049-Dealer-FAQ.md")
with open(faq_buyer, 'w', encoding='utf-8') as f:
    f.write("""# \U0001f3e2 Showrooms \u2013 Dealer FAQ

## \u2139\ufe0f Overview

Common questions buyers have about showrooms and dealers on AUTO.AE.

---

## \U0001f4d1 Table of contents

- [Related pages](#related-pages)
- [[Next step|055-What-Is-the-Catalog]]

---

*(Content to be added)*

---

## \U0001f4da Related pages

- [[Showrooms \u2013 Showroom Profiles|045-Showroom-Profiles]]
- [[Showrooms \u2013 Finding Dealers|046-Finding-Dealers]]
- [[Showrooms \u2013 Verified Showrooms|047-Verified-Showrooms]]
- [[Showrooms \u2013 Contacting Showrooms|048-Contacting-Showrooms]]

---

## \u27a1\ufe0f Next step

- [[Catalog \u2013 What Is the Catalog|055-What-Is-the-Catalog]]

---

## \U0001f552 Last updated

February 2026
""")
print("  Created 049-Dealer-FAQ.md")

faq_biz = os.path.join(biz_dir, "071-Business-FAQ.md")
with open(faq_biz, 'w', encoding='utf-8') as f:
    f.write("""# \U0001f4bc AUTO.AE for Business \u2013 FAQ

## \u2139\ufe0f Overview

Common questions about account management and technical issues for dealers.

---

## \U0001f4d1 Table of contents

- [Related pages](#related-pages)
- [[Next step|075-Photo-Guidelines]]

---

*(Content to be added)*

---

## \U0001f4da Related pages

- [[Business \u2013 Dealer Best Practices|065-Dealer-Best-Practices]]
- [[Business \u2013 Dealer Packages|070-Dealer-Packages]]

---

## \u27a1\ufe0f Next step

- [[Listings Quality \u2013 Photo Guidelines|075-Photo-Guidelines]]

---

## \U0001f552 Last updated

February 2026
""")
print("  Created 071-Business-FAQ.md")

# ============================================================
# PHASE 5: Build complete link mapping and fix all links
# ============================================================
print("\nPhase 5: Fixing links...")

link_map = {
    "049-Dealer-Best-Practices":  "065-Dealer-Best-Practices",
    "050-Uploading-Inventory":    "066-Uploading-Inventory",
    "051-Managing-Listings":      "067-Managing-Listings",
    "052-Handling-Leads":         "068-Handling-Leads",
    "053-Dealer-Reputation":      "069-Dealer-Reputation",
    "054-Dealer-FAQ":             "070-Dealer-Packages",
    "045-Finding-Dealers":        "046-Finding-Dealers",
    "046-Showroom-Profiles":      "045-Showroom-Profiles",
}

# Listings Quality: 065->075 through 074->084
lq_dir = os.path.join(base, "08_Listings_Quality")
if os.path.exists(lq_dir):
    for num in range(65, 75):
        new_num = num + 10
        for fname in os.listdir(lq_dir):
            if fname.startswith(f"{new_num:03d}") and fname.endswith('.md'):
                old_base = f"{num:03d}{fname[3:].replace('.md','')}"
                new_base = fname.replace('.md','')
                link_map[old_base] = new_base

# Safety: 075->085 through 084->094
sf_dir = os.path.join(base, "09_Safety")
if os.path.exists(sf_dir):
    for num in range(75, 85):
        new_num = num + 10
        for fname in os.listdir(sf_dir):
            if fname.startswith(f"{new_num:03d}") and fname.endswith('.md'):
                old_base = f"{num:03d}{fname[3:].replace('.md','')}"
                new_base = fname.replace('.md','')
                link_map[old_base] = new_base

# Guides: 085->095 through 100->110
gd_dir = os.path.join(base, "10_Guides")
if os.path.exists(gd_dir):
    for num in range(85, 101):
        new_num = num + 10
        for fname in os.listdir(gd_dir):
            if fname.startswith(f"{new_num:03d}") and fname.endswith('.md'):
                old_base = f"{num:03d}{fname[3:].replace('.md','')}"
                new_base = fname.replace('.md','')
                link_map[old_base] = new_base

print(f"  Total link mappings: {len(link_map)}")
for old, new in sorted(link_map.items()):
    print(f"    {old} -> {new}")

# Apply to all .md files
count = 0
for root, dirs, files in os.walk(base):
    if '.git' in root:
        continue
    for fname in files:
        if not fname.endswith('.md'):
            continue
        fpath = os.path.join(root, fname)
        with open(fpath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        changed = False
        for old, new in link_map.items():
            if old in content:
                content = content.replace(old, new)
                changed = True
        
        if changed:
            with open(fpath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1
            print(f"  Updated: {os.path.relpath(fpath, base)}")

print(f"\n  Updated {count} files")

# ============================================================
# PHASE 6: Fix headers in moved Business files
# ============================================================
print("\nPhase 6: Fixing headers...")

header_fixes = {
    "065-Dealer-Best-Practices.md": ("Showrooms", "AUTO.AE for Business"),
    "066-Uploading-Inventory.md":   ("Showrooms", "AUTO.AE for Business"),
    "067-Managing-Listings.md":     ("Showrooms", "AUTO.AE for Business"),
    "068-Handling-Leads.md":        ("Showrooms", "AUTO.AE for Business"),
    "069-Dealer-Reputation.md":     ("Showrooms", "AUTO.AE for Business"),
    "070-Dealer-Packages.md":       ("Showrooms", "AUTO.AE for Business"),
}

for fname, (old_section, new_section) in header_fixes.items():
    fpath = os.path.join(biz_dir, fname)
    if os.path.exists(fpath):
        with open(fpath, 'r', encoding='utf-8') as f:
            content = f.read()
        # Replace section prefix in header
        content = content.replace(f"\U0001f3e2 {old_section}", f"\U0001f4bc {new_section}")
        # Also fix the title for 070
        if "070" in fname:
            content = content.replace("Dealer FAQ", "Dealer Packages")
        with open(fpath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  Fixed header: {fname}")

print("\n=== RESTRUCTURING COMPLETE ===")
