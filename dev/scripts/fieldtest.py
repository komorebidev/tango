from playwright.sync_api import sync_playwright
R=[]
def ok(n,c,e=""): R.append(c); print("PASS" if c else "FAIL", n, e)
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for scheme in ["light","dark"]:
        ctx=br.new_context(locale="ja-JP", viewport={"width":393,"height":852}, has_touch=True, is_mobile=True, device_scale_factor=2, color_scheme=scheme)
        errs=[]; pg=ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("http://127.0.0.1:5055/"); pg.wait_for_timeout(2500)
        pg.tap(".tg-deck[data-deck='main']"); pg.wait_for_timeout(1200)
        pg.tap(".mode-option[data-mode='reading']"); pg.tap(".level-button[data-size='10']"); pg.tap("#start-session"); pg.wait_for_timeout(500)
        target=pg.evaluate("kanaExpected[0]")
        ok(f"{scheme}: count shows length", pg.inner_text("#kana-count")==f"{len(target)} 文字", pg.inner_text("#kana-count"))
        pg.tap("#kana-input"); pg.keyboard.type(target[:-1]); pg.wait_for_timeout(200)
        ok(f"{scheme}: typing counter", pg.inner_text("#kana-count")==f"{len(target)-1} / {len(target)} 文字", pg.inner_text("#kana-count"))
        ok(f"{scheme}: input visible text", pg.evaluate("getComputedStyle(kanaInput).color")!="rgba(0, 0, 0, 0)")
        pg.screenshot(path=f"/tmp/field-{scheme}-typing.png")
        wrongch = "あ" if target[-1]!="あ" else "い"
        pg.keyboard.type(wrongch); pg.wait_for_timeout(100); pg.keyboard.press("Enter"); pg.wait_for_timeout(500)
        ok(f"{scheme}: wrong graded", pg.evaluate("kanaAnswer.classList.contains('is-wrong')") and pg.query_selector("#kana-mark .is-wrong") is not None)
        pg.screenshot(path=f"/tmp/field-{scheme}-wrong.png")
        pg.keyboard.press("Enter"); pg.wait_for_timeout(1500)
        # next card: type correct
        t2=pg.evaluate("kanaExpected[0]")
        ok(f"{scheme}: reset after next", pg.evaluate("!kanaAnswer.classList.contains('is-graded')") and pg.input_value("#kana-input")=="")
        pg.tap("#kana-input"); pg.keyboard.type(t2); pg.wait_for_timeout(150)
        ok(f"{scheme}: correct auto-checked", pg.evaluate("kanaAnswer.classList.contains('is-correct')"))
        pg.screenshot(path=f"/tmp/field-{scheme}-correct.png")
        ok(f"{scheme}: no errors", not errs, errs)
        ctx.close()
    br.close()
print("SUMMARY", sum(R), "/", len(R))
