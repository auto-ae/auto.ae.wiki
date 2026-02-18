"""
Context-Aware Useful Links Updater v2
======================================
Stricter keyword matching: only primary section link + truly relevant contextual links.
Uses heading-level and section-title matching rather than broad body-text keywords.
"""

import os
import re

WIKI_DIR = os.path.dirname(os.path.abspath(__file__))

LINKS = {
    "buy":       ("Buy a Car",          "https://auto.ae/sale/car/all/"),
    "rent":      ("Rent a Car",         "https://auto.ae/rent/car/"),
    "plates":    ("Buy a License Plate","https://auto.ae/sale/vrp/"),
    "showrooms": ("Showrooms",          "https://auto.ae/showrooms/all/"),
    "catalog":   ("Catalog",            "https://auto.ae/catalog/"),
    "blog":      ("Blog",               "https://auto.ae/blog/car/"),
    "myads":     ("My Ads",             "https://auto.ae/sale/my/"),
    "compare":   ("Compare Cars",       "https://auto.ae/compare/cars/"),
}

# Section -> mandatory link keys
SECTION_PRIMARY = {
    "01_Platform":        [],
    "02_Buying":          ["buy"],
    "03_Renting":         ["rent"],
    "04_VIP":             ["plates"],
    "05_Showrooms":       ["showrooms"],
    "06_Catalog":         ["catalog"],
    "07_Business":        ["myads", "showrooms"],
    "08_Listings_Quality":["myads", "buy"],
    "09_Safety":          ["buy"],
    "10_Guides":          ["buy"],
}

