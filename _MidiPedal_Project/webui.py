"""Wi-Fi control panel.

Built on http.server rather than Flask so the pedal has no web framework to
install or keep patched -- and so `cgi` (removed in Python 3.13) is not needed,
the small amount of multipart parsing we require is done here.
"""

from __future__ import annotations

import json
import os
import tempfile
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Dict, List, Optional, Tuple

from . import router

MAX_UPLOAD = 8 * 1024 * 1024      # a MIDI file over 8 MB is not a MIDI file


def parse_multipart(body: bytes, boundary: bytes) -> List[Tuple[str, str, bytes]]:
    """Return [(field_name, filename, content)] for a multipart/form-data body."""
    out: List[Tuple[str, str, bytes]] = []
    sep = b"--" + boundary
    for part in body.split(sep):
        if not part or part in (b"--\r\n", b"--"):
            continue
        part = part.lstrip(b"\r\n")
        head, _, content = part.partition(b"\r\n\r\n")
        if not _:
            continue
        content = content[:-2] if content.endswith(b"\r\n") else content
        name = filename = ""
        for line in head.split(b"\r\n"):
            if line.lower().startswith(b"content-disposition:"):
                for token in line.decode("latin-1").split(";"):
                    token = token.strip()
                    if token.startswith("name="):
                        name = token[5:].strip('"')
                    elif token.startswith("filename="):
                        filename = token[9:].strip('"')
        if name:
            out.append((name, filename, content))
    return out


