import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# Authentic list of images from the filesystem
VALID_IMAGES = [
    "Huawei_AppGallery.svg.png",
    "add_listing_step1.png",
    "add_listing_step2.png",
    "app_download.png",
    "blog_main.png",
    "catalog_comparison_page.png",
    "catalog_main_page.png",
    "catalog_model_page.png",
    "catalog_specs_engine.png",
    "catalog_specs_main.png",
    "country_list.png",
    "currency_list.png",
    "favorites_page.png",
    "footer.png",
    "homepage_header.png",
    "language_menu.png",
    "listing_contact_options.png",
    "listing_page.png",
    "listing_specs_main.png",
    "privacy_policy_dark.png",
    "rental_deposit_conditions.png",
    "rental_filter_dates.png",
    "rental_listing_page.png",
    "rental_search_page.png",
    "report_dialog.png",
    "search_interface.png",
    "sell_car_form_vin.png",
    "showroom_profile_page.png",
    "showrooms_list_page.png",
    "showrooms_page.png",
    "vip_listing_page.png",
    "vip_search_page.png"
]

def clean_text_from_links(text):
    # Replaces [Text](Url) with Text
    return re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)

def find_closest_image(broken_path):
    # broken_path might look like "images/[showrooms](url)_page.png"
    # 1. Clean it first
    cleaned_path = clean_text_from_links(broken_path)
    
    # Extract filename
    basename = os.path.basename(cleaned_path)
    
    # Try exact match first
    if basename in VALID_IMAGES:
        return f"images/{basename}"
        
    # Try lowercased match
    if basename.lower() in VALID_IMAGES:
        return f"images/{basename.lower()}"
    
    # Try to find a substring match
    # e.g. "Showrooms_page.png" -> "showrooms_page.png" (lowercase check covers this)
    # What if "Showroom_page.png" vs "showrooms_page.png"?
    
    # Let's clean the basename of common Markdown artifacts
    # punctuation, etc.
    clean_base = re.sub(r'[^a-zA-Z0-9_\.]', '', basename).lower()
    
    for valid in VALID_IMAGES:
        if clean_base == valid.lower():
            return f"images/{valid}"
            
        # Check if valid image name is CONTAINED in the broken string (minus md syntax)
        # e.g. valid="showrooms_list_page.png" 
        # broken="images/[Showrooms](http...)_list_page.png" -> cleaned="Showrooms_list_page.png"
        if valid.lower() in cleaned_path.lower():
            return f"images/{valid}"

    return None

def process_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        new_lines = []
        changed = False
        
        for line in lines:
            # 1. Fix Image Paths
            if "![" in line:
                # Extract the URL part of the image
                # Standard markdown image: ![Alt](Url)
                # But ours might be broken like: ![Alt](images/[broken](url).png)
                
                # We use regex to identify the `](...)` part at the end of the image tag?
                # Best to use a replacement function.
                
                def img_replacer(match):
                    # match.group(0) is the whole image tag
                    # match.group(1) is Alt Text
                    # match.group(2) is URL (potentially broken)
                    alt = match.group(1)
                    url = match.group(2)
                    
                    # Clean Alt Text
                    new_alt = clean_text_from_links(alt)
                    
                    # Fix URL
                    if "[" in url or "]" in url:
                        # It's broken. Try to resolve it.
                        corrected_url = find_closest_image(url)
                        if corrected_url:
                            return f"![{new_alt}]({corrected_url})"
                        else:
                            # Fallback: just clean it blindly
                            return f"![{new_alt}]({clean_text_from_links(url)})"
                    else:
                        # URL is clean, but Alt might have changed
                        return f"![{new_alt}]({url})"

                # Regex to find images. 
                # Handling broken nested brackets in regex is hard.
                # Assuming the line has only one image usually.
                # Pattern: `!\[ (.*?) \] \( (.*?) \)` 
                # But `(.*?)` for URL might stop at first `)`. 
                # If URL contains `(url)`, then `matches` will result in `...](images/[text](url)` and leave leftover `).png)`.
                
                # Let's try to match balanced parenthesis? No, just match greedy until the LAST `)`.
                # `!\[(.*)\]\((.*)\)`
                
                new_line = re.sub(r'!\[(.*)\]\((.*)\)', img_replacer, line)
                if new_line != line:
                    line = new_line
                    changed = True
            
            # 2. Fix Captions (Figure X)
            if "Figure" in line and ("[" in line or "]" in line):
                 cleaned_line = clean_text_from_links(line)
                 if cleaned_line != line:
                     line = cleaned_line
                     changed = True

            new_lines.append(line)

        if changed:
            with open(filepath, "w", encoding="utf-8") as f:
                f.writelines(new_lines)
            print(f"Restored {os.path.basename(filepath)}")

    except Exception as e:
        print(f"Error processing {filepath}: {e}")

def main():
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith(".md"):
                process_file(os.path.join(root, file))

if __name__ == "__main__":
    main()
