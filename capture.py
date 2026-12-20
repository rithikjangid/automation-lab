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
    # Exercise the same real Python worker on a narrow touch viewport in dark mode.
    phone = browser.new_context(viewport={"width": 390, "height": 844},
                                is_mobile=True, has_touch=True, device_scale_factor=1,
                                color_scheme="light", reduced_motion="reduce")
    mobile = phone.new_page()
    for name, button in [("orders", "#batch"), ("routing", "#submit"), ("assistant", "#examples button:nth-child(2)")]:
        mobile.set_viewport_size({"width": 390, "height": 844})
        mobile.goto(f"http://127.0.0.1:{server.server_port}/{name}.html")
        mobile.locator("#status[data-ready]").wait_for(timeout=180000)
        mobile.get_by_role("button", name="Switch to dark theme").tap()
        assert mobile.locator("html").get_attribute("data-theme") == "dark"
        mobile.locator(button).tap()
        mobile.locator("#history .row").first.wait_for(timeout=30000)
        assert "interrupted" not in mobile.locator("#result").inner_text().lower()
        if name == "orders":
            assert mobile.locator("#history .row").count() == 6
            assert "Batch audit" in mobile.locator("#result").inner_text()
        elif name == "routing":
            mobile.get_by_role("button", name="Approve draft").tap()
            assert "Approved" in mobile.locator("#history").inner_text()
        else:
            assert "Handbook reference" in mobile.locator("#result").inner_text()
            mobile.locator("#tools button").first.tap()
            assert mobile.locator("#book").get_attribute("open") is not None
        # Check small phone layout after the results and controls are present.
        mobile.set_viewport_size({"width": 320, "height": 700})
        assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), f"{name}: dark-mode horizontal overflow"
        mobile.get_by_role("button", name="Switch to light theme").tap()
        assert mobile.locator("html").get_attribute("data-theme") == "light"
        assert mobile.locator("#history .row").count() > 0
        assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), f"{name}: light-mode horizontal overflow"
        print(f"{name}: dark/light phone-width functional check passed", flush=True)
    phone.close()
    browser.close()
server.shutdown()
(out / "summaries.json").write_text(json.dumps(summaries, ensure_ascii=False), encoding="utf8")
