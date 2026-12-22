from playwright.sync_api import sync_playwright
import os
with sync_playwright() as p:
    options={"headless":True}
    if os.getenv("CHROMIUM_EXECUTABLE"):options["executable_path"]=os.environ["CHROMIUM_EXECUTABLE"]
    browser=p.chromium.launch(**options)
    page=browser.new_page(viewport={"width":1440,"height":900},accept_downloads=True)
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto(os.getenv("CLAIMSEARCH_URL","http://127.0.0.1:8000/"),wait_until="networkidle")
    page.wait_for_function("document.querySelector('#ui-language').options.length===15")
    codes=page.locator("#ui-language option").evaluate_all("xs=>xs.map(x=>x.value)")
    ui_titles=set()
    for code in codes:
        page.select_option("#ui-language",code)
        assert page.locator("#search-page h1").inner_text()
        ui_titles.add(page.locator("#search-page h1").inner_text())
        assert page.locator("html").get_attribute("dir")==("rtl" if code in ["ar","arz","ur"] else "ltr")
        page.set_viewport_size({"width":390,"height":844})
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth"),code
    assert len(ui_titles)>=14
    page.set_viewport_size({"width":1440,"height":900})
    page.select_option("#ui-language","tr")
    page.locator(".example").first.click()
    page.locator("#search-btn").click()
    page.locator(".paper").first.wait_for(timeout=60000)
    assert page.locator(".paper").count()==5
    paper=page.locator(".paper").first
    original=paper.locator("h3").inner_text()
    paper.locator(".translation-actions select").select_option("tr")
    if os.getenv("CLAIMSEARCH_MOCK_BROWSER_TRANSLATION")=="1":
        page.route("**/api/paper/*/translate",lambda route:route.fulfill(json={"language":"tr","title":"Örnek çeviri","abstract":"Örnek özet"}))
    paper.locator(".translation-actions button").first.click()
    page.wait_for_function("document.querySelector('.paper .translation-actions button:nth-of-type(2)').hidden===false",timeout=240000)
    assert paper.locator("h3").inner_text()!=original
    assert paper.locator("details").get_attribute("open") is not None
    paper.locator(".translation-actions button").nth(1).click()
    assert paper.locator("h3").inner_text()==original
    paper.locator("[data-save-id]").click()
    page.locator(".nav[data-page=saved]").click()
    assert page.locator("#saved-list .paper").count()==1
    page.locator(".nav[data-page=search]").click()
    with page.expect_download() as d:page.locator("#export").click()
    assert d.value.suggested_filename=="claimsearch_results.csv"
    page.locator(".nav[data-page=metrics]").click()
    page.locator("#metric-table tbody tr").first.wait_for()
    page.select_option("#metric-k","20")
    assert "96,62%" in page.locator("#metric-table").inner_text()
    page.select_option("#ui-language","ja")
    assert page.locator("#metrics-page h1").inner_text()=="モデル性能"
    assert not errors,errors
    print("PASS: 15 languages, RTL, mobile, query, translation/original UI, save, CSV, metrics",flush=True)
    browser.close()
