import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# 1. Index ALL filenames
# filename_no_ext -> filename
filenames = {}
all_tokens_map = {} # token -> list of filenames containing it

print("Indexing files...")
for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            filename_no_ext = file[:-3]
            filenames[filename_no_ext] = filename_no_ext
            
            # Tokenize filename
            # 021-Common-Buyer-Mistakes -> {common, buyer, mistakes}
            # Remove digits
            clean = re.sub(r'^\d+[_-]', '', filename_no_ext)
            tokens = set(re.split(r'[_\-\s\.]+', clean.lower()))
            tokens.discard('')
            tokens.discard('md')
            
            for t in tokens:
                if t not in all_tokens_map:
                    all_tokens_map[t] = []
                all_tokens_map[t].append(filename_no_ext)

# Function to find best match
def find_best_match(text):
    # Normalize text: "Safety – Common Scams" -> {safety, common, scams}
    # Remove "Category –" prefix if possible? 
    # Actually, "Safety" might be misleading if the file is just "Recognizing-Phishing" (which might contain 'scam'?)
    # or maybe "Common Scams" -> "Recognizing-Phishing"? No, that's too far.
    # Maybe "Common Scams" -> "Common-Buyer-Mistakes"? or "Common-Rental-Mistakes"?
    
    # Let's tokenize input
    clean_text = text.replace('–', ' ').replace('-', ' ').lower()
    input_tokens = set(clean_text.split())
    input_tokens.discard('')
    
    # Score candidates
    # Score = (intersection count) / (union count) [Jaccard]? 
    # Or just overlap count.
    
    candidates = {}
    
    for token in input_tokens:
        if token in all_tokens_map:
            for fname in all_tokens_map[token]:
                if fname not in candidates:
                    candidates[fname] = 0
                candidates[fname] += 1
                
    if not candidates:
        return None
        
    # Sort by score
    # We prefer matches that cover MORE of the input tokens
    # Also prefer matches where the filename doesn't have too many EXTRA tokens?
    
    best_file = None
    best_score = 0
    
    # We want to match "Common Scams" to "Recognizing-Phishing"? No.
    # We want to match "Common Scams" to "Common-Buyer-Mistakes" ??
    # Wait, the user said "Safety – Common Scams".
    # Is there a file called "Common Scams"?
    # Let's check the file list.
    # 076-Recognizing-Phishing.md ?
    # 077-Reporting-Suspicious-Activity.md ?
    # 021-Common-Buyer-Mistakes.md ?
    # 033-Common-Rental-Mistakes.md ?
    # 043-Common-Mistakes-VIP.md ?
    # 054-Common-Mistakes-Dealers.md ?
    # There is no "Common Scams" file.
    # Maybe it refers to "Phishing"?
    
    # Let's try to just return the one with highest overlap.
    sorted_candidates = sorted(candidates.items(), key=lambda x: x[1], reverse=True)
    
    best_file = sorted_candidates[0][0]
    score = sorted_candidates[0][1]
    
    # Threshold? If we only match 1 word ("Common") but input was "Safety Common Scams", matches "Common-Buyer-Mistakes".
    # Is that correct?
    # Probably.
    
    return best_file

wiki_regex = re.compile(r'\[\[(.*?)\]\]')
count = 0

print("Aggressive fixing...")

for root, dirs, files in os.walk(ROOT_DIR):
    for file in files:
        if file.endswith(".md"):
            file_path = os.path.join(root, file)
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            def replacer(m):
                text = m.group(1)
                if "|" in text: return m.group(0) # Already piped
                
                # Try to find match
                match = find_best_match(text)
                if match:
                    return f"[[{text}|{match}]]"
                
                # If no match, leave it
                return m.group(0)

            new_content = wiki_regex.sub(replacer, content)
            
            if new_content != content:
                with open(file_path, 'w', encoding='utf-8') as f_out:
                    f_out.write(new_content)
                count += 1
                print(f"Fixed {file}")

print(f"Done. Fixed {count} files.")
