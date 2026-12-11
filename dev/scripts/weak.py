from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome"); errs=[]
    pg=br.new_page(viewport={"width":390,"height":844}); pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("http://127.0.0.1:5055/?deck=weak"); pg.wait_for_timeout(2500)
    print("empty: weak hidden", pg.evaluate("weakDeckButton.classList.contains('hidden')"), "home shown", not pg.evaluate("deckSection.classList.contains('hidden')"), "levels hidden", pg.evaluate("levelSection.classList.contains('hidden')"), "error hidden", pg.evaluate("errorMessage.classList.contains('hidden')"), "main loaded", pg.evaluate("originalDeck.length")>0)
    pg.evaluate("switchVocabularyDeck('weak')"); pg.wait_for_timeout(300)
    print("direct call blocked", pg.evaluate("activeDeckId"))
    pg.goto("http://127.0.0.1:5055/stats"); pg.wait_for_timeout(800)
    print("stats 練習する hidden", pg.evaluate("document.getElementById('weak-practice').classList.contains('hidden')"))
    print("errors", errs); br.close()
