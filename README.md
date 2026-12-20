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
