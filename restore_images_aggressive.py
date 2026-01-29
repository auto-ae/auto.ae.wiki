import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# All valid images in the images/ directory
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

def find_best_image_match(text_line):
    # text_line: "AUTO.AE Showrooms List_list_page.png)"
    # Strategy: 
    # 1. Look for explicit filename parts in the text line (underscore parts).
    # 2. Look for keywords.
    
    line_lower = text_line.lower()
    
    # Priority 1: Exact substring match of a valid filename
    for img in VALID_IMAGES:
        if img.lower() in line_lower:
            return img
            
    # Priority 2: Match by suffix (e.g. "_list_page.png")
    # Extract suspicious potential filenames
    # regex for [a-z0-9_]+\.png
    potential_files = re.findall(r'[a-z0-9_]+\.png', line_lower)
    for pot in potential_files:
        # Check if this potential file is a suffix of a valid image
        for valid in VALID_IMAGES:
            if valid.endswith(pot) or pot.endswith(valid):
                return valid
            # partial match suffix
            if len(pot) > 5 and pot in valid:
                return valid

    # Priority 3: Keyword scoring
    best_score = 0
    best_img = None
    
    # Mapping keywords to images (heuristic)
    keywords = {
        "header": "homepage_header.png",
        "home": "homepage_header.png",
        "language": "language_menu.png",
        "country": "country_list.png",
        "currency": "currency_list.png",
        "showroom": ["showrooms_list_page.png", "showrooms_page.png", "showroom_profile_page.png"],
        "catalog": ["catalog_main_page.png", "catalog_model_page.png"],
        "app": ["app_download.png", "Huawei_AppGallery.svg.png"],
        "filter": "rental_filter_dates.png",
        "vin": "sell_car_form_vin.png",
        "vip": ["vip_listing_page.png", "vip_search_page.png"],
        "rental": ["rental_listing_page.png", "rental_search_page.png"],
        "listing": "listing_page.png",
        "search": "search_interface.png", 
        "deposit": "rental_deposit_conditions.png",
        "privacy": "privacy_policy_dark.png",
        "blog": "blog_main.png",
        "contact": "listing_contact_options.png"
    }
    
    for key, value in keywords.items():
        if key in line_lower:
            if isinstance(value, list):
                # Ambiguous, pick first or try to refine
                return value[0] 
            return value
            
    return None

def restore_line(line):
    # Check if line is a broken image 
    # Signs: Starts with ! OR contains .png/.jpg but not ![
    
    # 1. Start with ! but no [
    if line.strip().startswith("!") and not line.strip().startswith("!["):
        # !AUTO.AE Header showing EN Toggle
        # Extract matches
        content = line.strip()[1:] # remove leading !
        # content might contain closing ) or other artifacts
        content = content.replace(")", "").strip()
        
        # Try to match image
        img_file = find_best_image_match(content)
        
        if img_file:
            return f"![{content}](images/{img_file})\n"
            
    # 2. Contains .png but broken syntax e.g. "!Text_suffix.png)"
    if ".png" in line and "!(" not in line and "![" not in line:
        # likely "!Text...png)"
        # clean the line
        clean_text = line.replace("!", "").replace(")", "").strip()
        img_file = find_best_image_match(line)
        if img_file:
             # Heuristic for Alt Text: Use the line text minus the filename part?
             return f"![{clean_text}](images/{img_file})\n"

    # 3. Figure caption cleanup (just in case)
    if "Figure" in line and ("[" in line or "]" in line):
        clean_cap = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", line)
        return clean_cap

    return line

def process_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        new_lines = []
        changed = False
        
        for line in lines:
            new_line = restore_line(line)
            if new_line != line:
                new_lines.append(new_line)
                changed = True
            else:
                new_lines.append(line)

        if changed:
            with open(filepath, "w", encoding="utf-8") as f:
                f.writelines(new_lines)
            print(f"Restored images in {os.path.basename(filepath)}")
            
    except Exception as e:
        print(f"Error processing {filepath}: {e}")

def main():
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith(".md"):
                process_file(os.path.join(root, file))

if __name__ == "__main__":
    main()
