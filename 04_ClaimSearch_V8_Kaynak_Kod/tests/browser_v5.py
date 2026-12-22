"""Chromium smoke test. Search provider responses are mocked; accounts use real server."""
import os, secrets
from playwright.sync_api import sync_playwright, expect
username="test_"+secrets.token_hex(5)
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path=os.getenv("CHROMIUM_EXECUTABLE") or None,args=["--no-sandbox","--disable-dev-shm-usage"])
    context=browser.new_context(viewport={"width":1440,"height":900})
    page=context.new_page();errors=[]
    page.on("pageerror",lambda err:errors.append(str(err)))
    doc={"doc_id":4983,"title":"Microstructural development of human newborn cerebral white matter","abstract":"Example scientific abstract","score":0.82,"rank":1}
    web={"doc_id":"live-fixture","title":"Vitamin D and bone health","abstract":"Example online paper","providers":["openalex"],"year":"2025","score":0.82,"rank":1}
    page.route("**/api/search/site",lambda r:r.fulfill(json={"groups":{"site":[doc]},"translated_query":"Vitamin D","query":"Vitamin D"}))
    page.route("**/api/live/search",lambda r:r.fulfill(json={"groups":{"live":[web]},"cache_state":"live","translated_query":"Vitamin D","query":"Vitamin D"}))
    page.goto(os.getenv("CLAIMSEARCH_URL","http://127.0.0.1:8000/"),wait_until="networkidle")
    expect(page.locator("#ui-language option")).to_have_count(199)
    page.locator("#query").fill("Vitamin D");page.locator("#source-language").select_option("en");page.locator("#search-btn").click()
    expect(page.locator("#local-panel .paper")).to_have_count(1)
    page.locator("#web-tab").click();expect(page.locator("#web-panel .paper")).to_be_visible();expect(page.locator("#local-panel")).not_to_be_visible()
    page.locator("#local-tab").click();page.locator("#local-panel [data-save-id]").click();expect(page.locator("#account-dialog")).to_be_visible()
    page.locator("#register-switch").click();page.locator("#username").fill(username);page.locator("#display").fill("Browser User");page.locator("#password").fill("browser-test-password-123")
    page.locator("#auth-submit").click();expect(page.locator("#new-code")).not_to_be_empty(timeout=10000)
    code=page.locator("#new-code").inner_text();page.locator("#code-done").click()
    expect(page.locator("#local-panel [data-save-id]")).to_contain_text("Kaydedildi")
    page.locator('[data-page="saved"]').click();expect(page.locator("#saved-list .paper")).to_have_count(1)
    second=context.new_page();second.goto(page.url,wait_until="networkidle");second.locator('[data-page="saved"]').click();expect(second.locator("#saved-list .paper")).to_have_count(1)
    expect(page.locator("html")).to_have_attribute("data-theme","ocean");page.locator("#account-open").click();page.locator("#profile-settings").click();expect(page.locator("#settings-dialog")).to_be_visible();page.locator("#theme").select_option("dark");expect(page.locator("html")).to_have_attribute("data-theme","dark")
    page.locator("#ui-language").select_option("en");expect(page.locator("html")).to_have_attribute("lang","en")
    page.locator("#settings-dialog [data-close]").click()
    page.locator('[data-page="search"]').click();page.locator("#suggest-open").click();page.locator("#suggest-detail").fill("A new paper request");page.locator("#suggest-form button[type=submit]").click()
    expect(page.locator("#suggest-status")).to_contain_text("pending review")
    page.locator("#suggest-dialog [data-close]").click()
    page.locator("#account-open").click();expect(page.locator("#my-requests")).to_contain_text("Vitamin D");page.locator("#logout").click()
    page.locator("#account-open").click();page.locator("#reset-switch").click();page.locator("#username").fill(username);page.locator("#recovery").fill(code);page.locator("#password").fill("reset-password-1234");page.locator("#auth-submit").click();expect(page.locator("#new-code")).not_to_be_empty();page.locator("#code-done").click()
    page.locator('[data-page="saved"]').click();expect(page.locator("#saved-list .paper")).to_have_count(1)
    page.locator('[data-page="metrics"]').click();expect(page.locator("#metric-body tr")).to_have_count(3)
    page.locator('[data-page="search"]').click();page.set_viewport_size({"width":390,"height":844});assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert not errors,errors
    if os.getenv("V5_SCREENSHOT"):page.screenshot(path=os.environ["V5_SCREENSHOT"],full_page=True)
    print("PASS: dual tabs, account-required save, recovery reset, cross-tab persistence, settings, theme, language, requests, metrics, mobile; no page errors.")
    browser.close()
