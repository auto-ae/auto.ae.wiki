import requests
from bs4 import BeautifulSoup
import json
import re

BASE_URL = "https://auto.ae/en"
URLS = {
    "Home": "https://auto.ae/en",
    "Buy Search": "https://auto.ae/en/sale/car/all",
    "Rent Search": "https://auto.ae/en/rent/car",
    "Showrooms": "https://auto.ae/en/showrooms/all",
    "Catalog": "https://auto.ae/en/catalog",
    "Blog": "https://auto.ae/en/blog/car",
    "VIP Plates": "https://auto.ae/en/sale/plate/all",
}

def get_listing_url(soup):
    # Find a link that looks like a listing
    # usually /sale/car/make/model/id
    for a in soup.find_all('a', href=True):
        href = a['href']
        if '/sale/car/' in href and strip_url_params(href).count('/') > 4: # generic heuristic
            if href.startswith('http'):
                return href
            return "https://auto.ae" + href
    return None

def strip_url_params(url):
    return url.split('?')[0]

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}

def get_soup(url):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            return BeautifulSoup(resp.text, 'html.parser')
    except Exception as e:
        print(f"Failed to fetch {url}: {e}")
    return None

def extract_elements(soup, page_name):
    data = {
        "page": page_name,
        "buttons": [],
        "links": [],
        "inputs": [],
        "headers": []
    }
    
    if not soup:
        return data

    # Buttons
    for btn in soup.find_all(['button', 'a'], class_=True):
        text = btn.get_text(strip=True)
        if text and len(text) < 50: # Short text usually indicates UI elements
            # Categorize roughly
            if btn.name == 'button' or 'btn' in str(btn.get('class', [])):
                data["buttons"].append(text)
            else:
                 # Filter out common junk
                 if text not in data["links"]:
                     data["links"].append(text)

    # Inputs / Labels / Filters
    # Filters often in labels or spans inside specific containers
    # We'll grab all labels
    for lbl in soup.find_all('label'):
        text = lbl.get_text(strip=True)
        if text:
            data["inputs"].append(text)
            
    # Headers
    for h in soup.find_all(['h1', 'h2', 'h3', 'h4']):
        text = h.get_text(strip=True)
        if text:
            data["headers"].append(text)
            
    # Clean duplicates
    data["buttons"] = sorted(list(set(data["buttons"])))
    data["links"] = sorted(list(set(data["links"])))
    data["inputs"] = sorted(list(set(data["inputs"])))
    data["headers"] = sorted(list(set(data["headers"])))
    
    return data

def main():
    full_map = {}
    
    for name, url in URLS.items():
        print(f"Scraping {name}...")
        soup = get_soup(url)
        full_map[name] = extract_elements(soup, name)
        
        # If this is Buy Search, try to find a listing URL
        if name == "Buy Search" and soup:
            listing_url = get_listing_url(soup)
            if listing_url:
                print(f"Found listing URL: {listing_url}")
                listing_soup = get_soup(listing_url)
                full_map["Listing Page"] = extract_elements(listing_soup, "Listing Page")

        
    # Save
    with open("site_map.json", "w", encoding="utf-8") as f:
        json.dump(full_map, f, indent=2, ensure_ascii=False)
    
    print("Done. Saved to site_map.json")

if __name__ == "__main__":
    main()
