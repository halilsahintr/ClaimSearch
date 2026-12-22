"""Real SciFact models in Chromium; online route is isolated/mocked for deterministic UI check."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from claimsearch.engine import ROOT

def main():
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.getenv("CHROMIUM_EXECUTABLE") or None,args=["--no-sandbox","--disable-dev-shm-usage"])
        context=browser.new_context(viewport={"width":1440,"height":900},accept_downloads=True)
        page=context.new_page(); errors=[]; live=[]
        page.on("pageerror",lambda err:errors.append(str(err)))
        def online(route):
            live.append(route.request.post_data_json)
            route.fulfill(json={"groups":{"live":[]},"cache_state":"offline_fallback","provider_errors":{"test":"simulated unavailable"}})
        page.route("**/api/live/search",online)
        page.goto(os.getenv("CLAIMSEARCH_URL","http://127.0.0.1:8000/"),wait_until="networkidle")
        expect(page.locator("#source-language option")).to_have_count(199)
        page.locator("#source-language").select_option("en")
        page.locator("#query").fill("Albendazole is used to treat lymphatic filariasis.")
        page.locator("#method").select_option("smart")
        page.locator("#search-btn").click()
        expect(page.locator('[data-alternative="bm25"]')).to_be_visible(timeout=60000)
        expect(page.locator('[data-alternative="semantic"]')).to_be_visible()
        expect(page.locator("#local-panel .paper")).to_have_count(0)
        page.screenshot(path=str(ROOT/"results/v8_empty_smart.png"),full_page=True)
        page.locator('[data-alternative="bm25"]').click()
        expect(page.locator("#local-panel .paper")).to_have_count(5,timeout=60000)
        expect(page.locator("#local-panel")).to_contain_text("filtrelenmemiş")
        assert len(live)==1,live
        expect(page.locator("#method")).to_have_value("bm25")
        page.screenshot(path=str(ROOT/"results/v8_broadened_bm25.png"),full_page=True)
        with page.expect_download() as d: page.locator("#export").click()
        assert d.value.suggested_filename=="claimsearch_local.csv"
        page.locator("#query").fill("Vitamin D deficiency affects bone health.")
        page.locator("#method").select_option("semantic")
        page.locator("#search-btn").click()
        expect(page.locator("#local-panel .paper")).to_have_count(5,timeout=60000)
        expect(page.locator("#local-panel")).to_contain_text("filtrelenmemiş")
        page.set_viewport_size({"width":390,"height":844})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        assert not errors,errors
        print("PASS: real strict empty, explicit BM25 recovery without repeating live query, raw disclosure, CSV download, real MiniLM, mobile layout; no JS page errors.")
        browser.close()
if __name__=="__main__":main()
