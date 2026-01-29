import os
import re

ROOT_DIR = r"c:\Users\craft\OneDrive\Рабочий стол\TZ50K\wiki_content"

# Regex to identify Key Concept lines: "- **Term**: Definition"
# We handle variations like "- **Term** : Definition" or "- **Term**:Definition" or "**Term**: Definition"
KEY_CONCEPT_PATTERN = re.compile(r"^\s*[-*]?\s*\*\*(.*?)\*\*\s*[:–-]\s*(.*)$")

def convert_to_table(lines):
    # Extract key concepts
    concepts = []
    # Identify the range of lines that are list items under Key concepts
    # We assume 'Key concepts explained' header is found, then we look for list items.
    
    # Simple state machine approach
    new_lines = []
    in_key_concepts = False
    buffer_concepts = []
    
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        
        # Check for header
        if "## Key concepts explained" in line:
            new_lines.append(line)
            new_lines.append("") # Ensure empty line
            in_key_concepts = True
            i += 1
            continue
        
        # If we encounter another header, stop capturing concepts
        if in_key_concepts and stripped.startswith("#"):
            if buffer_concepts:
                # Flush buffer to table
                new_lines.append("| Term | Definition |")
                new_lines.append("| :--- | :--- |")
                for term, definition in buffer_concepts:
                    new_lines.append(f"| **{term}** | {definition} |")
                new_lines.append("")
                buffer_concepts = []
            in_key_concepts = False
            new_lines.append(line)
            i += 1
            continue
        
        # Capture concepts
        if in_key_concepts:
            if not stripped:
                i += 1
                continue
                
            match = KEY_CONCEPT_PATTERN.match(stripped)
            if match:
                term = match.group(1).strip()
                def_text = match.group(2).strip()
                buffer_concepts.append((term, def_text))
            else:
                # Non-matching line in key concepts section (maybe simple text?)
                # If it's just text explaining concepts, keep it. 
                # But usually our template follows strict list.
                # If we have buffer, flush it first because maybe the list ended
                if buffer_concepts:
                     # Flush buffer
                    new_lines.append("| Term | Definition |")
                    new_lines.append("| :--- | :--- |")
                    for term, definition in buffer_concepts:
                        new_lines.append(f"| **{term}** | {definition} |")
                    new_lines.append("")
                    buffer_concepts = []
                new_lines.append(line)
        else:
            new_lines.append(line)
            
        i += 1
    
    # Final flush if file ends with key concepts
    if buffer_concepts:
        new_lines.append("| Term | Definition |")
        new_lines.append("| :--- | :--- |")
        for term, definition in buffer_concepts:
            new_lines.append(f"| **{term}** | {definition} |")
        new_lines.append("")

    return new_lines

def ensure_outbound_link(lines):
    # Check if https://auto.ae is present
    content_str = "".join(lines)
    if "https://auto.ae" in content_str:
        return lines # Already presents
    
    # If not, add to Useful links
    new_lines = []
    in_useful_links = False
    added = False
    
    for line in lines:
        if "## Useful links" in line:
            new_lines.append(line)
            if not added:
                new_lines.append("")
                new_lines.append("- [Official Website](https://auto.ae)")
                added = True
        else:
            new_lines.append(line)
    
    if not added:
        # If no Useful links section, add it at the end before Related pages or Next step
        # This is a fallback, but our files should all have Useful links
        pass 
        
    return new_lines

def process_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        # 1. Convert to Table
        lines_table = convert_to_table(lines)
        
        # 2. Ensure Link
        lines_final = ensure_outbound_link(lines_table)
        
        # Write back
        with open(filepath, "w", encoding="utf-8") as f:
            f.writelines(lines_final)
        print(f"Processed {os.path.basename(filepath)}")
        
    except Exception as e:
        print(f"Error processing {filepath}: {e}")

def main():
    for root, dirs, files in os.walk(ROOT_DIR):
        for file in files:
            if file.endswith(".md") and file != "_Sidebar.md" and file != "Home.md" and file != "template.md":
                process_file(os.path.join(root, file))

if __name__ == "__main__":
    main()
