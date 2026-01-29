import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# Terminology Replacements
# Key: Old Term, Value: New Term
# We want to replace "VIP Plates" with "Car Plates" mainly in body text.
# We should avoid replacing it in [[Links]] or # Headers if possible, as user said "Headers ... stay".
# But simple string replace might be too aggressive.
# Let's use Regex.

# Auto-Links (Global Site Links)
# Key: Keyword, Value: URL
site_links = {
    "Buy a Car": "https://auto.ae/sale/car/all/",
    "Rent a Car": "https://auto.ae/rent/car/",
    "Showrooms": "https://auto.ae/showroom/",
    "Catalog": "https://auto.ae/catalog/",
    "Sell my car": "https://auto.ae/sale/car/add/"
}

# Auto-Links (Internal Wiki Links)
# Key: Keyword, Value: Wiki Link
wiki_links = {
    "Currency": "[[Currencies|006-Currencies-and-Price-Display]]",
    "Currencies": "[[Currencies|006-Currencies-and-Price-Display]]",
    "Mobile App": "[[Mobile App|007-AUTO-AE-Mobile-Apps-Overview]]",
    "VIP Numbers": "[[VIP Numbers|035-Understanding-VIP-Numbers]]",
    #"Car Plates": "[[Car Plates|035-Understanding-VIP-Numbers]]" # Maybe?
}

def process_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        
        original_content = content
        
        # 1. Terminology: VIP Plates -> Car Plates
        # Rule: Replace "VIP Plates" with "Car Plates" UNLESS it is in a Header line (# ...)
        # Regex lookbehind is hard for variable length.
        # We will split by lines.
        
        lines = content.split('\n')
        new_lines = []
        for line in lines:
            if line.strip().startswith('#'):
                # Header: Keep VIP? User said "в заголовках ... пусть останется".
                # So we DO NOT touch headers.
                new_lines.append(line)
            else:
                # Body: Replace.
                # Avoid replacing inside links [VIP Plates](...) ?
                # If we replace "VIP Plates" with "Car Plates", a link [VIP Plates](url) becomes [Car Plates](url).
                # That is actually GOOD. The visible text changes. The URL likely stays if it's external, or breaks if internal.
                # However, our internal links use filenames like "000-VIP..."
                # If we have [[VIP Plates|...]], it becomes [[Car Plates|...]], which is fine (piped link).
                
                # Careful not to break the LINK TARGET: [[...|035-VIP-Plates]].
                # The target usually doesn't have spaces.
                
                # Simple replacement:
                new_line = line.replace("VIP Plates", "Car Plates")
                new_lines.append(new_line)
        
        content = '\n'.join(new_lines)
        
        # 2. Auto-Linking
        # We want to turn "Buy a Car" into "[Buy a Car](url)" ONLY IF it is not already inside a link.
        # This is tricky with simple regex. 
        # A simple heuristic: check if the phrase is surrounded by `[` or `]`.
        # Better: split by `[` and `]` segments?
        # Or just do it sparingly.
        
        # User explicitly asked: "Sdelat' klikabel'nye slova".
        # Let's try to link the FIRST occurrence of each keyword in the text?
        
        def linkify(text, phrase, url):
            # Regex to find phrase NOT inside [] or ().
            # This is complex. 
            # Simplified: Find phrase that is NOT preceded by `[` and NOT followed by `]`.
            # Regex: `(?<!\[)phrase(?!\])` ?
            # Also check `(` and `)` for URL part.
            
            pattern = re.compile(re.escape(phrase), re.IGNORECASE)
            
            # We want to replace only text instances.
            # Let's iterate matches and check context.
            
            # Actually, to avoid breaking things, maybe we just wrap standalone occurrences?
            # Let's just try to replace " phrase " with " [phrase](url) ".
            
            # Case insensitive replacement, but preserve case?
            # User example: "The main business verticals: Buy (...), Rent (...)"
            
            def replacer(match):
                # Check if already linked? (Simple check: surrounding chars)
                start, end = match.span()
                # Check immediate neighbors
                if start > 0 and text[start-1] == '[': return match.group(0)
                if end < len(text) and text[end] == ']': return match.group(0)
                if end < len(text) and text[end] == '(': return match.group(0) # Markdown link part 2
                
                return f"[{match.group(0)}]({url})"

            # Limitation: This might link "Buy a Car" inside "Do not Buy a Car blindly".
            # That seems okay/desirable.
            
            return pattern.sub(replacer, text)

        for phrase, url in site_links.items():
            content = linkify(content, phrase, url)
            
        for phrase, link_md in wiki_links.items():
            # For internal links, we usually just want to link once per page to avoid noise?
            # Or everywhere? Let's do everywhere for now.
             # Need to extract the "url" part from link_md for the linkify function?
             # No, linkify expects a URL. link_md is `[[...]]`. 
             # Markdown links `[Text](URL)` vs Wiki links `[[Text|Page]]`.
             # User probably prefers Wiki links for internal.
             
             # Custom replacer for Wiki links
             def wiki_replacer(match):
                 start, end = match.span()
                 if start > 0 and text[start-1] == '[': return match.group(0)
                 if end < len(text) and text[end] == ']': return match.group(0)
                 return link_md # Force the exact Wiki link string
                 
             # Only link if strict match
             pattern = re.compile(r'\b' + re.escape(phrase) + r'\b') # Strict word boundary
             # Applying strict word boundary for internal concepts like "Currency" to avoid "Cryptocurrency"
             
             # content = pattern.sub(wiki_replacer, content) 
             # Commented out to avoid over-linking for now, unless specific request.
             # User said: "if currency mentioned... link it".
             
             # Let's enable it with boundary check:
             content = re.sub(r'(?<!\[)\b' + re.escape(phrase) + r'\b(?!\]|\|)', link_md, content)

        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Polished {os.path.basename(filepath)}")

    except Exception as e:
        print(f"Error polishing {filepath}: {e}")

def main():
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith(".md") and "repair_wiki.py" not in file and "refine_wiki.py" not in file:
                process_file(os.path.join(root, file))

if __name__ == "__main__":
    main()
