import os
import json
import time
from datetime import datetime
from playwright.sync_api import sync_playwright

def extract_ui_state(start_url: str, credentials: dict) -> list[dict]:
    """
    Uses Playwright to navigate the live web application, authenticate, 
    and extract UI components into a structured format.
    """
    extracted_data = []
    screenshots_dir = os.path.join("data", "screenshots")
    os.makedirs(screenshots_dir, exist_ok=True)
    
    print(f"Starting UI extraction for {start_url}...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        
        try:
            # 1. Navigate to the start URL
            print("Navigating to start URL...")
            page.goto(start_url, wait_until="networkidle")
            
            # 2. Attempt Authentication if login form exists
            # We look for common email and password fields
            email_inputs = page.locator("input[type='email'], input[name*='email'], input[id*='email']")
            if email_inputs.count() > 0:
                print("Login form detected. Authenticating...")
                email_inputs.first.fill(credentials["email"])
                
                password_inputs = page.locator("input[type='password']")
                if password_inputs.count() > 0:
                    password_inputs.first.fill(credentials["password"])
                
                submit_buttons = page.locator("button[type='submit'], button:has-text('Log in'), button:has-text('Sign in')")
                if submit_buttons.count() > 0:
                    submit_buttons.first.click()
                    page.wait_for_load_state("networkidle")
                    time.sleep(2) # Extra wait for dynamic rendering
                    print("Authentication submitted.")
            else:
                print("No login form detected immediately. Proceeding with extraction.")
            
            # 3. Extract UI components from the main page
            # This is a simplified extraction looking for major text blocks, headings, and buttons
            routes_to_visit = [start_url] 
            # In a full implementation, we would extract links and visit them
            
            for url in routes_to_visit:
                if page.url != url:
                    page.goto(url, wait_until="networkidle")
                
                print(f"Extracting components from {page.url}...")
                
                # Take a full page screenshot
                safe_url = page.url.replace("https://", "").replace("http://", "").replace("/", "_")
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                page_screenshot_path = os.path.join(screenshots_dir, f"page_{safe_url}_{timestamp}.png")
                page.screenshot(path=page_screenshot_path, full_page=True)
                
                # Extract all text-bearing elements
                # Let's target headings, paragraphs, and buttons
                locators = page.locator("h1, h2, h3, h4, h5, h6, p, button, a")
                count = locators.count()
                print(f"Found {count} elements to analyze.")
                
                for i in range(count):
                    element = locators.nth(i)
                    try:
                        if not element.is_visible():
                            continue
                            
                        text_content = element.inner_text().strip()
                        if not text_content:
                            continue
                            
                        # Determine type
                        tag_name = element.evaluate("el => el.tagName.toLowerCase()")
                        component_type = "button" if tag_name == "button" else ("link" if tag_name == "a" else "text_block")
                        
                        # Generate a simple selector for reproducibility
                        # For robustness, we use a combination of tag and some class/id if present
                        classes = element.evaluate("el => el.className")
                        selector = tag_name
                        if classes and isinstance(classes, str):
                            selector += "." + ".".join(classes.split())
                            
                        # Capture specific element screenshot if it's considered important (e.g., a button or heading)
                        elem_screenshot_path = ""
                        if component_type in ["button", "link"] or tag_name in ["h1", "h2"]:
                            elem_screenshot_path = os.path.join(screenshots_dir, f"elem_{tag_name}_{i}_{timestamp}.png")
                            try:
                                element.screenshot(path=elem_screenshot_path)
                            except Exception:
                                elem_screenshot_path = page_screenshot_path # Fallback to page screenshot
                        else:
                            elem_screenshot_path = page_screenshot_path
                        
                        data_item = {
                            "page_url": page.url,
                            "component_type": component_type,
                            "component_selector": selector[:100], # truncate selector to avoid massive strings
                            "actual_text_content": text_content,
                            "expected_text_content": "", # To be filled by AI
                            "guideline_reference": "", # To be filled by AI
                            "screenshot_path": elem_screenshot_path,
                            "retrieved_at": datetime.now().isoformat()
                        }
                        extracted_data.append(data_item)
                        
                    except Exception as e:
                        # Stale elements or other DOM errors
                        continue
                        
        except Exception as e:
            print(f"Error during extraction: {e}")
            
        browser.close()
        
    print(f"Extracted {len(extracted_data)} components.")
    
    # Save raw data to JSON
    with open(os.path.join("data", "extracted_state.json"), "w", encoding="utf-8") as f:
        json.dump(extracted_data, f, indent=2, ensure_ascii=False)
        
    return extracted_data

if __name__ == "__main__":
    # Test
    extract_ui_state("https://white-cliff-0bca3ed00.1.azurestaticapps.net/", {"email": "admin@gmail.com", "password": "password"})
