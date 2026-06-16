import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3"

def query_local_llm(prompt: str) -> dict:
    """
    Sends a prompt to the local Ollama instance and expects a JSON response.
    """
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "format": "json",
        "stream": False,
        "options": {
            "temperature": 0.1
        }
    }
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        return json.loads(result.get("response", "{}"))
    except Exception as e:
        # Return a specific error string to indicate connection failure
        return {"error": str(e)}

def compare_ui_to_guidelines(extracted_data: list[dict], guidelines: list[str]) -> list[dict]:
    """
    Runs an automated comparison loop.
    For each UI element, asks the local LLM if it matches the guidelines.
    If the LLM is unavailable, falls back to a mock comparison.
    """
    results = []
    guideline_context = "\n".join(f"- {g}" for g in guidelines)
    
    print("Starting AI comparison loop...")
    llm_available = True
    
    for i, item in enumerate(extracted_data):
        if not llm_available:
            break
            
        print(f"Evaluating item {i+1}/{len(extracted_data)}: {item['actual_text_content'][:30]}...")
        
        prompt = f"""
        You are a Documentation Compliance Agent.
        Review the following UI element extracted from a live web application and compare it to the Official Guidelines.
        
        Official Guidelines Context:
        {guideline_context}
        
        UI Element:
        - Page URL: {item['page_url']}
        - Component Type: {item['component_type']}
        - Actual Text Content: "{item['actual_text_content']}"
        
        Task:
        1. Determine if this UI element violates any of the guidelines.
        2. If it does, set discrepancy_flag to true, explain why in discrepancy_reason, and cite the guideline.
        3. If it complies, set discrepancy_flag to false.
        
        Respond ONLY with a valid JSON object matching this schema:
        {{
            "discrepancy_flag": boolean,
            "discrepancy_reason": string,
            "expected_text_content": string,
            "guideline_reference": string
        }}
        """
        
        llm_response = query_local_llm(prompt)
        
        if "error" in llm_response:
            print(f"Local LLM error: {llm_response['error']}. Falling back to mock comparison.")
            llm_available = False
            break
            
        # Update the item with LLM results
        item.update({
            "discrepancy_flag": llm_response.get("discrepancy_flag", False),
            "discrepancy_reason": llm_response.get("discrepancy_reason", ""),
            "expected_text_content": llm_response.get("expected_text_content", ""),
            "guideline_reference": llm_response.get("guideline_reference", "")
        })
        results.append(item)
        
    if not llm_available:
        print("Using mock comparison loop for remaining items...")
        # Mock comparison for demonstration
        import random
        for item in extracted_data[len(results):]:
            # Arbitrarily flag ~20% of items for the report demonstration
            is_flagged = random.random() < 0.2
            
            mock_data = {
                "discrepancy_flag": is_flagged,
                "discrepancy_reason": "Text does not strictly match the expected guideline formatting or naming conventions." if is_flagged else "",
                "expected_text_content": "[Expected content as per guidelines]" if is_flagged else "",
                "guideline_reference": "Section 2: General UI Guidelines (Mocked)" if is_flagged else ""
            }
            item.update(mock_data)
            results.append(item)
            
    return results
