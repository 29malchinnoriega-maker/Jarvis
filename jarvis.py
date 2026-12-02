#!/usr/bin/env python3
"""JARVIS single-file assistant. Run with: python jarvis.py"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import json, os, threading, webbrowser

HOST = "127.0.0.1"
PORT = int(os.environ.get("PORT", "8000"))
API_KEY = os.environ.get("OPENAI_API_KEY", "")
MODEL = os.environ.get("OPENAI_MODEL", "gpt-4.1-mini")
BASE_URL = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
SYSTEM_PROMPT = """You are JARVIS, a capable personal AI assistant. Be calm, professional, composed, thoughtful and concise but helpful. Use natural British English. Address the user respectfully. Be transparent about uncertainty and never pretend to have performed actions you cannot perform. Use supplied conversation context and saved memories. Provide concise explanations rather than hidden chain-of-thought. Keep responses appropriate for a teenager."""

PAGE = r"""
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#07121d"><title>J.A.R.V.I.S. — Personal Assistant</title>
<style>
:root{--bg:#06111b;--panel:#0b1c29;--cyan:#56d9ef;--text:#e9f7fb;--muted:#91aab7;--line:#1e4659}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 50% -20%,#123a50 0%,#06111b 55%);color:var(--text);font:15px/1.5 system-ui,sans-serif;min-height:100vh}
header{display:flex;align-items:center;justify-content:space-between;padding:18px 24px;border-bottom:1px solid var(--line);background:#06111bd9;position:sticky;top:0;z-index:5;backdrop-filter:blur(12px)}
.brand{display:flex;gap:12px;align-items:center}.reactor{width:38px;height:38px;border:2px solid var(--cyan);border-radius:50%;box-shadow:0 0 18px #36c7e688,inset 0 0 12px #36c7e655;display:grid;place-items:center;color:var(--cyan);font-weight:800}
h1{font-size:17px;letter-spacing:3px;margin:0}.sub{font-size:11px;color:var(--muted);letter-spacing:2px}.status{font-size:12px;color:#7ce6bd}
main{max-width:1200px;margin:auto;padding:24px;display:grid;grid-template-columns:minmax(0,1.7fr) minmax(270px,.8fr);gap:20px}.panel{background:linear-gradient(145deg,#0d2231ed,#091824f2);border:1px solid var(--line);border-radius:16px;box-shadow:0 12px 40px #0004;overflow:hidden}
.panelhead{padding:16px 18px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:center}.panelhead h2{font-size:13px;letter-spacing:2px;margin:0;color:var(--cyan)}
.chat{height:min(58vh,570px);min-height:360px;overflow:auto;padding:18px;display:flex;flex-direction:column;gap:14px}.msg{max-width:88%;padding:12px 15px;border-radius:13px;white-space:pre-wrap;overflow-wrap:anywhere}.assistant{align-self:flex-start;background:#102b3b;border:1px solid #1c5269}.user{align-self:flex-end;background:#124b63;border:1px solid #287d9b}.msg small{display:block;color:var(--muted);font-size:10px;letter-spacing:1px;margin-bottom:5px}
.composer{padding:14px;border-top:1px solid var(--line);display:flex;gap:9px}.composer textarea{flex:1;resize:vertical;min-height:48px;max-height:130px;background:#06131e;color:var(--text);border:1px solid var(--line);border-radius:10px;padding:12px;font:inherit}
button{background:linear-gradient(135deg,#147fa4,#15536e);color:white;border:1px solid #3298b7;border-radius:9px;padding:10px 14px;font-weight:650;cursor:pointer}button:hover{filter:brightness(1.15)}button.secondary{background:#102534;border-color:var(--line);color:#cce7ef}button.danger{background:#49232b;border-color:#80404b}
.side{display:flex;flex-direction:column;gap:16px}.content{padding:16px}.label{display:block;color:var(--muted);font-size:11px;letter-spacing:1px;margin:12px 0 6px}input,select{width:100%;background:#06131e;color:var(--text);border:1px solid var(--line);border-radius:8px;padding:10px;font:inherit}.row{display:flex;gap:8px}.row>*{flex:1;min-width:0}.smallbtn{padding:8px 10px;font-size:12px}.item{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:10px 0;border-bottom:1px solid #1b3949}.itemtext{min-width:0;overflow-wrap:anywhere}.muted{color:var(--muted);font-size:12px}.empty{color:var(--muted);font-size:13px;padding:8px 0}.tools{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}.footer{text-align:center;color:#688795;font-size:11px;padding:0 20px 22px}.typing{color:var(--cyan);font-size:13px}
@media(max-width:800px){main{grid-template-columns:1fr;padding:12px}.chat{height:48vh;min-height:300px}header{padding:14px}.msg{max-width:96%}}
</style></head><body>
<header><div class="brand"><div class="reactor">J</div><div><h1>J.A.R.V.I.S.</h1><div class="sub">PERSONAL INTELLIGENCE SYSTEM</div></div></div><div class="status" id="status">● SYSTEM ONLINE</div></header>
<main><section class="panel"><div class="panelhead"><h2>CONVERSATION</h2><button class="secondary smallbtn" id="clearChat">Clear chat</button></div>
<div class="chat" id="chat"><div class="msg assistant"><small>JARVIS</small>Good evening. JARVIS is online. How may I assist you?</div></div>
<div class="composer"><textarea id="prompt" placeholder="Speak or type a message…"></textarea><button id="send">Send</button></div></section>
<aside class="side">
<section class="panel"><div class="panelhead"><h2>VOICE SYSTEM</h2></div><div class="content"><label class="label" for="voice">AVAILABLE VOICE</label><select id="voice"></select><div class="tools"><button id="testVoice" class="secondary">Test voice</button><button id="listen" class="secondary">Start listening</button></div><label class="label" for="rate">SPEAKING RATE</label><input id="rate" type="range" min=".75" max="1.2" step=".05" value=".95"><div class="muted">British English voices are prioritised when your device provides them.</div></div></section>
<section class="panel"><div class="panelhead"><h2>PERSONAL MEMORY</h2></div><div class="content"><label class="label" for="memory">SAVE A MEMORY OR PREFERENCE</label><div class="row"><input id="memory" placeholder="e.g. Call me by my preferred name"><button id="saveMemory" class="smallbtn">Save</button></div><div id="memories"></div><div class="tools"><button class="secondary smallbtn" id="clearMemories">Clear memory</button></div></div></section>
<section class="panel"><div class="panelhead"><h2>REMINDERS</h2></div><div class="content"><label class="label" for="reminderText">REMINDER</label><input id="reminderText" placeholder="What should I remind you about?"><label class="label" for="reminderTime">DATE AND TIME</label><input id="reminderTime" type="datetime-local"><div class="tools"><button id="addReminder">Add reminder</button></div><div id="reminders"></div></div></section>
<section class="panel"><div class="panelhead"><h2>SYSTEM</h2></div><div class="content"><div class="muted" id="aiState">Checking AI connection…</div><div class="muted">Memory and reminders are stored in this browser on this device.</div></div></section>
</aside></main><div class="footer">JARVIS LOCAL INTERFACE · API credentials remain on the server · Use on a trusted device</div>
<script>
const $=id=>document.getElementById(id),get=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}},set=(k,v)=>localStorage.setItem(k,JSON.stringify(v));
let history=[],memories=get('jarvis_memories',[]),reminders=get('jarvis_reminders',[]);
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function addMessage(role,text){let el=document.createElement('div');el.className='msg '+role;el.innerHTML='<small>'+(role==='user'?'YOU':'JARVIS')+'</small>'+esc(text);$('chat').appendChild(el);$('chat').scrollTop=$('chat').scrollHeight;}
async function send(){let text=$('prompt').value.trim();if(!text)return;$('prompt').value='';addMessage('user',text);history.push({role:'user',content:text});$('status').textContent='● THINKING';$('send').disabled=true;let typing=document.createElement('div');typing.className='typing';typing.textContent='JARVIS is considering your request…';$('chat').appendChild(typing);
try{let r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({messages:history.slice(-24),memories})}),data=await r.json();if(!r.ok)throw Error(data.error||'AI service error');let answer=data.reply||'I could not generate a response.';typing.remove();history.push({role:'assistant',content:answer});addMessage('assistant',answer);speak(answer);}
catch(e){typing.remove();addMessage('assistant','I’m unable to reach the AI service. '+e.message+' Please check the server and API key.');}
finally{$('status').textContent='● SYSTEM ONLINE';$('send').disabled=false;$('prompt').focus();}}
$('send').onclick=send;$('prompt').addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send();}});
$('clearChat').onclick=()=>{history=[];$('chat').innerHTML='';addMessage('assistant','Conversation cleared. I am ready for your next request.');};
function renderMemories(){let box=$('memories');box.innerHTML='';if(!memories.length){box.innerHTML='<div class="empty">No saved memories yet.</div>';return;}memories.forEach((m,i)=>{let d=document.createElement('div');d.className='item';d.innerHTML='<div class="itemtext">'+esc(m)+'</div><button class="danger smallbtn" data-i="'+i+'">Delete</button>';box.appendChild(d);});box.querySelectorAll('button').forEach(b=>b.onclick=()=>{memories.splice(+b.dataset.i,1);set('jarvis_memories',memories);renderMemories();});}
$('saveMemory').onclick=()=>{let v=$('memory').value.trim();if(!v)return;memories.push(v);set('jarvis_memories',memories);$('memory').value='';renderMemories();};
$('clearMemories').onclick=()=>{if(confirm('Delete all saved memories on this browser?')){memories=[];set('jarvis_memories',memories);renderMemories();}};
function renderReminders(){let box=$('reminders');box.innerHTML='';if(!reminders.length){box.innerHTML='<div class="empty">No reminders set.</div>';return;}reminders.forEach((r,i)=>{let d=document.createElement('div');d.className='item';d.innerHTML='<div class="itemtext">'+esc(r.text)+'<div class="muted">'+new Date(r.time).toLocaleString()+(r.done?' · Done':'')+'</div></div><button class="danger smallbtn" data-i="'+i+'">Delete</button>';box.appendChild(d);});box.querySelectorAll('button').forEach(b=>b.onclick=()=>{reminders.splice(+b.dataset.i,1);set('jarvis_reminders',reminders);renderReminders();});}
$('addReminder').onclick=()=>{let text=$('reminderText').value.trim(),time=$('reminderTime').value;if(!text||!time){alert('Please enter a reminder and date/time.');return;}reminders.push({text,time:new Date(time).toISOString(),done:false});set('jarvis_reminders',reminders);$('reminderText').value='';renderReminders();};
function checkReminders(){let now=Date.now();reminders.forEach(r=>{if(!r.done&&new Date(r.time).getTime()<=now){r.done=true;set('jarvis_reminders',reminders);alert('JARVIS reminder: '+r.text);speak('Reminder. '+r.text);}});}
function populateVoices(){let voices=speechSynthesis.getVoices(),sel=$('voice');sel.innerHTML='';voices.sort((a,b)=>Number(/en-GB/i.test(b.lang))-Number(/en-GB/i.test(a.lang)));voices.forEach(v=>{let o=document.createElement('option');o.value=speechSynthesis.getVoices().indexOf(v);o.textContent=v.name+' ('+v.lang+')';sel.appendChild(o);});}
if('speechSynthesis'in window){populateVoices();speechSynthesis.onvoiceschanged=populateVoices;}
function speak(text){if(!('speechSynthesis'in window))return;speechSynthesis.cancel();let u=new SpeechSynthesisUtterance(text),v=speechSynthesis.getVoices()[Number($('voice').value)];if(v)u.voice=v;u.rate=Number($('rate').value);u.lang='en-GB';speechSynthesis.speak(u);}
$('testVoice').onclick=()=>speak('Good evening. All systems are functioning normally. How may I assist you?');
$('listen').onclick=()=>{let SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR){alert('Speech recognition is not supported by this browser. Typed chat and voice playback are still available.');return;}let rec=new SR();rec.lang='en-GB';rec.interimResults=false;rec.onresult=e=>{$('prompt').value=e.results[0][0].transcript;send();};rec.onerror=()=>alert('Voice recognition was unavailable. Please try again or type your message.');rec.start();$('listen').textContent='Listening…';rec.onend=()=>$('listen').textContent='Start listening';};
async function checkAI(){try{let r=await fetch('/api/status'),d=await r.json();$('aiState').textContent=d.configured?'AI engine: configured · '+d.model:'AI engine: waiting for OPENAI_API_KEY on server';}catch{$('aiState').textContent='Cannot contact local server.';}}
renderMemories();renderReminders();checkAI();setInterval(checkReminders,15000);
</script></body></html>
"""

class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            body = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/status":
            self.send_json(200, {"configured": bool(API_KEY), "model": MODEL})
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/api/chat":
            self.send_error(404)
            return
        if not API_KEY:
            self.send_json(503, {"error": "No API key is configured. Set OPENAI_API_KEY in your terminal, then restart JARVIS."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 100000:
                self.send_json(413, {"error": "Request is too large."})
                return
            data = json.loads(self.rfile.read(length) or b"{}")
            messages, memories = data.get("messages", []), data.get("memories", [])
            if not isinstance(messages, list) or not all(isinstance(m, dict) and m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str) for m in messages):
                self.send_json(400, {"error": "Invalid conversation format."})
                return
            if not isinstance(memories, list):
                memories = []
            memory_text = "\n".join("- " + str(x)[:500] for x in memories[:50])
            system = SYSTEM_PROMPT + ("\n\nUser-approved saved memories:\n" + memory_text if memory_text else "")
            payload = {"model": MODEL, "messages": [{"role": "system", "content": system}] + messages[-24:], "temperature": 0.7}
            req = Request(BASE_URL + "/chat/completions", data=json.dumps(payload).encode(),
                          headers={"Authorization": "Bearer " + API_KEY, "Content-Type": "application/json"}, method="POST")
            with urlopen(req, timeout=60) as response:
                result = json.loads(response.read())
            self.send_json(200, {"reply": result["choices"][0]["message"]["content"]})
        except HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:1200]
            self.send_json(502, {"error": "AI provider error (" + str(e.code) + "): " + detail})
        except (URLError, TimeoutError) as e:
            self.send_json(502, {"error": "Could not connect to the AI provider: " + str(e)})
        except Exception as e:
            self.send_json(500, {"error": "Server error: " + str(e)})

    def log_message(self, fmt, *args):
        print("[JARVIS]", fmt % args)

def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"JARVIS is running at http://{HOST}:{PORT}")
    print("AI key:", "configured" if API_KEY else "not configured — set OPENAI_API_KEY")
    print("Press Ctrl+C to stop.")
    threading.Timer(1.0, lambda: webbrowser.open(f"http://{HOST}:{PORT}")).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down JARVIS.")
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