# Per-file overrides for specific pages where we know exactly what links fit
FILE_OVERRIDES = {
    # Platform pages - each discusses specific features
    "001-What-is-AUTO.AE.md":               ["buy", "rent", "plates", "showrooms", "catalog"],
    "002-How-AUTO.AE-Works.md":             ["buy", "showrooms"],
    "003-AUTO.AE-Marketplace-Overview.md":  ["buy", "rent", "plates", "showrooms", "catalog", "blog"],
    "004-Supported-GCC-Countries.md":       ["buy", "rent"],
    "005-Languages-and-Localization.md":    ["buy"],
    "006-Currencies-and-Price-Display.md":  ["buy", "rent"],
    "007-AUTO.AE-Mobile-Apps-Overview.md":  ["buy", "rent"],
    "008-Website-vs-Mobile-App.md":         ["buy", "catalog"],
    "009-Notifications-and-Alerts.md":      ["buy", "rent", "myads"],
    "010-Contact-and-Support.md":           ["buy", "rent", "plates", "showrooms", "catalog", "blog", "myads", "compare"],

    # Buying pages
    "011-How-to-Search-Cars-for-Sale.md":   ["buy", "catalog"],
    "012-Filters-Explained.md":             ["buy"],
    "013-Car-Listing-Page-Overview.md":     ["buy", "catalog"],
    "014-How-to-Contact-a-Seller.md":       ["buy", "showrooms"],
    "015-What-to-Check-Before-Buying.md":   ["buy", "catalog"],
    "016-VIN-and-History-Basics.md":        ["buy"],
    "017-Negotiation-Tips.md":              ["buy"],
    "018-Inspection-Checklist.md":          ["buy"],
    "019-Test-Drive-Checklist.md":          ["buy"],
    "020-Deposits-and-Payments.md":         ["buy"],
    "021-Common-Buyer-Mistakes.md":         ["buy", "showrooms"],
    "022-Dealer-vs-Private-Seller.md":      ["buy", "showrooms"],

    # Renting pages
    "023-How-Car-Rentals-Work.md":          ["rent", "showrooms"],
    "024-Searching-Rental-Cars.md":         ["rent"],
    "025-Rental-Listing-Page.md":           ["rent"],
    "026-Daily-vs-Monthly-Rentals.md":      ["rent"],
    "027-Insurance-for-Rentals.md":         ["rent"],
    "028-Deposits-and-Refunds.md":          ["rent"],
    "029-Mileage-Rules.md":                 ["rent"],
    "030-Delivery-and-Pickup.md":           ["rent"],
    "031-Rental-Agreement-Basics.md":       ["rent"],
    "032-Rental-Scams.md":                  ["rent"],
    "033-Accidents-and-Claims.md":          ["rent"],
    "034-Renting-for-Tourists.md":          ["rent"],

    # VIP Plates
    "035-What-Are-VIP-Plates.md":           ["plates"],
    "036-Browsing-Plates.md":               ["plates"],
    "037-Plate-Listing-Page.md":            ["plates"],
    "038-Plate-Formats.md":                 ["plates"],
    "039-Contacting-Plate-Sellers.md":      ["plates"],
    "040-Plate-Transfer-Basics.md":         ["plates"],
    "041-Plate-Pricing-Factors.md":         ["plates"],
    "042-Plate-Fraud-Prevention.md":        ["plates"],
    "043-Required-Documents.md":            ["plates"],
    "044-Selling-Your-Own-Plate.md":        ["plates", "myads"],
    "044-VIP-Plates-FAQ.md":                ["plates"],

    # Showrooms
    "045-Showroom-Profiles.md":             ["showrooms", "buy"],
    "046-Finding-Dealers.md":               ["showrooms", "buy"],
    "047-Verified-Showrooms.md":            ["showrooms"],
    "048-Contacting-Showrooms.md":          ["showrooms", "buy"],
    "049-Dealer-FAQ.md":                    ["showrooms", "buy"],

    # Catalog
    "050-What-Is-the-Catalog.md":           ["catalog", "compare"],
    "051-Brands-and-Models.md":             ["catalog", "buy"],
    "052-Generations-and-Trims.md":         ["catalog"],
    "053-Comparing-Models.md":              ["catalog", "compare"],
    "054-Popular-Models-in-GCC.md":         ["catalog", "buy"],
    "055-Body-Types.md":                    ["catalog", "buy"],
    "056-Fuel-Types.md":                    ["catalog"],
    "057-Drivetrain-Types.md":              ["catalog"],
    "058-Features-Explained.md":            ["catalog"],
    "059-Catalog-FAQ.md":                   ["catalog", "compare"],

    # Business
    "060-Dealer-Best-Practices.md":         ["myads", "showrooms"],
    "061-Uploading-Inventory.md":           ["myads"],
    "062-Managing-Listings.md":             ["myads"],
    "063-Handling-Leads.md":                ["myads", "showrooms"],
    "064-Dealer-Reputation.md":             ["showrooms"],
    "065-Dealer-Packages.md":               ["myads"],
    "066-Business-FAQ.md":                  ["myads", "showrooms"],

    # Listings Quality
    "067-Photo-Guidelines.md":              ["myads", "buy"],
    "068-Writing-Listing-Titles.md":        ["myads", "buy"],
    "069-Writing-Descriptions.md":          ["myads", "buy"],
    "070-Pricing-Tips.md":                  ["myads", "buy"],
    "071-Mandatory-Fields.md":              ["myads", "buy"],
    "072-Common-Listing-Errors.md":         ["myads", "buy"],
    "073-Editing-Listings.md":              ["myads"],
    "074-Trusted-Listings.md":              ["myads", "buy"],
    "075-Reporting-Issues.md":              ["myads"],
    "076-Listing-Rules-FAQ.md":             ["myads", "buy"],

    # Safety
    "077-Common-Scams.md":                  ["buy", "showrooms"],
    "078-Verifying-Sellers.md":             ["buy", "showrooms"],
    "079-Safe-Meetings.md":                 ["buy"],
    "080-Payment-Safety.md":               ["buy"],
    "081-Document-Checks.md":               ["buy"],
    "082-Red-Flags.md":                     ["buy", "showrooms"],
    "083-Reporting-Fraud.md":               ["buy"],
    "084-Privacy-Tips.md":                  ["buy"],
    "085-Buyer-Safety.md":                  ["buy", "rent"],
    "086-Trust-Checklist.md":               ["buy", "showrooms"],

    # Guides
    "087-Choosing-a-Car-in-GCC-Climate.md": ["buy", "catalog"],
    "088-City-Cars-Guide.md":               ["buy", "catalog"],
    "089-Long-Trip-Cars.md":                ["buy", "catalog"],
    "090-Family-Cars.md":                   ["buy", "catalog"],
    "091-SUV-vs-Sedan.md":                  ["buy", "catalog", "compare"],
    "092-Electric-Cars-Basics.md":          ["buy", "catalog"],
    "093-Hybrid-Cars.md":                   ["buy", "catalog"],
    "094-Maintenance-Basics.md":            ["buy"],
    "095-General-FAQ.md":                   ["buy", "rent", "catalog"],
    "096-Buying-FAQ.md":                    ["buy", "showrooms"],
    "097-Renting-FAQ.md":                   ["rent"],
    "098-Plates-FAQ.md":                    ["plates"],
    "099-Listing-Terms-Glossary.md":        ["buy", "myads"],
    "100-Rental-Terms-Glossary.md":         ["rent"],
    "101-Dealer-Terms-Glossary.md":         ["showrooms", "myads"],
    "102-Automotive-Terms-in-GCC.md":       ["buy", "catalog"],
}


