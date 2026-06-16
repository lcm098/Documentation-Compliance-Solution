# Documentation Compliance Agent

This project automatically verifies a live web application against official design and functional guidelines using an AI Agent.

## Setup Instructions

1. **Prerequisites:**
   - Python 3.10+
   - (Optional) [Ollama](https://ollama.com/) running locally with the `llama3` model for AI comparison without API keys.

2. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

3. **Provide Guidelines:**
   - Place the `WaiverPro User Guidelines.pdf` in the root folder.

## How to Run Each Stage

The pipeline is orchestrated by `main.py` which executes the four stages automatically:
```bash
python main.py
```

### The Pipeline

1. **Ingest & Parse (`parser.py`):** Reads the PDF and chunks text into structured rules.
2. **Extract (`extractor.py`):** Uses Playwright to navigate the live application, authenticate, extract DOM components, and capture screenshots.
3. **Compare (`agent.py`):** Sends the extracted UI state and rules to the local Ollama LLM. The LLM returns structured JSON identifying any discrepancies. (Includes a mock fallback if Ollama is not running).
4. **Report (`reporter.py`):** Compiles the output into a canonical format (`data/final_results.jsonl`) and generates a visual HTML report (`report.html`).

## Architectural Decisions & Tool Selection Justification

- **Extraction Approach (Playwright):** We chose Playwright over BeautifulSoup because the target is a modern web application requiring authentication, dynamic rendering, and interaction. Playwright easily handles the login flow and can capture full page and element-specific screenshots simultaneously.
- **LLM Agent (Ollama Local):** To satisfy the constraint of "not using any API" (like OpenAI/Anthropic), the agent uses an HTTP request to a local Ollama server. This provides complete privacy and zero cost while satisfying the RAG/Structured Prompting requirement. A fallback mock comparison is provided to ensure the pipeline still functions even if Ollama is unavailable.
- **Canonical Data Structure:** Stored as JSON Lines (JSONL) to allow streaming and easy appending of results.

## Known Limitations

- The PDF parsing is currently basic (splitting by length/newlines) and could be improved with semantic chunking or a local vector store (RAG) for larger guidelines.
- The element selector generation is simplified. Complex applications might require more robust CSS/XPath selection logic to avoid stale element references.
- Playwright extraction is hardcoded to the initial landing pages. A full implementation would spider the application by finding and clicking links recursively.

## What I Would Improve Next

- **Vector Database (RAG):** Integrate a local vector store (like FAISS or ChromaDB with local sentence-transformers) to only pass the most relevant guideline sections to the LLM.
- **Visual AI:** Use a local vision model (like `llava`) to visually compare the captured screenshots against design mockups, rather than just relying on text extraction.
