import os

files_to_update = [
    "01_Platform/001-What-is-AUTO.AE.md",
    "01_Platform/002-How-AUTO.AE-Works.md",
    "01_Platform/003-AUTO.AE-Marketplace-Overview.md",
    "01_Platform/004-Supported-GCC-Countries.md",
    "01_Platform/005-Languages-and-Localization.md",
    "01_Platform/006-Currencies-and-Price-Display.md",
    "01_Platform/007-AUTO.AE-Mobile-Apps-Overview.md",
    "01_Platform/008-Website-vs-Mobile-App.md",
    "01_Platform/009-Notifications-and-Alerts.md",
    "01_Platform/010-Contact-and-Support.md"
]

replacements = {
    "## Overview": "## ℹ️ Overview",
    "## Table of contents": "## 📑 Table of contents",
    "## What this page covers": "## 🎯 What this page covers",
    "## Key concepts explained": "## 💡 Key concepts explained",
    "## Step-by-step guide": "## 📝 Step-by-step guide",
    "## Visual example": "## 🖼️ Visual example",
    "## Important tips": "## ⚠️ Important tips",
    "## Common mistakes": "## ❌ Common mistakes",
    "## Useful links": "## 🔗 Useful links",
    "## Related pages": "## 📚 Related pages",
    "## Next step": "## ➡️ Next step",
    "## Last updated": "## 🕒 Last updated"
}

base_path = "c:/Users/craft/OneDrive/Рабочий стол/TZ50K/wiki_content/"

for relative_path in files_to_update:
    file_path = os.path.join(base_path, relative_path)
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        continue
    
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    original_content = content
    for old, new in replacements.items():
        # Avoid double replacing if script is run twice
        if new in content:
            continue
        # Replace exact line matches or start of line to be safe, but simple replace works for strict md
        content = content.replace(f"\n{old}\n", f"\n{new}\n")
        content = content.replace(f"\n{old} ", f"\n{new} ") # Handle trailing spaces if any
        # Handle start of file case if any, though usually title is first
        if content.startswith(old + "\n"):
            content = content.replace(old + "\n", new + "\n", 1)

    if content != original_content:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Updated: {relative_path}")
    else:
        print(f"No changes needed: {relative_path}")
