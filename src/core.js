/* Hunkfolio • exact review anchors. No dependencies, network or code execution. */
(function (host, factory) {
  const api=factory(); if(typeof module==="object"&&module.exports) module.exports=api; else host.HF=Object.freeze(api);
})(globalThis,function(){
  "use strict";
  const MAX=1200000, MAXREVS=12, MAXLINES=25000;
  const bad=s=>{throw new Error(s)},own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
  const plain=o=>o!==null && typeof o==="object"&&!Array.isArray(o);
  const cap=(s,n,label)=>typeof s==="string"&&s.length<=n?s:bad("Invalid "+label+".");
  function path(s) {
    if (!s.startsWith('"')) return s.replace(/\t$/,"");
    if (!s.endsWith('"')) bad("Unclosed quoted path.");
    const parts=[], en=new TextEncoder(); let raw="";
    const flush=()=>{if(raw){for(const n of en.encode(raw))parts.push(n);raw="";}};
    for(let p=1;p<s.length-1;p++){const c=s[p];if(c!=="\\"){raw+=c;continue;}
      flush();const v=s[++p], e={a:7,b:8,t:9,n:10,v:11,f:12,r:13,'"':34,"\\":92};
      if(own(e,v))parts.push(e[v]);else if(/^[0-7]{3}/.test(s.slice(p,p+3))){parts.push(parseInt(s.slice(p,p+3),8));p+=2;}else bad("Unsupported quoted path escape.");
    }flush();try{return new TextDecoder("utf-8",{fatal:true}).decode(new Uint8Array(parts))}catch{bad("Non-UTF-8 path. Export a UTF-8 patch.");}
  }
  function headerNames(h){
    const m=h.match(/^("(?:\\.|[^"\\])*"|a\/.*?) ("(?:\\.|[^"\\])*"|b\/.*)$/);
    if(!m)return null;return [path(m[1]),path(m[2])];
  }
  function parse(raw){
    cap(raw,MAX,"patch (maximum 1.2 million characters)");if(raw.includes("\0"))bad("This isn't a UTF-8 text patch.");
    if(!raw.trim())bad("Paste a non-empty Git diff.");
    const lines=raw.split("\n");if(lines.length>MAXLINES)bad("This patch exceeds 25,000 lines. Split it by file.");
    if(lines.at(-1)==="")lines.pop();
    const clean=s=>s.endsWith("\r")?s.slice(0,-1):s;
    const entries=[];let file=false,old=null,neu=null,meta=[],units=[],objects=[],gith="",hadContent=false;
    function finish(){
      if(!file)return;const names=headerNames(gith);
      if((old===null)!==(neu===null))bad("Incomplete ---/+++ path pair.");
      if(old===null||neu===null){if(!names)bad("Cannot determine file paths for "+gith);[old,neu]=names;}
      if(old!=="/dev/null"&&!old.startsWith("a/")||neu!=="/dev/null"&&!neu.startsWith("b/"))bad("Use Git's standard a/ and b/ path prefixes.");
      const left=old==="/dev/null"?null:old.slice(2),right=neu==="/dev/null"?null:neu.slice(2);
      if(!(left||right))bad("Empty file path.");
      const binary=meta.some(x=>x.startsWith("Binary files "));
      if(!units.length&&!meta.length)bad("File has neither a hunk nor reviewable metadata. Export a full Git diff.");
      if(meta.length)units.unshift({kind:binary?"binary":"meta",title:binary?"Binary change · inspect originals":"File operation",body:binary?[...meta,...objects]:meta.slice(),oldStart:null,newStart:null});
      for(const u of units){if(entries.length>=3000)bad("Too many review sections (limit 3,000).");entries.push({...u,left,right,file:right||left,idx:entries.length});}
    }
    for(let i=0;i<lines.length;){
      const l=clean(lines[i]);if(l.startsWith("diff --git ")){finish();file=true;gith=l.slice(11);old=null;neu=null;meta=[];units=[];objects=[];hadContent=false;i++;continue;}
      if(!file)bad("Expected 'diff --git'. Export a single revision with git diff, not a combined diff or email patch.");
      if(l.startsWith("@@ ")){
        const m=l.match(/^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(.*)$/);if(!m)bad("Malformed hunk header.");
        if(old===null||neu===null)bad("Hunk is missing its ---/+++ file headers.");
        let a=Number(m[2]??1),b=Number(m[4]??1),A=+m[1],B=+m[3];
        if(![a,b,A,B].every(Number.isSafeInteger)||a+b===0)bad("Invalid hunk coordinates.");
        const body=[];i++;while((a||b)&&i<lines.length){const t=lines[i++];if(clean(t)==="\\ No newline at end of file"&&body.length){body.push(t);continue;}
          if(![" ","+","-"].includes(t[0]))bad("Hunk ends before its line counts. Import a complete patch.");
          if(t[0]!=="+")a--;if(t[0]!=="-")b--;if(a<0||b<0)bad("Hunk line counts disagree with its body.");body.push(t);}
        if(a||b)bad("Truncated hunk: line counts disagree.");
        if(i<lines.length&&clean(lines[i])==="\\ No newline at end of file")body.push(lines[i++]);
        units.push({kind:"text",heading:m[5],title:m[5].trim()||"Code change",oldStart:A,newStart:B,body});hadContent=true;continue;}
      if(hadContent)bad("Unexpected material after hunk; import a complete single Git diff.");
      if(l.startsWith("--- "))old=path(l.slice(4).replace(/\t$/,""));
      else if(l.startsWith("+++ "))neu=path(l.slice(4).replace(/\t$/,""));
      else if(/^index [a-fA-F0-9]+\.\.[a-fA-F0-9]+(?: \d+)?$/.test(l))objects.push(l);
      else if(/^(?:old mode |new mode |new file mode |deleted file mode |similarity index |dissimilarity index |rename from |rename to |copy from |copy to |Binary files )/.test(l))meta.push(l);
      else if(l==="GIT binary patch")bad("Binary payload detected. Export without --binary; inspect binary originals separately.");
      else bad("Unsupported Git record: "+l.slice(0,90)+". Import a plain Git diff.");i++;}
    finish();if(!entries.length)bad("No reviewable sections found.");return entries;}
  const stamp=()=>new Date().toISOString(),mark=()=>({state:"todo",note:"",carried:false});
  const key=u=>JSON.stringify([u.left,u.right,u.kind,u.heading??u.title,u.body]);
  function groups(units){const m=new Map();for(const u of units){const k=key(u);if(!m.has(k))m.set(k,[]);m.get(k).push(u.idx);}return m;}
  function newReview(name,raw){name=cap(name,120,"review name").trim();if(!name)bad("Give this review a name.");
    const us=parse(raw);return {format:"hunkfolio-review",schema:1,name,revisions:[{raw,created:stamp(),marks:us.map(mark),retired:[],stats:null}]};}
  function next(review,raw){const prev=review.revisions.at(-1);if(raw===prev.raw)bad("This snapshot is identical to the current revision.");
    if(review.revisions.length>=MAXREVS)bad("12 revisions per notebook. Export this one and start a new notebook.");
    const old=parse(prev.raw),cur=parse(raw),a=groups(old),b=groups(cur),linked=new Set();let kept=0,amb=0;
    const marks=cur.map(u=>{const kk=key(u),os=a.get(kk),ns=b.get(kk);
      if(!os||u.kind==="binary")return mark();if(os.length!==1||ns.length!==1){amb++;return mark();}
      linked.add(os[0]);const m=prev.marks[os[0]];kept++;return {state:m.state,note:m.note,carried:true};});
    const retired=[...prev.retired,...old.filter(u=>!linked.has(u.idx)&&prev.marks[u.idx].note).map(u=>({file:u.file,title:u.title,line:u.newStart??u.oldStart,note:prev.marks[u.idx].note,state:prev.marks[u.idx].state,from:review.revisions.length}))];
    return {...review,revisions:[...review.revisions,{raw,created:stamp(),marks,retired,stats:{unchanged:kept,unmatched:cur.length-kept,ambiguous:amb}}]};}
  function check(input){
    if(!plain(input)||input.format!=="hunkfolio-review"||input.schema!==1||!Array.isArray(input.revisions)||!input.revisions.length||input.revisions.length>MAXREVS)bad("Not a supported Hunkfolio review backup.");
    let r;for(const [i,v] of input.revisions.entries()){if(!plain(v))bad("Invalid revision.");r=i?next(r,v.raw):newReview(input.name,v.raw);
      const c=r.revisions.at(-1);if(!Array.isArray(v.marks)||v.marks.length!==c.marks.length)bad("Mark count does not match patch.");
      c.created=typeof v.created==="string"&&/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{3})?Z$/.test(v.created)&&Number.isFinite(Date.parse(v.created))?v.created:c.created;
      c.marks=v.marks.map((m,j)=>{if(!plain(m)||!["todo","read","follow"].includes(m.state))bad("Invalid mark.");return {state:m.state,note:cap(m.note,4000,"note"),carried:c.marks[j].carried};});}
    return r;}
  function report(r,ri=r.revisions.length-1){const clean=s=>String(s).replace(/[\x00-\x1f\x7f\r\n]+/g," ").replace(/([\\\x60*_{}\[\]()<>#!|~])/g,"\\$1");
    const v=r.revisions[ri],us=parse(v.raw),ms=v.marks,rows=["# "+clean(r.name),"","Review notes · revision "+(ri+1),"",ms.filter(x=>x.state==="read").length+" read / "+us.length+" sections · "+ms.filter(x=>x.state==="follow").length+" follow-up","","Patch bodies are omitted. Notes and paths may contain private information.",""];
    for(const u of us){const m=ms[u.idx];if(!m.note&&m.state!=="follow")continue;rows.push("- **"+(m.state==="follow"?"Follow up":m.state==="read"?"Read":"To review")+"** · "+clean(u.file)+(u.newStart!==null?":"+u.newStart:"")+": "+clean(m.note||"(no note)"));}
    if(v.retired.length){rows.push("","## Notes with no exact match in this revision","");for(const n of v.retired)rows.push("- "+clean(n.file)+": "+clean(n.note));}
    return rows.join("\n")+"\n";}
  return {parse,newReview,next,check,report,MAX};
});
