from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome"); errs=[]; ai_calls=[]
    pg=br.new_page(viewport={"width":390,"height":844})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
    pg.on("request", lambda r: ai_calls.append(r.url) if ("/generate" in r.url or "/jisho" in r.url) else None)
    pg.goto("http://127.0.0.1:5055/add-vocabulary"); pg.wait_for_timeout(400)
    for btn in ["#manual-button","#generate-button","#jisho-button"]:
        pg.fill("#word-input","意思表示"); pg.click(btn); pg.wait_for_timeout(500)
        print(btn, "->", pg.inner_text("#generate-status"), "| preview shown:", pg.is_visible("#preview-section") if pg.query_selector("#preview-section") else "?")
    print("AI/Jisho requests made:", ai_calls)
    pg.fill("#word-input","新しい単語"); pg.click("#manual-button"); pg.wait_for_timeout(500)
    print("new word manual -> status:", repr(pg.inner_text("#generate-status")), "| save status:", pg.inner_text("#save-status")[:40])
    pg.screenshot(path="/tmp/preview/dup-check.png", clip={"x":0,"y":0,"width":390,"height":620})
    print("errors", errs); br.close()
