import os
import pdfplumber

def extract_guidelines(pdf_path: str) -> list[str]:
    """
    Reads the WaiverPro User Guidelines PDF and extracts text into structured rules.
    If the file doesn't exist, returns a mock list of rules for demonstration.
    """
    rules = []
    
    if not os.path.exists(pdf_path):
        print(f"Warning: PDF guidelines not found at {pdf_path}. Using mock guidelines.")
        return [
            "The landing page must have a visible 'Login' or 'Dashboard' button.",
            "All text content should not contain spelling errors or generic placeholder text (e.g. Lorem Ipsum).",
            "The support contact information must be present and correctly formatted.",
            "Navigation menus should be clearly labeled and functioning."
        ]

    print(f"Parsing guidelines from {pdf_path}...")
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    # Simple heuristic: split by newlines and filter out short lines
                    lines = text.split('\n')
                    for line in lines:
                        clean_line = line.strip()
                        if len(clean_line) > 20: # Arbitrary threshold for a 'rule'
                            rules.append(clean_line)
        print(f"Extracted {len(rules)} potential rules from the guidelines.")
    except Exception as e:
        print(f"Error parsing PDF: {e}")
        
    return rules

if __name__ == "__main__":
    # Test
    rules = extract_guidelines("WaiverPro User Guidelines.pdf")
    for i, r in enumerate(rules[:5]):
        print(f"{i+1}. {r}")
