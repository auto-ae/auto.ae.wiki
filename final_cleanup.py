import os
import shutil

# Paths
ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"
IMAGES_DIR = os.path.join(ROOT_DIR, "images")
UPLOAD_DIR = r"C:\Users\craft\.gemini\antigravity\brain\2ecce4d9-3ffe-4aa3-8bfb-4a855f093ce7"

# New Images Map (Uploaded Filename -> Final Filename)
# Note: User uploaded 4 images. Based on recent context:
# 0 -> add_listing_step1.png (Make select)
# 1 -> add_listing_step2.png (Specs)
# 2 -> blog_main.png
# 3 -> privacy_policy_dark.png
new_images = {
    "uploaded_media_0_1769676609774.png": "add_listing_step1.png",
    "uploaded_media_1_1769676609774.png": "add_listing_step2.png",
    "uploaded_media_2_1769676609774.png": "blog_main.png",
    "uploaded_media_3_1769676609774.png": "privacy_policy_dark.png"
}

# Replacement Map (Old Link in MD -> New Link in MD)
replacements = {
    "add_listing_page.png": "add_listing_step2.png", # Defaulting to the specs view as it looks more populated
    "blog_page.png": "blog_main.png",
    "privacy_page.png": "privacy_policy_dark.png",
    # Legacy cleanups (just in case)
    "homepage.png": "homepage_header.png", 
    "buy_search_page.png": "search_interface.png",
    "comparsion_page.png": "catalog_comparison_page.png",
    "catalog_page.png": "catalog_main_page.png"
}

# Files to Delete
files_to_delete = [
    "add_listing_page.png",
    "blog_page.png",
    "privacy_page.png",
    "homepage.png",
    "buy_search_page.png",
    "comparsion_page.png",
    "catalog_page.png"
]

def main():
    print("Starting Final Cleanup...")

    # 1. Copy New Images
    if not os.path.exists(IMAGES_DIR):
        os.makedirs(IMAGES_DIR)
    
    for upload_name, final_name in new_images.items():
        src = os.path.join(UPLOAD_DIR, upload_name)
        dst = os.path.join(IMAGES_DIR, final_name)
        if os.path.exists(src):
            shutil.copy2(src, dst)
            print(f"Copied {final_name}")
        else:
            print(f"Warning: Source {src} not found")

    # 2. Update Markdown Files
    print("Updating Markdown files...")
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith(".md"):
                filepath = os.path.join(root, file)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        content = f.read()
                    
                    new_content = content
                    changes = 0
                    for old, new in replacements.items():
                        if old in new_content:
                            new_content = new_content.replace(old, new)
                            changes += 1
                    
                    if changes > 0:
                        with open(filepath, "w", encoding="utf-8") as f:
                            f.write(new_content)
                        print(f"Updated {file} ({changes} replacements)")
                except Exception as e:
                    print(f"Error reading {file}: {e}")

    # 3. Delete Old Images
    print("Deleting old images...")
    for img in files_to_delete:
        path = os.path.join(IMAGES_DIR, img)
        if os.path.exists(path):
            try:
                os.remove(path)
                print(f"Deleted {img}")
            except Exception as e:
                print(f"Could not delete {img}: {e}")
        else:
            print(f"Already gone: {img}")

    print("Cleanup Complete!")

if __name__ == "__main__":
    main()
