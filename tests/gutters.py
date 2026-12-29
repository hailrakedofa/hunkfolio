"""Regression: real text ranges remain separated at large offsets, including later rows."""
import os, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

BASE = Path(__file__).resolve().parents[1]
OUT = os.environ.get("HF_SCREEN_DIR")
LONG = "x" * 560
PATCH = (
    "diff --git a/offsets.txt b/offsets.txt\n--- a/offsets.txt\n+++ b/offsets.txt\n"
    "@@ -3999,3 +3999,3 @@ four digit coordinates\n leading context\n-"
    + LONG + "\n+" + LONG + "z\n trailing context\n"
    "@@ -100015,2 +100015,2 @@ six digit coordinates\n leading context\n-"
    + LONG + "\n+" + LONG + "z\n"
    "@@ -9759,250 +999759,250 @@ digit growth beyond first page\n"
    + "".join(" retained row %s\n" % i for i in range(249))
    + "-before\n+after\n"
)

# Range boxes measure the text itself, not just the cell border.
MEASURE = """e => {
  const rects = n => {
    const range = document.createRange(); range.selectNodeContents(n);
    return [...range.getClientRects()];
  };
  let errors = [], both = 0;
  const rows = [...e.querySelectorAll('.line')];
  for (const row of rows) {
    const [old, newer, code] = row.children;
    const oldRects = rects(old), newRects = rects(newer), codeRects = rects(code);
    const cells = [old, newer];
    for (const [i, rs] of [oldRects,newRects].entries()) {
      const cell = cells[i].getBoundingClientRect();
      for (const r of rs) if(r.left < cell.left - .2 || r.right > cell.right + .2)
        errors.push('number outside its cell: '+cells[i].textContent);
    }
    if (oldRects.length && newRects.length) both++;
    const glyphRight = Math.max(-Infinity,...oldRects.map(r=>r.right),...newRects.map(r=>r.right));
    const firstCode = Math.min(Infinity,...codeRects.map(r=>r.left));
    if (oldRects.length && newRects.length && oldRects[0].right >= newRects[0].left)
      errors.push('two coordinates overlap: '+old.textContent+' / '+newer.textContent);
    if (glyphRight >= firstCode && codeRects.length)
      errors.push('coordinate overlaps code: '+row.textContent.slice(0,40));
  }
  return {errors,both,tracks:getComputedStyle(rows[0]).gridTemplateColumns.split(' ').slice(0,2),
          codeScroll: e.scrollWidth>e.clientWidth+1,
          count: rows.length, pageScroll: document.documentElement.scrollWidth>innerWidth};
}"""

def run():
    with sync_playwright() as w:
        browser = w.chromium.launch(executable_path=os.getenv("CHROMIUM") or shutil.which("chromium"))
        context = browser.new_context(offline=True,viewport={"width":1280,"height":840})
        p=context.new_page();errors=[];requests=[]
        p.on("pageerror",lambda e: errors.append(str(e)))
        p.on("request",lambda r:requests.append(r.url) if r.url.startswith(("http:","https:")) else None)
        p.goto((BASE/"Hunkfolio.html").as_uri())
        p.locator("#start").click();p.locator("#reviewName").fill("Large line coordinates")
        p.locator("#patch").fill(PATCH);p.locator("#importGo").click()
        checks = 0
        for section, first in enumerate([("3999","3999"),("100015","100015"),("9759","999759")]):
            if section:
                p.locator("#nextSection").click()
            nums=p.locator("#diff .line").first.locator(".num")
            expect(nums.nth(0)).to_have_text(first[0]);expect(nums.nth(1)).to_have_text(first[1])
            for width in (320,390,1280):
                p.set_viewport_size({"width":width,"height":840})
                for wrap in (False,True):
                    p.locator("#wrapLines").set_checked(wrap)
                    result=p.locator("#diff").evaluate(MEASURE)
                    assert result["both"] and not result["errors"], (section,width,wrap,result["errors"][:5])
                    assert not result["pageScroll"], (section,width,wrap)
                    if section<2:
                        assert result["codeScroll"] != wrap,(section,width,wrap)
                    checks+=1
                    if OUT and section==1 and width==390:
                        p.locator("#file").evaluate("e=>e.focus()")
                        expect(p.locator("#toast")).to_be_empty(timeout=10000)
                        p.screenshot(path=str(Path(OUT)/("gutters-six-digit-"+("wrap" if wrap else "scroll")+".png")))
            if section==2:
                # All rows, even the undisplayed tail, must influence gutter sizing.
                before = p.locator("#diff").evaluate(MEASURE)
                assert before["count"] == 240
                p.locator("#moreCode").click()
                last = p.locator("#diff .line").last.locator(".num")
                expect(last.nth(1)).to_have_text("1000008")
                for width in (320,390,1280):
                    p.set_viewport_size({"width":width,"height":840})
                    for wrap in (False,True):
                        p.locator("#wrapLines").set_checked(wrap)
                        after=p.locator("#diff").evaluate(MEASURE)
                        assert after["count"]==251 and not after["errors"] and not after["pageScroll"],(width,wrap,after)
                        checks+=1
                p.locator("#wrapLines").check()
                assert before["tracks"]==p.locator("#diff").evaluate(MEASURE)["tracks"]
        assert not errors and not requests,(errors,requests)
        print(f"PASS · {checks} actual Chromium coordinate/text geometry cases; 4/6-digit offsets, asymmetric growth beyond pagination, wrapped and unwrapped code; no page overflow/errors/network.")
        browser.close()
if __name__=="__main__":run()
