from playwright.sync_api import sync_playwright
import os
with sync_playwright() as p:
    options={"headless":True}
    if os.getenv("CHROMIUM_EXECUTABLE"): options["executable_path"]=os.environ["CHROMIUM_EXECUTABLE"]
    browser=p.chromium.launch(**options)
    page=browser.new_page(viewport={"width":1440,"height":1000},accept_downloads=True)
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto(os.getenv("CLAIMSEARCH_URL","http://127.0.0.1:8000/"),wait_until="networkidle")
    page.get_by_role("button",name="Vitamin D deficiency affects bone health.").click()
    page.get_by_role("button",name="Makale ara",exact=True).last.click()
    page.locator(".paper").first.wait_for(timeout=60000)
    assert page.locator(".paper").count()==5
    assert "Vitamin D" in page.locator(".paper h3").first.inner_text()
    page.locator(".paper details summary").first.click()
    assert page.locator(".paper details").first.get_attribute("open") is not None
    page.get_by_role("button",name="＋ Kaydet").first.click()
    page.get_by_role("button",name="Kaydedilenler").click()
    assert page.locator("#saved-list .paper").count()==1
    page.get_by_role("button",name="Makale ara",exact=True).first.click()
    with page.expect_download() as d:
        page.get_by_role("button",name="CSV indir").click()
    assert d.value.suggested_filename=="claimsearch_results.csv"
    assert page.locator('label.method').count()==0
    page.locator("#query").fill("The world is flat")
    page.select_option("#source-language","en")
    page.locator("#search-btn").click()
    page.locator("#try-live").wait_for(timeout=60000)
    assert page.locator(".paper").count()==0
    page.get_by_role("button",name="Performans").click()
    page.locator("#metric-table tbody tr").first.wait_for()
    assert page.locator("#metric-table tbody tr").count()==3
    page.select_option("#metric-k","20")
    assert "96,62%" in page.locator("#metric-table").inner_text()
    page.set_viewport_size({"width":390,"height":844})
    page.get_by_role("button",name="Makale ara",exact=True).first.click()
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    assert not errors,errors
    print("PASS: browser search, abstract expansion, save, CSV, out-of-domain rejection, performance, mobile overflow; no page errors.")
    browser.close()
