"""Offline acceptance checks for Hunkfolio 0.2's patch reader. No external data or services."""
import os, shutil, json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
BASE=Path(__file__).resolve().parents[1]
OUT=os.environ.get("HF_SCREEN_DIR")
def run():
 with sync_playwright() as w:
  b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium'))
  c=b.new_context(offline=True,viewport={"width":1280,"height":840},reduced_motion="reduce");p=c.new_page()
  errors=[];req=[]
  p.on("pageerror",lambda e:errors.append(str(e)));p.on("request",lambda r:req.append(r.url) if r.url.startswith(("http:","https:")) else None)
  p.goto((BASE/"Hunkfolio.html").as_uri());expect(p.locator("#storage")).to_have_text("Storage available")
  def shot(name):
   if OUT: Path(OUT).mkdir(parents=True,exist_ok=True);p.screenshot(path=str(Path(OUT)/(name+".png")))
  shot("home-desktop");p.set_viewport_size({"width":390,"height":844});shot("home-mobile");p.set_viewport_size({"width":1280,"height":840})
  expect(p.locator("#sampleCode")).to_contain_text("return 10");p.locator("#demo").click();p.locator("#demoNext").click()
  expect(p.locator("#queue .filehead")).to_have_count(3);expect(p.locator("#queue button")).to_have_count(4);expect(p.locator("#prevSection")).to_be_disabled()
  p.locator("#nextSection").click();expect(p.locator("#file")).to_have_text("src/search.js");expect(p.locator("#location")).to_contain_text("resultLimit");expect(p.locator("#lineCounts")).to_have_text("+1−1")
  p.locator("#diff").focus();p.keyboard.press("Alt+ArrowDown");expect(p.locator("#file")).to_have_text("ui/search.css");expect(p.locator("#diff")).to_be_focused();p.keyboard.press("Alt+ArrowUp");expect(p.locator("#location")).to_contain_text("resultLimit")
  p.locator("#diff").press("Tab");p.locator("#note").fill("This raises the cap from five to eight. Confirm the intended limit.");p.locator("[data-mark=follow]").click()
  expect(p.locator("#notestatus")).to_have_text("Saved on this device")
  if OUT:expect(p.locator("#toast")).to_be_empty(timeout=10000)
  p.locator("#file").evaluate("e=>e.focus()");shot("desk-desktop");p.set_viewport_size({"width":390,"height":844});expect(p.locator("#indexBody")).to_be_hidden();expect(p.locator("#file")).to_be_in_viewport()
  shot("desk-mobile");p.locator("#indexToggle").click();expect(p.locator("#indexBody")).to_be_visible();expect(p.locator("#indexToggle")).to_have_attribute("aria-expanded","true")
  p.locator("#queue button").last.click();expect(p.locator("#indexBody")).to_be_hidden();expect(p.locator("#file")).to_have_text("docs/usage.md");expect(p.locator("#file")).to_be_focused();expect(p.locator("#nextSection")).to_be_disabled()
  p.locator("#indexToggle").click();p.locator("#search").fill("no-such-xyz");expect(p.locator("#empty")).to_be_visible();p.locator("#clearSearch").click();expect(p.locator("#file")).to_have_text("src/search.js")
  p.set_viewport_size({"width":1280,"height":840});expect(p.locator("#indexToggle")).to_be_hidden();expect(p.locator("#indexBody")).to_be_visible();p.locator("#filter").select_option("follow");expect(p.locator("#queue button")).to_have_count(1);expect(p.locator("#prevSection")).to_be_disabled();expect(p.locator("#nextSection")).to_be_disabled()
  p.locator("#homeBtn").click();p.locator("#start").click();p.locator("#reviewName").fill("Wide code")
  line="x"*550;patch=f"diff --git a/wide b/wide\n--- a/wide\n+++ b/wide\n@@ -1 +1 @@ heading\n-{line}\n+{line}z\n"
  p.locator("#patch").fill(patch);p.locator("#importGo").click();p.set_viewport_size({"width":320,"height":768})
  overflow=lambda:p.locator("#diff").evaluate("e=>e.scrollWidth>e.clientWidth+1")
  assert overflow();p.locator("#wrapLines").check();assert not overflow();expect(p.locator("#diff")).to_contain_text(line+"z")
  for width in [320,360,390,600,700,701,768,920,1024,1280,1600]:
   p.set_viewport_size({"width":width,"height":840})
   assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"),width
   assert not overflow(),width
  p.locator("#wrapLines").uncheck();p.set_viewport_size({"width":390,"height":844});assert overflow();assert not errors,errors;assert not req,req
  mem=b.new_context(offline=True);mem.add_init_script("Object.defineProperty(window, 'indexedDB', {get(){throw Error('Unavailable')}})");q=mem.new_page();q.goto((BASE/"Hunkfolio.html").as_uri());expect(q.locator("#storage")).to_contain_text("Memory only");q.locator("#demo").click();q.locator("#note").fill("Offline draft");q.locator("[data-mark=follow]").click();expect(q.locator("#notestatus")).to_contain_text("Memory only")
  with q.expect_download() as d:q.locator("#backup").click()
  data=json.loads(d.value.path().read_text());assert "Offline draft" in json.dumps(data);mem.close()
  c.close();b.close();print("PASS · grouped section index, sample content, adjacent/filtered navigation, keyboard patch reading, accurate addition/deletion counts, narrow index and focus return, filter recovery, pre-wrap control + 11 viewport widths, no HTTP or JS errors.")
if __name__=="__main__":run()
