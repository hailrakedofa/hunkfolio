"""Build an offline single-file app; Python 3.10+; no network or packages."""
from pathlib import Path
import json
base=Path(__file__).resolve().parent
text=(base/"src/template.html").read_text(encoding="utf-8")
demo=[(base/"examples"/f"revision-{i}.diff").read_text(encoding="utf-8") for i in (1,2)]
for tag,value in {"CSS":(base/"src/style.css").read_text(encoding="utf-8"),"CORE":(base/"src/core.js").read_text(encoding="utf-8"),"DEMO":"const HF_DEMO="+json.dumps(demo).replace("<","\\u003c")+";","APP":(base/"src/app.js").read_text(encoding="utf-8")}.items():
    marker="/*__"+tag+"__*/"
    if text.count(marker)!=1: raise ValueError("bad template: "+tag)
    text=text.replace(marker,value)
license_text=(base/"LICENSE").read_text(encoding="utf-8").strip()
text=text.replace("<!doctype html>","<!doctype html>\n<!--\n"+license_text+"\n-->")
(base/"Hunkfolio.html").write_text(text,encoding="utf-8",newline="\n")

