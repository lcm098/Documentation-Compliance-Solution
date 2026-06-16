import os
from datetime import datetime
from jinja2 import Environment, FileSystemLoader, select_autoescape, Template

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Documentation Compliance Report</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f8f9fa; color: #343a40; margin: 0; padding: 20px; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; border-bottom: 2px solid #e9ecef; padding-bottom: 10px; }
        .summary { display: flex; gap: 20px; margin-bottom: 30px; }
        .stat-card { background: #e9ecef; padding: 15px; border-radius: 6px; flex: 1; text-align: center; }
        .stat-value { font-size: 24px; font-weight: bold; color: #007bff; }
        .discrepancy { color: #dc3545; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; table-layout: fixed; }
        th, td { padding: 12px; border: 1px solid #dee2e6; text-align: left; word-wrap: break-word; }
        th { background-color: #f1f3f5; }
        tr.flagged { background-color: #fff3f3; border-left: 4px solid #dc3545; }
        img.screenshot { max-width: 100%; height: auto; border: 1px solid #ccc; margin-top: 10px; cursor: pointer; }
        .disclaimer { margin-top: 40px; font-size: 12px; color: #6c757d; border-top: 1px solid #dee2e6; padding-top: 10px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Documentation Compliance Report</h1>
        <p>Generated at: {{ timestamp }}</p>
        
        <div class="summary">
            <div class="stat-card">
                <div class="stat-value">{{ total }}</div>
                <div>Elements Analyzed</div>
            </div>
            <div class="stat-card">
                <div class="stat-value discrepancy">{{ flagged }}</div>
                <div>Discrepancies Found</div>
            </div>
        </div>
        
        <h2>Discrepancies Details</h2>
        {% if flagged == 0 %}
            <p>No discrepancies found! The UI matches the guidelines.</p>
        {% else %}
            <table>
                <thead>
                    <tr>
                        <th style="width: 15%;">Location & Type</th>
                        <th style="width: 25%;">Actual Content</th>
                        <th style="width: 25%;">Expected Content & Reason</th>
                        <th style="width: 35%;">Visual Evidence</th>
                    </tr>
                </thead>
                <tbody>
                    {% for item in items %}
                        {% if item.discrepancy_flag %}
                        <tr class="flagged">
                            <td>
                                <strong>URL:</strong> <a href="{{ item.page_url }}">{{ item.page_url }}</a><br>
                                <strong>Type:</strong> {{ item.component_type }}<br>
                                <strong>Selector:</strong> <code>{{ item.component_selector }}</code>
                            </td>
                            <td>{{ item.actual_text_content }}</td>
                            <td>
                                <strong>Reason:</strong> {{ item.discrepancy_reason }}<br>
                                <strong>Expected:</strong> {{ item.expected_text_content }}<br>
                                <strong>Citation:</strong> <em>{{ item.guideline_reference }}</em>
                            </td>
                            <td>
                                {% if item.screenshot_path %}
                                    <a href="{{ item.screenshot_path }}" target="_blank">
                                        <img class="screenshot" src="{{ item.screenshot_path }}" alt="Screenshot" />
                                    </a>
                                {% else %}
                                    No screenshot available.
                                {% endif %}
                            </td>
                        </tr>
                        {% endif %}
                    {% endfor %}
                </tbody>
            </table>
        {% endif %}
        
        <div class="disclaimer">
            Disclaimer: This is an automated compliance check performed by an AI Agent, not a manual QA replacement.
        </div>
    </div>
</body>
</html>
"""

def generate_html_report(results: list[dict], output_path: str = "report.html"):
    """
    Generates an HTML report from the comparison results.
    """
    total = len(results)
    flagged = sum(1 for item in results if item.get("discrepancy_flag", False))
    
    template = Template(HTML_TEMPLATE)
    html_content = template.render(
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        total=total,
        flagged=flagged,
        items=results
    )
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    print(f"Report generated successfully at: {output_path}")
