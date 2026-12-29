"""Optional UI acceptance test: pip install playwright, and provide Chromium in PATH.
Uses test-only browser storage and strictly local files. Source installation not needed for end users.
"""
from pathlib import Path
import os,tempfile,shutil,json
from playwright.sync_api import sync_playwright,expect
base=Path(__file__).resolve().parents[1]
def run():
 with tempfile.TemporaryDirectory(prefix="hf-e2e-") as tmp, sync_playwright() as w:
  browser=w.chromium.launch(executable_path=os.getenv("CHROMIUM") or shutil.which("chromium") or shutil.which("google-chrome"),headless=True)
  context=browser.new_context(accept_downloads=True,offline=True,viewport={"width":1280,"height":840})
  p=context.new_page();errors=[];net=[]
  p.on("pageerror",lambda e:errors.append(str(e)));p.on("request",lambda r:net.append(r.url) if r.url.startswith(("http:","https:")) else None)
  url=(base/"Hunkfolio.html").as_uri();p.goto(url);expect(p.locator("#storage")).to_have_text("Storage available")
  p.locator("#demo").click();expect(p.locator("#progress")).to_have_text("1 / 3 read")
  p.locator("#demoNext").click();expect(p.locator("#progress")).to_have_text("1 / 4 read");expect(p.locator("#summary")).to_contain_text("2 exact")
  p.locator("#unmatched summary").click();expect(p.locator("#orphans")).to_contain_text("short-query limit")
  p.locator("#filter").select_option("fresh");expect(p.locator("#queue button")).to_have_count(2)
  p.locator("#queue button").last.click();p.locator("#note").fill("Explain the ranking in the release notes.");p.locator("[data-mark=follow]").click()
  p.locator("#filter").select_option("follow");expect(p.locator("#queue button")).to_have_count(1)
  p.locator("#search").fill("RELEASE NOTES");expect(p.locator("#queue button")).to_have_count(1)
  p.locator("#search").fill("does not match");expect(p.locator("#empty")).to_be_visible();p.locator("#search").fill("")
  expect(p.locator("#notestatus")).to_have_text("Saved on this device");p.reload();p.locator("#notebooks button").first.click()
  expect(p.locator("#file")).to_have_text("docs/usage.md");expect(p.locator("#note")).to_have_value("Explain the ranking in the release notes.")
  p.locator("#revision").select_option("0");expect(p.locator("#note")).to_have_attribute("readonly","");expect(p.locator("[data-mark=read]")).to_be_disabled();p.locator("#revision").select_option("1")
  with p.expect_download() as d:p.locator("#handoff").click()
  notes=Path(tmp)/"notes.md";d.value.save_as(notes);content=notes.read_text();assert "Explain the ranking" in content and "title.toLowerCase" not in content
  with p.expect_download() as d:p.locator("#backup").click()
  backup=Path(tmp)/"review.json";d.value.save_as(backup);assert len(json.loads(backup.read_text())["revisions"])==2
  p.locator("#homeBtn").click();p.locator("#backupFile").set_input_files(backup);expect(p.locator("#scope")).to_contain_text("4 sections")
  p.locator("#homeBtn").click();expect(p.locator("#notebooks button")).to_have_count(2)
  p.locator("#start").click();p.locator("#reviewName").fill("My diff");p.locator("#patch").fill("not a patch");expect(p.locator("#importGo")).to_be_disabled();expect(p.locator("#dlgError")).to_contain_text("Expected")
  p.locator("#patchFile").set_input_files(base/"examples/revision-1.diff");p.locator("#importGo").click();expect(p.locator("#name")).to_have_text("My diff")
  p.locator("#add").click();p.locator("#patchFile").set_input_files(base/"examples/revision-2.diff");p.locator("#importGo").click();expect(p.locator("#summary")).to_contain_text("2 exact")
  p.set_viewport_size({"width":390,"height":844});expect(p.locator("#next")).to_be_visible();assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
  p.locator("#manage").click();p.locator("#newName").fill("Ranking QA");p.locator("#rename").click();expect(p.locator("#name")).to_have_text("Ranking QA");p.locator("#manage").click();p.locator("#manageForm summary").click();p.locator("#deleteBook").click();expect(p.locator("#notebooks button")).to_have_count(2);p.locator("#notebooks button").first.click()
  p.locator("#help").click();expect(p.locator("#guideText")).to_contain_text("not approval");p.keyboard.press("Escape");expect(p.locator("#dialog")).not_to_be_visible()
  p.set_viewport_size({"width":1280,"height":840});p.locator("#homeBtn").click();p.locator("#notebooks button").filter(has_text="Search ranking").first.click()
  p.locator("#filter").select_option("all");p.locator("#queue button").nth(1).focus();p.keyboard.press("Enter");expect(p.locator("#queue button").nth(1)).to_be_focused();p.keyboard.press("Tab");expect(p.locator("#queue button").nth(2)).to_be_focused();p.locator("#queue button").first.click();p.locator("#unmatched").evaluate("e=>e.open=false")
  if os.getenv("HF_SCREENSHOT"):
   expect(p.locator("#toast")).to_be_empty(timeout=10000);p.screenshot(path=os.environ["HF_SCREENSHOT"],type="jpeg",quality=82)
  # Isolated stale-tab test. Preserve the first tab's edit, signal the conflict in the second tab.
  expect(p.locator("#notestatus")).to_have_text("Saved on this device");q=context.new_page();q.goto(url);q.locator("#notebooks button").filter(has_text="Search ranking").first.click()
  p.locator("#note").fill("First tab edit");p.locator("[data-mark=read]").click();expect(p.locator("#notestatus")).to_have_text("Saved on this device")
  q.locator("#note").fill("Stale edit");q.locator("[data-mark=follow]").click();expect(q.locator("#storage")).to_contain_text("Not saved")
  expect(q.locator("#note")).to_have_attribute("readonly","");expect(q.locator("#add")).to_be_disabled();expect(q.locator("[data-mark=read]")).to_be_disabled();expect(q.locator("#note")).to_have_value("Stale edit")
  assert not errors,errors
  assert not net,net
  print("PASS • Chromium",browser.version,"· offline file opened, two review rounds, search/queue, orphan note, progress, persistence/resume, history read-only, downloads, restore-as-copy, malformed and real diff imports, mobile layout, help keyboard dismissal, concurrent tab collision, no page exceptions or HTTP(S) requests.")
  context.close();browser.close()
if __name__=="__main__":run()