PAGE = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MIDI Pedal</title><style>
:root{--bg:#12141a;--card:#1c1f28;--line:#2c3040;--fg:#e7e9f0;--dim:#8a90a6;--accent:#5ad1a0}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);
font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;padding:16px}
h1{font-size:18px;margin:0 0 4px}.sub{color:var(--dim);font-size:13px;margin-bottom:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;
padding:14px;margin-bottom:14px}
.now{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.title{font-size:17px;font-weight:600;flex:1;min-width:140px}
button{background:var(--line);color:var(--fg);border:0;border-radius:7px;
padding:8px 13px;font-size:14px;cursor:pointer}
button:hover{background:#3a405a}button.pri{background:var(--accent);color:#0d1117;font-weight:600}
.bar{height:7px;background:var(--line);border-radius:4px;overflow:hidden;margin:12px 0 6px}
.bar>div{height:100%;background:var(--accent);width:0}
.times{display:flex;justify-content:space-between;color:var(--dim);font-size:12px}
ul{list-style:none;margin:0;padding:0}
li{display:flex;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid var(--line)}
li:last-child{border:0}li .n{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;
white-space:nowrap;cursor:pointer}li.on .n{color:var(--accent);font-weight:600}
li .m{color:var(--dim);font-size:12px;white-space:nowrap}
.drop{border:2px dashed var(--line);border-radius:10px;padding:22px;text-align:center;
color:var(--dim)}.drop.hot{border-color:var(--accent);color:var(--accent)}
label{display:block;color:var(--dim);font-size:12px;margin:10px 0 4px}
select,input[type=number]{background:var(--bg);color:var(--fg);border:1px solid var(--line);
border-radius:6px;padding:7px;width:100%}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
</style></head><body>
<h1>MIDI Pedal</h1><div class="sub" id="sub">connecting…</div>

<div class="card"><div class="now">
  <div class="title" id="song">—</div>
  <button onclick="tx('prev')">⏮</button>
  <button class="pri" id="pp" onclick="tx('toggle')">▶</button>
  <button onclick="tx('stop')">⏹</button>
  <button onclick="tx('next')">⏭</button>
  <button onclick="tx('panic')">panic</button>
</div>
<div class="bar"><div id="fill"></div></div>
<div class="times"><span id="pos">0:00</span><span id="meta"></span><span id="dur">0:00</span></div>
</div>

<div class="card"><strong>Song settings</strong><div class="grid">
<div><label>Routing</label><select id="mode" onchange="save()"></select></div>
<div><label>Split at channel</label><input type="number" id="split" min="1" max="15" onchange="save()"></div>
<div><label>Transpose (semitones)</label><input type="number" id="tr" min="-24" max="24" onchange="save()"></div>
<div><label>Tempo %</label><input type="number" id="rate" min="25" max="400" step="1" onchange="save()"></div>
<div><label>Clock out</label><select id="clock" onchange="save()">
<option value="0">off</option><option value="1">A</option>
<option value="2">B</option><option value="3">A + B</option></select></div>
<div><label>Loop</label><select id="loop" onchange="save()">
<option value="0">off</option><option value="1">on</option></select></div>
</div></div>

<div class="card"><strong>Setlist</strong><ul id="list"></ul></div>

<div class="card"><div class="drop" id="drop">
Drop .mid files here, or <button onclick="f.click()">choose files</button>
<input type="file" id="f" multiple accept=".mid,.midi,.smf" style="display:none"
 onchange="up(this.files)"></div></div>

<script>
const $=i=>document.getElementById(i); let cur="",busy=0;
const MODES=%%MODES%%;
MODES.forEach(m=>{const o=document.createElement('option');o.value=m[0];o.textContent=m[1];$('mode').appendChild(o)});
const t=s=>{s=Math.max(0,Math.round(s));return Math.floor(s/60)+':'+String(s%%60).padStart(2,'0')};
function tx(a){fetch('/api/transport',{method:'POST',body:JSON.stringify({action:a})}).then(poll)}
function play(f){fetch('/api/transport',{method:'POST',body:JSON.stringify({action:'load',file:f,play:true})}).then(poll)}
function del(f){if(confirm('Delete '+f+'?'))fetch('/api/delete',{method:'POST',body:JSON.stringify({file:f})}).then(poll)}
function mv(f,d){fetch('/api/move',{method:'POST',body:JSON.stringify({file:f,delta:d})}).then(poll)}
function save(){if(busy)return;fetch('/api/settings',{method:'POST',body:JSON.stringify({
 file:cur,mode:$('mode').value,split:+$('split').value,transpose:+$('tr').value,
 rate:+$('rate').value/100,clock_mask:+$('clock').value,loop:$('loop').value=='1'})}).then(poll)}
function up(files){const d=new FormData();for(const x of files)d.append('file',x);
 $('drop').textContent='uploading…';
 fetch('/api/upload',{method:'POST',body:d}).then(r=>r.json()).then(r=>{
  $('drop').innerHTML='Added '+r.added+' file(s). <button onclick="location.reload()">refresh</button>';poll()})}
const dz=$('drop');['dragover','dragleave','drop'].forEach(e=>dz.addEventListener(e,ev=>{
 ev.preventDefault();dz.classList.toggle('hot',e=='dragover');if(e=='drop')up(ev.dataTransfer.files)}));
function poll(){fetch('/api/status').then(r=>r.json()).then(s=>{
 $('sub').textContent=s.ports+'  ·  '+s.songs.length+' songs'+(s.temp?'  ·  CPU '+s.temp.toFixed(0)+'°C':'');
 $('song').textContent=s.player.song||'—';
 $('pp').textContent=s.player.state=='playing'?'⏸':'▶';
 $('pos').textContent=t(s.player.position);$('dur').textContent=t(s.player.duration);
 $('meta').textContent=s.player.bpm.toFixed(1)+' BPM';
 $('fill').style.width=(s.player.duration?100*s.player.position/s.player.duration:0)+'%%';
 const L=$('list');L.innerHTML='';
 s.songs.forEach(x=>{const li=document.createElement('li');if(x.file==s.current)li.className='on';
  li.innerHTML='<span class="n"></span><span class="m"></span>'+
   '<button>▲</button><button>▼</button><button>✕</button>';
  li.querySelector('.n').textContent=x.name;li.querySelector('.n').onclick=()=>play(x.file);
  li.querySelector('.m').textContent=x.duration_text+' · '+x.bpm+' BPM · ch '+
   (x.channels.map(c=>c+1).join(',')||'-');
  const b=li.querySelectorAll('button');b[0].onclick=()=>mv(x.file,-1);
  b[1].onclick=()=>mv(x.file,1);b[2].onclick=()=>del(x.file);L.appendChild(li)});
 const g=s.songs.find(x=>x.file==s.current);
 if(g&&g.file!=cur){cur=g.file;busy=1;$('mode').value=g.settings.routing.mode;
  $('split').value=g.settings.routing.split_channel;$('tr').value=g.settings.transpose;
  $('rate').value=Math.round(g.settings.rate*100);$('clock').value=g.settings.routing.clock_mask;
  $('loop').value=g.settings.loop?'1':'0';busy=0}
}).catch(()=>{$('sub').textContent='offline'})}
poll();setInterval(poll,700);
</script></body></html>"""


class _Handler(BaseHTTPRequestHandler):
    server_version = "midipedal/1.0"
    app = None                      # injected by WebServer

    def log_message(self, fmt, *args):
        pass                        # keep the journal clean

    # -- helpers ---------------------------------------------------------

    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(body)
        except BrokenPipeError:
            pass

    def _json(self, payload, code: int = 200) -> None:
        self._send(code, json.dumps(payload).encode(), "application/json")

    def _body(self) -> bytes:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > MAX_UPLOAD * 4:
            return b""
        return self.rfile.read(length)

    def _payload(self) -> Dict:
        try:
            return json.loads(self._body() or b"{}")
        except ValueError:
            return {}

    # -- routes ----------------------------------------------------------

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path == "/":
            modes = json.dumps([[m, router.MODE_LABELS[m]] for m in router.MODES])
            page = PAGE.replace("%%MODES%%", modes).replace("%%", "%")
            self._send(200, page.encode(), "text/html; charset=utf-8")
        elif path == "/api/status":
            self._json(self._status())
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        app = self.app
        if path == "/api/transport":
            self._transport(self._payload())
        elif path == "/api/settings":
            self._settings(self._payload())
        elif path == "/api/delete":
            data = self._payload()
            ok = app.library.delete(str(data.get("file", "")))
            if ok and not app.library.by_filename(app.current_filename):
                app.rescan()
            self._json({"ok": ok})
        elif path == "/api/move":
            data = self._payload()
            app.library.move(str(data.get("file", "")), int(data.get("delta", 0)))
            self._json({"ok": True})
        elif path == "/api/upload":
            self._json({"added": self._upload()})
        else:
            self._send(404, b"not found", "text/plain")

    # -- handlers --------------------------------------------------------

    def _status(self) -> Dict:
        app = self.app
        from .ui import cpu_temp
        return {
            "player": app.player.status(),
            "current": app.current_filename,
            "songs": [s.to_dict() for s in app.library.ordered()],
            "ports": ", ".join("OUT %s" % p.name for p in app.ports),
            "temp": cpu_temp(),
        }

    def _transport(self, data: Dict) -> None:
        app = self.app
        action = str(data.get("action", ""))
        if action == "toggle":
            app.player.toggle()
        elif action == "play":
            app.player.play()
        elif action == "stop":
            app.player.stop()
        elif action == "panic":
            app.player.panic()
        elif action == "next":
            app.next_song(autoplay=app.player.state == "playing", delta=1)
        elif action == "prev":
            app.next_song(autoplay=app.player.state == "playing", delta=-1)
        elif action == "seek":
            app.player.seek(float(data.get("position", 0.0)))
        elif action == "load":
            app.load_song(str(data.get("file", "")), autoplay=bool(data.get("play")))
        self._json({"ok": True, "player": app.player.status()})

    def _settings(self, data: Dict) -> None:
        app = self.app
        song = app.library.by_filename(str(data.get("file", "")))
        if not song:
            self._json({"ok": False, "error": "unknown song"}, 404)
            return
        s = song.settings
        mode = str(data.get("mode", s.routing.mode))
        if mode in router.MODES:
            s.routing.mode = mode
        try:
            s.routing.split_channel = max(1, min(15, int(data.get("split", s.routing.split_channel))))
            s.routing.clock_mask = int(data.get("clock_mask", s.routing.clock_mask)) & 0b111
            s.transpose = max(-24, min(24, int(data.get("transpose", s.transpose))))
            s.rate = max(0.25, min(4.0, float(data.get("rate", s.rate))))
            s.loop = bool(data.get("loop", s.loop))
        except (TypeError, ValueError):
            pass
        app.library.save_index()
        if song.filename == app.current_filename:
            app.reload_settings()
        self._json({"ok": True})

    def _upload(self) -> int:
        ctype = self.headers.get("Content-Type", "")
        if "boundary=" not in ctype:
            return 0
        boundary = ctype.split("boundary=", 1)[1].strip('"').encode("latin-1")
        added = 0
        for name, filename, content in parse_multipart(self._body(), boundary):
            if name != "file" or not filename or not content:
                continue
            if len(content) > MAX_UPLOAD or content[:4] != b"MThd":
                continue        # reject anything that isn't a Standard MIDI File
            fd, tmp = tempfile.mkstemp(suffix=".mid")
            try:
                with os.fdopen(fd, "wb") as fh:
                    fh.write(content)
                if self.app.library.add_file(tmp, filename):
                    added += 1
            finally:
                try:
                    os.remove(tmp)
                except OSError:
                    pass
        if added:
            self.app.library.save_index()
            self.app.ui.notify("+%d song%s" % (added, "" if added == 1 else "s"))
        return added


class WebServer:
    def __init__(self, app, port: int = 8080):
        handler = type("_BoundHandler", (_Handler,), {"app": app})
        self.httpd = ThreadingHTTPServer(("0.0.0.0", port), handler)
        self.httpd.daemon_threads = True
        self.thread: Optional[threading.Thread] = None
        self.port = port

    def start(self) -> None:
        self.thread = threading.Thread(target=self.httpd.serve_forever,
                                       name="webui", daemon=True)
        self.thread.start()
        print("midipedal: web UI on http://0.0.0.0:%d" % self.port)

    def stop(self) -> None:
        try:
            self.httpd.shutdown()
            self.httpd.server_close()
        except Exception:
            pass
