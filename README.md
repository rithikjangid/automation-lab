# Automation lab

Three browser-accessible Python demos for sample shop data. Start with [the lab](https://rithikjangid.github.io/automation-lab/).

| Interactive app | Original project |
|---|---|
| [Delivery fee checks](https://rithikjangid.github.io/automation-lab/orders.html) | [Order verification](https://github.com/rithikjangid/automated-order-verification) |
| [Customer enquiry routing](https://rithikjangid.github.io/automation-lab/routing.html) | [Enquiry classifier](https://github.com/rithikjangid/customer-enquiry-automation) |
| [Product and policy questions](https://rithikjangid.github.io/automation-lab/assistant.html) | [Product assistant](https://github.com/rithikjangid/product-policy-assistant) |

## GitHub Pages mode

GitHub Pages serves static files. A dedicated worker loads Pyodide 0.29.3, FastAPI, SQLite or scikit-learn from jsDelivr. The original application logic runs in Python using asynchronous route functions and HTTPX ASGI transport inside the tab. Browser package versions differ from the native Python requirements. Data is held only for this page session. Reload to start over.

Sample input stays in the tab. Use a modern browser and allow the initial runtime download. The default assistant uses the handbook, without Ollama. The n8n files are downloadable integrations, not running n8n instances. GitHub Pages does not receive webhooks.

## Optional server mode

server.py provides the same three forms and network endpoints on one Python host. It uses a temporary SQLite database and isolates sample orders with a one-hour HTTPS cookie. The free Render blueprint is included as configuration. Use only sample inputs. To run the downloadable workflows separately, replace the local address in each HTTP Request node with the deployed API origin, retain the path and preserve the session cookie for retries. Do not expose a public n8n editor.

## Demo walkthrough

- **Orders** — Select **Audit 6 sample orders**. Four unique orders include three fee errors totalling ₹120 in absolute discrepancies. An exact retry is ignored, and the last changed request returns HTTP 409. Clear removes visible history only. It does not reset SQLite.
- **Enquiries** — Route a tracking message, edit its reply and approve the draft locally. Compare it with a mixed request. Similarity bars show match strength, not probabilities. Approval and escalation are simulated in this tab. Nothing is sent.
- **Handbook** — Ask about scarf care, follow the source to S03 and search for returns. An unsupported warranty question should prompt a handoff.

The last 50 checks on each page can be reopened or exported to JSON. Exports include the inputs and any edited drafts. Use only fictional data.

Run `python -m unittest test_lab` after installing the dependencies to check the Python API behavior behind these scenarios.

## Automatic portfolio previews

Every push to main runs Portfolio previews. It loads the three real apps locally in Chrome and publishes screenshots and the intro paragraphs from the demo pages to the separate portfolio-previews branch. Keep your public demo URLs unchanged. Update the intro paragraph in each demo when its purpose changes. The portfolio reads those summaries and images automatically. LinkedIn uses stable workflow covers and direct links.

If you change form selectors or sample order, update capture.py as well. For a failed refresh, check the Actions log and rerun the workflow when ready. Failed builds leave previous images intact.
