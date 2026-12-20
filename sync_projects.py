"""Import only the public demo inputs from the three independent projects."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

PROJECTS = {
    "orders": "automated-order-verification",
    "routing": "customer-enquiry-automation",
    "assistant": "product-policy-assistant",
}
BASE = "https://rithikjangid.github.io/automation-lab/"
NOTICE = "Use fictional data. Python runs in this tab and may take a minute or more to load. Reloading resets the session."


def read(root, filename):
    path = root / filename
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected regular file {path}")
    return path.read_text(encoding="utf8")


def convert(key, root):
    workflow = "order-workflow.json" if key == "orders" else "workflow.json"
    files = {
        key + ".css": read(root, "project.css"),
        key + ".js": read(root, "project.js"),
        key + "-workflow.json": read(root, workflow),
    }
    json.loads(files[key + "-workflow.json"])
    if key == "routing":
        files["examples.csv"] = read(root, "examples.csv")
    if key == "assistant":
        files["shop.txt"] = read(root, "shop.md")
    py = read(root, "app.py").split("# Standalone web assets")[0].rstrip() + "\n"
    py = py.replace('"index.html"', f'"{key}.html"').replace('"shop.md"', '"shop.txt"')
    # Pyodide cannot run FastAPI's synchronous endpoints in a thread pool.
    py = re.sub(r"^([ \t]*)def (receive|handle|ask)\(", r"\1async def \2(", py, flags=re.M)
    compile(py, key + ".py", "exec")
    files[key + ".py"] = py
    page = read(root, "index.html")
    digest = hashlib.sha256()
    for text in [page, *files.values(), read(Path("."), "client.js"), read(Path("."), "engine.js")]:
        digest.update(text.encode())
    version = digest.hexdigest()[:12]
    page, count = re.subn(
        r"<!-- standalone start -->.*?<!-- standalone end -->",
        f'<script src="client.js?v={version}"></script>', page, flags=re.S)
    if count != 1 or 'data-engine="server"' not in page:
        raise ValueError(f"{key}: missing standalone markers or engine attribute")
    page = page.replace('data-engine="server"', 'data-engine="browser"')
    page = page.replace(f'href="{BASE}"', 'href="./"')
    for item in PROJECTS:
        page = page.replace(f'href="{BASE}{item}.html"', f'href="{item}.html"')
    for ext in ["js", "css"]:
        page = page.replace(f'"project.{ext}"', f'"{key}.{ext}?v={version}"')
    page = page.replace(f'href="{workflow}"', f'href="{key}-workflow.json?v={version}"')
    files[key + ".html"] = re.sub(r'(<p id="notice">).*?</p>', r"\g<1>" + NOTICE + "</p>", page)
    return files


def build():
    generated = {}
    for key, repo in PROJECTS.items():
        with TemporaryDirectory() as dest:
            if len(sys.argv) == 2:
                root = Path(sys.argv[1]) / key
            else:
                root = Path(dest)
                subprocess.run(["git", "clone", "--quiet", "--depth=1", "--branch=main",
                                "https://github.com/rithikjangid/" + repo + ".git", dest],
                               check=True, timeout=90)
                print(repo, subprocess.check_output(["git", "-C", dest, "rev-parse", "HEAD"],
                                                    text=True).strip())
            generated.update(convert(key, root))
    for name, content in generated.items():
        Path(name).write_text(content, encoding="utf8")
    return sorted(generated)


if __name__ == "__main__":
    for name in build():
        print(name)
