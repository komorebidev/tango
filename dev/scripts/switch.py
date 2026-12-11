from playwright.sync_api import sync_playwright
import subprocess, time
def start(email):
    subprocess.run("pkill -f 'serve_acct.py 5071'", shell=True); time.sleep(1)
    subprocess.Popen(f"python3 /tmp/serve_acct.py 5071 {email} >/tmp/sa5071.log 2>&1", shell=True, cwd="/tmp"); time.sleep(3.5)
with sync_playwright() as p:
    br=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=br.new_context(viewport={"width":393,"height":852}, has_touch=True, is_mobile=True, device_scale_factor=2, service_workers="block")
    ctx.add_init_script("sessionStorage.setItem('tango-splash-seen','1')")
    pg=ctx.new_page()
    start("owner@example.com")
    pg.goto("http://127.0.0.1:5071/"); pg.wait_for_timeout(3000)
    pg.tap(".tg-deck[data-deck='stations']"); pg.wait_for_timeout(1500)
    print("owner stations line picker shown:", not pg.evaluate("document.getElementById('line-picker').classList.contains('hidden')"))
    keys=pg.evaluate("Object.keys(localStorage)"); print(keys)
    start("newbie@example.com")
    pg.goto("http://127.0.0.1:5071/"); pg.wait_for_timeout(3000)
    print("decks:", pg.evaluate("TangoAccount.decks().map(d=>[d.id,d.lineMode])"))
    print("activeDeckId", pg.evaluate("typeof activeDeckId!=='undefined'?activeDeckId:null"))
    pg.tap(".tg-deck"); pg.wait_for_timeout(1500)
    print("newbie line picker shown:", not pg.evaluate("document.getElementById('line-picker').classList.contains('hidden')"))
    pg.screenshot(path="/tmp/newbie.png")
    br.close()
