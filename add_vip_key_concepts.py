#!/usr/bin/env python3
"""Add Key Concepts sections to VIP files that lack them."""
import os

# Map of file -> key concepts (term, definition)
# Terms chosen from content actually used on each page
KEY_CONCEPTS = {
    "035-What-Are-VIP-Plates.md": [
        ("VIP License Plate", "A car registration number valued as a status symbol and investment asset in the UAE."),
        ("Code", "The letter prefix on a plate (e.g., A, AA, BB) that indicates the generation and series."),
        ("Liquid Asset", "An asset that can be quickly sold at or near its market value — VIP plates are considered liquid."),
    ],
    "036-Browsing-Plates.md": [
        ("Exact Match", "The search returns only the exact number you type — searching '123' will not find '12345'."),
        ("Digits Filter", "A filter that lets you narrow results by the number of digits (1-digit to 5-digit)."),
        ("Emirate Filter", "Restricts results to plates registered in a specific Emirate (Dubai, Abu Dhabi, etc.)."),
    ],
    "037-Plate-Listing-Page.md": [
        ("Generated Image", "A digital preview of the plate created automatically by the system — not a photo."),
        ("Direct Transfer", "The standard ownership transfer method, done in person at an RTA center."),
        ("Promotion", "A paid feature that makes contact buttons visible directly in search results."),
    ],
    "038-Plate-Formats.md": [
        ("Private Plate", "The standard plate category for personal vehicles — sedans, SUVs, sports cars."),
        ("Classic Plate", "A special plate restricted to vehicles registered as 'Classic' (older than 30 years)."),
        ("Short Plate", "A compact physical plate format (Euro/Sport) suitable for narrow bumper recesses."),
    ],
    "039-Contacting-Plate-Sellers.md": [
        ("Caller ID", "Your real phone number is visible to the seller when you call — numbers are not masked."),
        ("Ownership Certificate", "The document (Mulkiya) proving the seller legally owns the plate."),
        ("WhatsApp", "The most common asynchronous communication method preferred by plate sellers."),
    ],
    "040-Plate-Transfer-Basics.md": [
        ("Traffic File", "Your personal record at the traffic authority (TC Number) — required to receive a plate."),
        ("Manager's Cheque", "A bank-guaranteed cheque — the safest payment method for high-value plate transactions."),
        ("Customer Service Center", "The official government location (e.g., Tasjeel, RTA) where plate transfers are processed."),
    ],
    "041-Plate-Pricing-Factors.md": [
        ("Digit Count", "The number of digits in a plate — fewer digits means higher value."),
        ("Pattern", "The arrangement of numbers (e.g., Sandwich '60006', Sequential '12345') that affects price."),
        ("Repeater", "A plate where all digits are identical (e.g., 66666) — extremely rare and expensive."),
    ],
    "042-Plate-Fraud-Prevention.md": [
        ("Fake Deposit", "A scam where a seller asks for a 'reservation fee' before meeting — never pay upfront."),
        ("Ghost Plate", "A listing for a plate the seller does not actually own."),
        ("Mulkiya", "The official ownership certificate — always ask to see it before negotiating."),
    ],
    "043-Required-Documents.md": [
        ("Emirates ID", "The mandatory personal identification card issued by the UAE government."),
        ("Traffic File", "Your TC Number in the Emirate where the plate is registered — required for buyers."),
        ("Trade License", "A valid business license required when buying or selling plates under a company name."),
    ],
    "044-Selling-Your-Own-Plate.md": [
        ("Licence Plates Category", "The specific listing type for plates — do not use the 'Used Car' category."),
        ("Plate Type", "The classification you select when posting: Private, Classic, or Motorcycle."),
        ("Auto-Translation", "Descriptions you write are automatically translated into other languages on the platform."),
    ],
    "044-VIP-Plates-FAQ.md": [
        ("Retention", "Keeping a plate 'on file' without attaching it to a car — requires an annual renewal fee."),
        ("Transfer Fee", "The government fee paid when changing plate ownership — usually under 500 AED."),
    ],
}

SECTION_DIR = os.path.dirname(os.path.abspath(__file__))
VIP_DIR = os.path.join(SECTION_DIR, "04_VIP")

for filename, concepts in KEY_CONCEPTS.items():
    filepath = os.path.join(VIP_DIR, filename)
    if not os.path.exists(filepath):
        print(f"SKIP (not found): {filename}")
        continue

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Check if Key Concepts already exists
    if "Key concepts explained" in content:
        print(f"SKIP (already has Key Concepts): {filename}")
        continue

    # Build the Key Concepts block
    lines = ["## 🔑 Key concepts explained", "", "| Term | Definition |", "| :--- | :--- |"]
    for term, defn in concepts:
        lines.append(f"| **{term}** | {defn} |")
    lines.append("")
    kc_block = "\r\n".join(lines)

    # Insert after the Table of Contents section (after "---" that follows ToC)
    # Strategy: find "## 📑 Table of contents" then find the next "---" after the ToC list, insert after it
    toc_marker = "## 📑 Table of contents"
    if toc_marker not in content and "## Table of contents" in content:
        toc_marker = "## Table of contents"
    
    if toc_marker not in content:
        print(f"SKIP (no ToC found): {filename}")
        continue

    toc_pos = content.index(toc_marker)
    # Find the "---" after the ToC list
    next_section_start = content.find("\r\n---\r\n", toc_pos + len(toc_marker))
    if next_section_start == -1:
        next_section_start = content.find("\n---\n", toc_pos + len(toc_marker))
        if next_section_start == -1:
            print(f"SKIP (no --- after ToC): {filename}")
            continue
        sep = "\n"
    else:
        sep = "\r\n"

    # Insert Key Concepts block between ToC items and the "---"
    # Find the end of ToC links (the blank line before ---)
    insert_pos = next_section_start
    # Insert just before the ---
    new_content = content[:insert_pos] + sep + kc_block + sep + content[insert_pos:]

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"DONE: {filename} — added {len(concepts)} Key Concepts")

print("\nAll VIP files processed.")
