import os
import json
from parser import extract_guidelines
from extractor import extract_ui_state
from agent import compare_ui_to_guidelines
from reporter import generate_html_report

def main():
    print("="*50)
    print("DOCUMENTATION COMPLIANCE AGENT")
    print("="*50)
    
    # Configuration
    START_URL = "https://white-cliff-0bca3ed00.1.azurestaticapps.net/"
    CREDENTIALS = {"email": "admin@gmail.com", "password": "password"}
    PDF_PATH = "WaiverPro User Guidelines.pdf"
    
    # 1. Ingest & Parse
    print("\n[Step 1] Ingesting Guidelines...")
    rules = extract_guidelines(PDF_PATH)
    
    # 2. Extract UI State
    print("\n[Step 2] Extracting UI States...")
    ui_elements = extract_ui_state(START_URL, CREDENTIALS)
    
    if not ui_elements:
        print("Error: No UI elements extracted. Exiting.")
        return
        
    # 3. Compare (The AI Agent)
    print("\n[Step 3] AI Comparison...")
    comparison_results = compare_ui_to_guidelines(ui_elements, rules)
    
    # Save canonical data structure to JSONL
    os.makedirs("data", exist_ok=True)
    jsonl_path = os.path.join("data", "final_results.jsonl")
    with open(jsonl_path, "w", encoding="utf-8") as f:
        for item in comparison_results:
            f.write(json.dumps(item) + "\n")
    print(f"Structured data saved to {jsonl_path}")
            
    # 4. Report
    print("\n[Step 4] Generating Report...")
    generate_html_report(comparison_results, "report.html")
    
    print("\nPipeline execution complete. Check 'report.html' for results.")

if __name__ == "__main__":
    main()