def detect_section(filepath):
    rel = os.path.relpath(filepath, WIKI_DIR)
    parts = rel.replace("\\", "/").split("/")
    if len(parts) >= 2:
        return parts[0]
    return None


def get_filename(filepath):
    return os.path.basename(filepath)


def pick_links(filepath):
    """Pick links for a file using override table or section defaults."""
    filename = get_filename(filepath)
    section = detect_section(filepath)

    if filename in FILE_OVERRIDES:
        keys = FILE_OVERRIDES[filename]
    elif section in SECTION_PRIMARY:
        keys = SECTION_PRIMARY[section]
        if not keys:
            keys = ["buy", "catalog"]  # fallback for empty sections
    else:
        keys = ["buy", "catalog"]

    # Build ordered list
    order = ["buy", "rent", "plates", "showrooms", "catalog", "blog", "myads", "compare"]
    result = []
    for key in order:
        if key in keys:
            name, url = LINKS[key]
            result.append(f"- [{name}]({url})")
    return result


def build_useful_links_block(link_lines, ending="\r\n"):
    lines = []
    lines.append(f"## 🔗 Useful links{ending}")
    for ll in link_lines:
        lines.append(f"{ll}{ending}")
    return lines


def replace_useful_links(lines, new_block_lines):
    ending = '\r\n' if (lines and lines[0].endswith('\r\n')) else '\n'

    ul_start = None
    ul_end = None
    anchor_line = None

    for i, line in enumerate(lines):
        stripped = line.strip().rstrip('\r\n')
        if stripped == '<a id="useful-links"></a>':
            anchor_line = i
            continue
        if re.match(r'^##\s*(🔗\s*)?Useful links\s*$', stripped, re.IGNORECASE):
            if anchor_line is not None and anchor_line == i - 1:
                ul_start = anchor_line
            else:
                ul_start = i
            for j in range(i + 1, len(lines)):
                s = lines[j].strip().rstrip('\r\n')
                if s.startswith('## ') or s.startswith('<a id=') or s == '---':
                    ul_end = j
                    break
            if ul_end is None:
                ul_end = len(lines)
            break

    if ul_start is not None and ul_end is not None:
        new_lines = lines[:ul_start]
        new_lines.append(f'<a id="useful-links"></a>{ending}')
        new_lines.extend(new_block_lines)
        new_lines.append(ending)
        new_lines.extend(lines[ul_end:])
        return new_lines

    return lines


def process_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            content = f.read()
    except:
        return False, []

    lines = content.splitlines(True)
    ending = '\r\n' if (lines and lines[0].endswith('\r\n')) else '\n'

    link_lines = pick_links(filepath)
    new_block = build_useful_links_block(link_lines, ending)
    new_lines = replace_useful_links(lines, new_block)
    new_content = ''.join(new_lines)

    if new_content != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        return True, link_lines
    return False, link_lines


def main():
    total = 0
    modified = 0

    print(f"Scanning: {WIKI_DIR}")
    print("=" * 80)

    for dirpath, dirnames, filenames in os.walk(WIKI_DIR):
        dirnames[:] = [d for d in dirnames if not d.startswith('.') and d != 'images']

        for filename in sorted(filenames):
            if not filename.endswith('.md'):
                continue

            filepath = os.path.join(dirpath, filename)
            total += 1
            rel = os.path.relpath(filepath, WIKI_DIR)

            changed, links = process_file(filepath)
            link_names = [l.split('](')[0].replace('- [', '') for l in links]
            status = "✅" if changed else "⬜"
            print(f"  {status} {rel}: {', '.join(link_names)}")
            if changed:
                modified += 1

    print("=" * 80)
    print(f"Total: {total}, Modified: {modified}")


if __name__ == '__main__':
    main()
