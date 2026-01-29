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

# Mapping for external or specific complex images
EXTERNAL_MAP = {
    "google play": "https://upload.wikimedia.org/wikipedia/commons/d/d0/Google_Play_Arrow_logo.svg",
    "app store": "https://upload.wikimedia.org/wikipedia/commons/6/67/App_Store_%28iOS%29.svg",
    "appgallery": "images/Huawei_AppGallery.svg.png",
    "download": "images/app_download.png"
}

def find_best_image_match(text_line):
    line_lower = text_line.lower()
    
    # Check External Map first
    for key, url in EXTERNAL_MAP.items():
        if key in line_lower:
            return url, False # False means "not a local image, don't prepend images/" unless it's in the value

    # Priority 1: Exact substring match of a valid filename
    for img in VALID_IMAGES:
        if img.lower() in line_lower:
            return f"images/{img}", True
            
    # Priority 2: Match by suffix
    potential_files = re.findall(r'[a-z0-9_]+\.png', line_lower)
    for pot in potential_files:
        for valid in VALID_IMAGES:
            if valid.endswith(pot) or pot.endswith(valid):
                return f"images/{valid}", True
            if len(pot) > 5 and pot in valid:
                return f"images/{valid}", True

    # Priority 3: Keyword scoring (Local fallback)
    keywords = {
        "header": "homepage_header.png",
        "home": "homepage_header.png",
        "language": "language_menu.png",
        "country": "country_list.png",
        "currency": "currency_list.png",
        "showroom": ["showrooms_list_page.png", "showrooms_page.png", "showroom_profile_page.png"],
        "catalog": ["catalog_main_page.png", "catalog_model_page.png"],
        "app": "app_download.png", # Fallback for generic app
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
                return f"images/{value[0]}", True
            return f"images/{value}", True
            
    return None, False

def restore_line(line):
    # Check if line is a broken image: Starts with ! OR contains .png/.jpg but not ![ 
    # OR matches "Google Play" context
    
    clean_line = line.strip()
    
    is_broken_marker = clean_line.startswith("!") and not clean_line.startswith("![")
    is_broken_suffix = (".png" in clean_line or ".svg" in clean_line) and "![" not in clean_line
    is_broken_store = "google play" in clean_line.lower() or "app store" in clean_line.lower()
    
    if is_broken_marker or is_broken_suffix or (is_broken_store and "Figure" not in clean_line and "Download" not in clean_line and "Link" not in clean_line):
        
        # Extract content
        content = clean_line
        if content.startswith("!"):
            content = content[1:]
        content = content.replace(")", "").strip()
        
        # Try to match
        img_url, is_local = find_best_image_match(content)
        
        if img_url:
            # We found a restoration target!
            return f"![{content}]({img_url})\n"
            
    # Figure caption cleanup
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
