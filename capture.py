"""Capture real browser demos from a local checkout with Playwright."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
from playwright.sync_api import sync_playwright

out = Path("captures")
out.mkdir(exist_ok=True)
server = ThreadingHTTPServer(("127.0.0.1", 0), SimpleHTTPRequestHandler)
Thread(target=server.serve_forever, daemon=True).start()
summaries = {}
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1348, "height": 1180})
    for name, button in [("orders", "#batch"), ("routing", "#submit"), ("assistant", "#examples button:nth-child(2)")]:
        page.goto(f"http://127.0.0.1:{server.server_port}/{name}.html")
        page.locator("#status[data-ready]").wait_for(timeout=180000)
        page.locator(button).click()
        page.locator("#history .row").first.wait_for(timeout=30000)
        if name == "routing":
            page.get_by_role("button", name="Approve draft").click()
        if name == "orders":
            assert page.locator("#history .row").count() == 6
        assert "interrupted" not in page.locator("#result").inner_text().lower()
        assert page.locator("#history .row strong").first.inner_text() != "Request rejected"
        summaries[name] = page.locator(".hero p").inner_text()
        page.mouse.move(0, 0)
        page.evaluate("document.fonts.ready")
        rect = page.locator(".grid").bounding_box()
        page.screenshot(path=out / (name + ".jpg"), type="jpeg", quality=91,
                        clip=dict(x=rect["x"]-30,y=0,width=rect["width"]+60,
                                  height=rect["y"]+rect["height"]+20))
    browser.close()
server.shutdown()
(out / "summaries.json").write_text(json.dumps(summaries, ensure_ascii=False), encoding="utf8")
