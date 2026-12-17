from flask import Flask, request, send_file, render_template_string
from pypdf import PdfReader, PdfWriter
from io import BytesIO
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024  # 500 MB total upload

PAGE = r"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>PDFusion — PDF Merger</title>
<style>
:root{color-scheme:dark;--bg:#090b12;--panel:#111522;--panel2:#171d2d;--line:#252d42;--muted:#929bb1;--text:#f4f6fc;--blue:#7c8cff;--cyan:#5de0d0;--red:#ff718b}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 50% -20%,#1d2850 0,transparent 55%),var(--bg);color:var(--text);font:15px/1.5 Inter,ui-sans-serif,system-ui,-apple-system,Segoe UI,sans-serif;min-height:100vh}
.wrap{max-width:980px;margin:0 auto;padding:48px 22px 70px}.top{display:flex;align-items:center;justify-content:space-between;margin-bottom:52px}.brand{display:flex;gap:11px;align-items:center;font-weight:750;letter-spacing:-.5px;font-size:18px}.logo{width:36px;height:36px;border-radius:11px;background:linear-gradient(135deg,var(--blue),#a58bff);display:grid;place-items:center;box-shadow:0 7px 24px #7887ff44}.logo svg{width:20px}.local{font-size:12px;color:#b8c3d9;border:1px solid var(--line);border-radius:99px;padding:7px 11px;display:flex;gap:7px;align-items:center}.dot{width:7px;height:7px;border-radius:50%;background:var(--cyan);box-shadow:0 0 10px var(--cyan)}
.hero{text-align:center;margin-bottom:34px}.eyebrow{color:var(--cyan);font-size:11px;font-weight:750;letter-spacing:2px;text-transform:uppercase}.hero h1{font-size:clamp(34px,6vw,54px);line-height:1.08;letter-spacing:-2px;margin:13px 0 12px}.hero h1 span{color:#9aa8ff}.hero p{color:var(--muted);margin:0;font-size:15px}
.workspace{background:linear-gradient(180deg,#141a2a,#101522);border:1px solid #29324a;border-radius:22px;padding:22px;box-shadow:0 25px 80px #0006}
.drop{border:1.5px dashed #465273;border-radius:16px;min-height:190px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:25px;transition:.2s;background:#0d1220;cursor:pointer}.drop.over{border-color:var(--cyan);background:#102329}.uploadicon{width:48px;height:48px;border-radius:15px;background:#222b48;color:#aeb8ff;display:grid;place-items:center;margin-bottom:13px}.uploadicon svg{width:23px}.drop strong{font-size:16px}.drop p{margin:5px 0 15px;color:var(--muted);font-size:13px}.pick{background:#e9edff;color:#171b2a;border:0;border-radius:9px;padding:10px 17px;font-weight:750;cursor:pointer}.hint{font-size:11px;color:#707b94;margin-top:12px}
.toolbar{display:flex;align-items:center;justify-content:space-between;margin:23px 2px 12px;gap:10px}.count{font-size:13px;color:var(--muted)}.count b{color:var(--text)}.clear{background:transparent;border:0;color:#aab3c8;cursor:pointer;font-size:12px}.clear:hover{color:var(--red)}
.filelist{display:flex;flex-direction:column;gap:8px}.empty{border:1px solid var(--line);border-radius:12px;padding:20px;text-align:center;color:#717d96;font-size:13px}
.file{display:flex;align-items:center;gap:12px;background:var(--panel2);border:1px solid #293149;border-radius:12px;padding:11px 13px;min-width:0}.grip{color:#65708b;cursor:grab;font-size:18px;user-select:none}.pdficon{width:36px;height:39px;flex:none;border-radius:8px;background:#34202c;color:#ff9cae;display:grid;place-items:center;font-size:10px;font-weight:850}.details{min-width:0;flex:1}.filename{font-size:13px;font-weight:650;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.meta{font-size:11px;color:var(--muted);margin-top:2px}.actions{display:flex;gap:5px}.iconbtn{width:30px;height:30px;border:1px solid #343d55;background:#1a2132;color:#aeb8cf;border-radius:8px;cursor:pointer}.iconbtn:hover{border-color:#7182ff;color:white}.iconbtn.remove:hover{color:var(--red);border-color:#9b4054}
.bottom{display:flex;align-items:center;justify-content:space-between;gap:15px;margin-top:22px;padding-top:20px;border-top:1px solid var(--line)}.orderhint{font-size:12px;color:var(--muted)}.merge{border:0;border-radius:11px;background:linear-gradient(110deg,#7889ff,#9b82f7);color:white;font-weight:800;padding:13px 22px;cursor:pointer;box-shadow:0 8px 25px #7889ff30;min-width:180px}.merge:disabled{opacity:.38;cursor:not-allowed;box-shadow:none}.merge:hover:not(:disabled){filter:brightness(1.1);transform:translateY(-1px)}
.privacy{text-align:center;color:#66718a;font-size:12px;margin:20px 0 0}.privacy span{color:#9ca8c3}.toast{display:none;margin-top:13px;padding:11px 13px;border-radius:10px;background:#351d29;color:#ffb5c2;font-size:13px}.toast.show{display:block}
footer{text-align:center;color:#56617a;font-size:11px;margin-top:32px}
@media(max-width:600px){.wrap{padding:25px 14px 45px}.top{margin-bottom:35px}.workspace{padding:13px}.bottom{align-items:stretch;flex-direction:column}.merge{width:100%}.orderhint{text-align:center}.local{font-size:10px}}
</style>
</head>
<body><main class="wrap">
<header class="top"><div class="brand"><div class="logo"><svg viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2"><path d="M7 3h7l5 5v13H7z"/><path d="M14 3v6h5M10 14h6M10 17h6"/></svg></div>PDFusion</div><div class="local"><i class="dot"></i> 100% local · Private</div></header>
<section class="hero"><div class="eyebrow">Simple PDF tools</div><h1>One PDF. <span>All together.</span></h1><p>Combine your documents in seconds. No account, no watermark, no cloud upload.</p></section>
<section class="workspace">
<div class="drop" id="drop"><div class="uploadicon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 16V4m-5 5 5-5 5 5"/><path d="M4 16v4h16v-4"/></svg></div><strong>Drop your PDFs here</strong><p>or choose files from your computer</p><button class="pick" type="button" id="browse">Choose PDF files</button><div class="hint">PDF files only · Up to 500 MB total</div></div>
<input id="files" type="file" accept="application/pdf,.pdf" multiple hidden>
<div class="toolbar"><div class="count"><b id="count">0 files</b> <span id="total"></span></div><button class="clear" id="clear" type="button">Clear all</button></div>
<div class="filelist" id="list"><div class="empty">Your selected PDFs will appear here.</div></div>
<div class="toast" id="toast"></div>
<div class="bottom"><div class="orderhint">↕ &nbsp;Drag files to change their order before merging.</div><button class="merge" id="merge" disabled>Merge PDFs <span>→</span></button></div>
</section>
<p class="privacy">🔒 <span>Your files stay on this computer.</span> They are processed by the app running on your device.</p>
<footer>PDFusion · Free and open for personal use</footer>
</main>
<script>
const input=document.getElementById('files'),drop=document.getElementById('drop'),list=document.getElementById('list'),count=document.getElementById('count'),total=document.getElementById('total'),merge=document.getElementById('merge'),toast=document.getElementById('toast');
let files=[],dragIndex=null;
const fmt=n=>n<1024*1024?(n/1024).toFixed(0)+' KB':(n/1048576).toFixed(1)+' MB';
function notify(t){toast.textContent=t;toast.classList.add('show');setTimeout(()=>toast.classList.remove('show'),4500)}
function add(incoming){let added=0;for(const f of incoming){if(!f.name.toLowerCase().endsWith('.pdf')&&f.type!=='application/pdf'){notify('Only PDF files are supported.');continue}if(files.some(x=>x.name===f.name&&x.size===f.size&&x.lastModified===f.lastModified))continue;files.push(f);added++}if(added)render()}
function render(){count.textContent=files.length+' file'+(files.length===1?'':'s');total.textContent=files.length?'· '+fmt(files.reduce((s,f)=>s+f.size,0))+' total':'';merge.disabled=files.length<2;list.innerHTML='';if(!files.length){list.innerHTML='<div class="empty">Your selected PDFs will appear here.</div>';return}
files.forEach((f,i)=>{let row=document.createElement('div');row.className='file';row.draggable=true;row.dataset.i=i;row.innerHTML=`<span class="grip" title="Drag to reorder">⠿</span><div class="pdficon">PDF</div><div class="details"><div class="filename"></div><div class="meta">${fmt(f.size)} · File ${i+1}</div></div><div class="actions"><button class="iconbtn" data-act="up" title="Move up">↑</button><button class="iconbtn" data-act="down" title="Move down">↓</button><button class="iconbtn remove" data-act="remove" title="Remove">×</button></div>`;row.querySelector('.filename').textContent=f.name;row.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{let a=b.dataset.act;if(a==='remove')files.splice(i,1);if(a==='up'&&i>0)[files[i-1],files[i]]=[files[i],files[i-1]];if(a==='down'&&i<files.length-1)[files[i+1],files[i]]=[files[i],files[i+1]];render()}));row.addEventListener('dragstart',e=>{dragIndex=i;e.dataTransfer.effectAllowed='move'});row.addEventListener('dragover',e=>{e.preventDefault()});row.addEventListener('drop',e=>{e.preventDefault();let to=Number(row.dataset.i);if(dragIndex!==null&&dragIndex!==to){let [m]=files.splice(dragIndex,1);files.splice(to,0,m);render()}});list.appendChild(row)})}
document.getElementById('browse').onclick=()=>input.click();drop.addEventListener('click',e=>{if(e.target.id!=='browse')input.click()});input.onchange=()=>{add(input.files);input.value=''};['dragenter','dragover'].forEach(ev=>drop.addEventListener(ev,e=>{e.preventDefault();drop.classList.add('over')}));['dragleave','drop'].forEach(ev=>drop.addEventListener(ev,e=>{e.preventDefault();drop.classList.remove('over')}));drop.addEventListener('drop',e=>add(e.dataTransfer.files));document.getElementById('clear').onclick=()=>{files=[];render()};
merge.onclick=async()=>{if(files.length<2)return;merge.disabled=true;merge.textContent='Merging…';let data=new FormData();files.forEach(f=>data.append('pdfs',f));try{let res=await fetch('/merge',{method:'POST',body:data});if(!res.ok){let d=await res.json().catch(()=>({error:'Could not merge these files.'}));throw Error(d.error||'Merge failed')}let blob=await res.blob(),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='merged.pdf';document.body.appendChild(a);a.click();a.remove();URL.revokeObjectURL(url);notify('Your merged PDF is ready.')}catch(e){notify(e.message)}finally{merge.disabled=files.length<2;merge.innerHTML='Merge PDFs <span>→</span>'}};
render();
</script></body></html>
"""

@app.get("/")
def home():
    return render_template_string(PAGE)

@app.post("/merge")
def merge():
    uploads = request.files.getlist("pdfs")
    if len(uploads) < 2:
        return {"error": "Please select at least two PDF files."}, 400
    writer = PdfWriter()
    try:
        for upload in uploads:
            if not upload.filename:
                continue
            name = secure_filename(upload.filename) or "document.pdf"
            if not name.lower().endswith(".pdf"):
                return {"error": f"{name} is not a PDF file."}, 400
            try:
                reader = PdfReader(upload.stream, strict=False)
                if reader.is_encrypted:
                    try:
                        reader.decrypt("")
                    except Exception:
                        return {"error": f"{name} is password-protected. Unlock it before merging."}, 400
                if len(reader.pages) == 0:
                    return {"error": f"{name} has no pages."}, 400
                writer.append(reader)
            except Exception:
                return {"error": f"Could not read {name}. It may be damaged or password-protected."}, 400
        output = BytesIO()
        writer.write(output)
        output.seek(0)
        return send_file(output, mimetype="application/pdf", as_attachment=True,
                         download_name="merged.pdf")
    except Exception:
        return {"error": "Something went wrong while merging the PDFs."}, 500

@app.errorhandler(413)
def too_large(_):
    return {"error": "The combined upload is larger than the 500 MB limit."}, 413

if __name__ == "__main__":
    print("\\nPDFusion is starting. Open http://127.0.0.1:5000 in your browser.\\n")
    app.run(host="127.0.0.1", port=5000, debug=False)
