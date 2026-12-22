"""Chromium UI smoke test using deterministic live-provider fixtures."""
import os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    opt={"headless":True}
    if os.getenv("CHROMIUM_EXECUTABLE"): opt["executable_path"]=os.environ["CHROMIUM_EXECUTABLE"]
    browser=p.chromium.launch(**opt)
    page=browser.new_page(viewport={"width":1280,"height":800},accept_downloads=True)
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    reqs=[]
    def route(r):
        payload=r.request.post_data_json
        reqs.append(payload)
        mode=payload["mode"]
        row={"doc_id":"live-abc","title":"Vitamin D study","abstract":"Example abstract","providers":["openalex","pubmed"],"url":"https://pubmed.ncbi.nlm.nih.gov/123/","year":"2025","rank":1,"score":0.02,"source_language":"en"}
        r.fulfill(json={"method":mode,"groups":{mode:[row]},"elapsed_ms":1,"corpus_size":1,"source_language":"en","translated_query":"Vitamin D","cache_state":"live" if mode=="live" else "cached","provider_errors":{"semantic_scholar":"HTTP 429"} if mode=="live" else {}})
    page.route("**/api/live/search",route)
    page.goto("http://127.0.0.1:8000/",wait_until="networkidle")
    page.wait_for_function("document.querySelector('#ui-language').options.length===15")
    page.select_option("#ui-language","tr")
    page.select_option("#source-language","en")
    page.locator("#query").fill("Vitamin D")
    page.select_option("#collection-mode","live")
    assert page.locator("#refresh-live").is_visible()
    page.locator("#search-btn").click()
    page.locator(".paper").first.wait_for()
    assert "OpenAlex" in page.locator(".paper").first.inner_text()
    assert "429" in page.locator("#live-status").inner_text()
    assert not reqs[-1]["refresh"]
    page.locator("#refresh-live").click()
    page.wait_for_function("document.querySelector('#refresh-live').disabled===false")
    assert reqs[-1]["refresh"]
    page.select_option("#collection-mode","cached")
    assert not page.locator("#refresh-live").is_visible()
    page.locator("#search-btn").click()
    page.wait_for_function("document.querySelector('#search-btn').disabled===false")
    assert reqs[-1]["mode"]=="cached"
    page.select_option("#ui-language","ja")
    assert page.locator("#collection-mode option[value=live]").inner_text()=="オンライン文献"
    page.set_viewport_size({"width":390,"height":844})
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert not errors,errors
    browser.close()
    print("PASS: Live/cached mode, refresh flag, provider error, localization, mobile layout")
