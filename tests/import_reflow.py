"""Reproduce file import selection races and long-content layout; actual HTML, Chromium offline."""
import os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
BASE=Path(__file__).resolve().parents[1]
ONE=(BASE/"examples/revision-1.diff").read_text()
TWO=(BASE/"examples/revision-2.diff").read_text()
def run():
 with sync_playwright() as w:
  browser=w.chromium.launch(executable_path=os.getenv("CHROMIUM") or shutil.which("chromium"),headless=True)
  ctx=browser.new_context(offline=True,viewport={"width":1280,"height":840});p=ctx.new_page()
  errors=[];net=[]
  p.on("pageerror",lambda e:errors.append(str(e)))
  p.on("request",lambda r:net.append(r.url) if r.url.startswith(("http:","https:")) else None)
  p.goto((BASE/"Hunkfolio.html").as_uri())
  expect(p.locator("#storage")).to_have_text("Storage available")
  start=lambda:p.locator("#start").click()
  submit=p.locator("#importGo");patch=p.locator("#patch");picker=p.locator("#patchFile");err=p.locator("#dlgError")
  valid=lambda name,raw:picker.set_input_files({"name":name,"mimeType":"text/plain","buffer":raw.encode("utf-8")})
  start();expect(submit).to_be_disabled()
  valid("one.diff",ONE);expect(submit).to_be_enabled();expect(patch).to_have_value(ONE)
  picker.set_input_files({"name":"invalid.diff","mimeType":"text/plain","buffer":ONE.encode("utf-16")})
  expect(err).to_contain_text("UTF-8");expect(patch).to_have_value("");expect(submit).to_be_disabled()
  p.evaluate("document.getElementById('importGo').onclick()");expect(p.locator("#dialog")).to_be_visible()
  valid("one.diff",ONE);expect(submit).to_be_enabled()
  picker.dispatch_event("cancel");expect(submit).to_be_disabled();expect(patch).to_have_value("");expect(err).to_contain_text("No patch")
  valid("one.diff",ONE);expect(submit).to_be_enabled();submit.click();expect(p.locator("#name")).to_have_text("one")
  p.locator("#add").click();valid("one.diff",ONE);expect(err).to_contain_text("identical");expect(submit).to_be_disabled()
  valid("two.diff",TWO);expect(submit).to_be_enabled();valid("broken.diff","invalid patch");expect(submit).to_be_disabled();expect(err).to_contain_text("Expected")
  valid("two.diff",TWO);submit.click();expect(p.locator("#scope")).to_contain_text("4 sections")
  p.locator("#homeBtn").click();start();p.locator("#reviewName").fill("Async race")
  # Controlled delayed file reads simulate out-of-order resolution deterministically.
  p.evaluate("""async ([a,b])=>{const delayed=(name,value)=>{let release;const buffer=new TextEncoder().encode(value).buffer;return {file:{name,size:buffer.byteLength,arrayBuffer:()=>new Promise(r=>{release=()=>r(buffer)})},release:()=>release()};};let x=delayed('slow.diff',a),y=delayed('fast.diff',b);const q=takePatch(x.file),r=takePatch(y.file);if(!document.getElementById('importGo').disabled)throw Error('enabled while reading');y.release();await r;x.release();await q;}""",[ONE,TWO])
  expect(patch).to_have_value(TWO);expect(submit).to_be_enabled();submit.click();expect(p.locator("#scope")).to_contain_text("4 sections")
  p.locator("#homeBtn").click();start();p.locator("#reviewName").fill("Cancelled")
  p.evaluate("""async ([a,b])=>{const buffer=new TextEncoder().encode(a).buffer;let release;const q=takePatch({name:'slow.diff',size:buffer.byteLength,arrayBuffer:()=>new Promise(r=>release=()=>r(buffer))});const invalid=new Uint8Array([255,254,0,0]).buffer;await takePatch({name:'bad.diff',size:4,arrayBuffer:async()=>invalid});release();await q;}""",[ONE,TWO])
  expect(patch).to_have_value("");expect(submit).to_be_disabled();expect(err).to_contain_text("UTF-8")
  p.evaluate("""async a=>{const buffer=new TextEncoder().encode(a).buffer;let release;const q=takePatch({name:'slow.diff',size:buffer.byteLength,arrayBuffer:()=>new Promise(r=>release=()=>r(buffer))});document.getElementById('dialog').close();dialog('new');release();await q;}""",ONE)
  expect(patch).to_have_value("");expect(submit).to_be_disabled()
  p.locator("#reviewName").fill("Paste wins")
  p.evaluate("""async ([a,b])=>{const buffer=new TextEncoder().encode(a).buffer;let release;const q=takePatch({name:'slow.diff',size:buffer.byteLength,arrayBuffer:()=>new Promise(r=>release=()=>r(buffer))});const input=document.getElementById('patch');input.value=b;input.dispatchEvent(new Event('input'));release();await q;}""",[ONE,TWO])
  expect(patch).to_have_value(TWO);expect(submit).to_be_enabled();submit.click();expect(p.locator("#scope")).to_contain_text("4 sections")
  p.locator("#homeBtn").click();start();p.locator("#reviewName").fill("A"*120)
  fname="folder/"+("X"*1800)+".js";heading="function"+("Y"*2000);line="old"+("Z"*2300)
  data=f"diff --git a/{fname} b/{fname}\n--- a/{fname}\n+++ b/{fname}\n@@ -1 +1 @@ {heading}\n-{line}\n+{line}changed\n"
  patch.fill(data);expect(submit).to_be_enabled();submit.click()
  expect(p.locator("#file")).to_have_text(fname)
  # Long hunk headings and code must not cause page-wide overflow; code scrolls inside its region.
  def bounded():
   for width in (320,390,1280):
    p.set_viewport_size({"width":width,"height":844})
    sizes=p.evaluate("""()=>({page:document.documentElement.scrollWidth,view:innerWidth,code:document.getElementById('diff').scrollWidth,box:document.getElementById('diff').clientWidth})""")
    assert sizes["page"]<=sizes["view"],sizes
    assert sizes["code"]>sizes["box"],sizes
  bounded();p.locator("#note").fill("N"*3950);bounded()
  p.locator("#add").click();patch.fill(data.replace("+", "+", 1).replace("changed\n","different\n"));submit.click()
  p.locator("#unmatched summary").click();expect(p.locator("#orphans")).to_contain_text("N"*3950)
  bounded();p.locator("#homeBtn").click()
  for width in (320,390,1280):
   p.set_viewport_size({"width":width,"height":844});assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
  assert not errors,errors;assert not net,net
  print("PASS • valid→invalid/cancel/reselect; identical revision rejected; deterministic delayed-valid/newer-valid, delayed-valid/newer-invalid, close/reopen, and paste races; 320/390/1280px long path, hunk heading, note, orphan, code scroll and notebook list; offline")
  browser.close()
if __name__=="__main__":run()
