/* JARVIS Deeper Local Brain
   Replaces app.js in the current JARVIS repository.
   This is a richer local assistant, not a hosted generative AI model.
*/
const $ = id => document.getElementById(id);
const STORAGE_KEY = 'jarvis_local_brain_v1';
const SESSION_KEY = 'jarvis_session_v2';
const state = loadState();
let lastTopic = '';
let lastQuestion = '';
let awaiting = null;
let session = loadSession();

function loadState() {
  try { return JSON.parse(localStorage.getItem(STORAGE_KEY)) || { memories: [], reminders: [] }; }
  catch { return { memories: [], reminders: [] }; }
}
function loadSession() {
  try { return JSON.parse(sessionStorage.getItem(SESSION_KEY)) || []; }
  catch { return []; }
}
function saveState() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  renderMemory();
  renderReminders();
}
function saveSession() {
  sessionStorage.setItem(SESSION_KEY, JSON.stringify(session.slice(-24)));
}
function addBubble(role, text) {
  const host = $('chat');
  if (!host) return;
  const article = document.createElement('article');
  article.className = 'bubble ' + role;
  const label = document.createElement('b');
  label.textContent = role === 'user' ? 'YOU' : 'JARVIS';
  const p = document.createElement('p');
  p.textContent = text;
  article.append(label, p);
  host.append(article);
  host.scrollTop = host.scrollHeight;
}
function speak(text) {
  if (!('speechSynthesis' in window)) return;
  speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = 'en-GB';
  utterance.rate = 0.98;
  speechSynthesis.speak(utterance);
}
function say(text, shouldSpeak = true) {
  addBubble('bot', text);
  session.push({ role: 'assistant', text, at: Date.now() });
  saveSession();
  if (shouldSpeak) speak(text);
}
function remember(value) {
  const clean = value.trim();
  if (!clean) return false;
  if (!state.memories.some(x => x.toLowerCase() === clean.toLowerCase())) {
    state.memories.push(clean);
    saveState();
  }
  return true;
}
function recallMemories(query = '') {
  const q = query.toLowerCase().trim();
  const hits = state.memories.filter(m => !q || m.toLowerCase().includes(q));
  return hits;
}
function extractRemember(text) {
  const match = text.match(/^(?:jarvis[, ]*)?(?:remember that|remember|save this)\s*[:,-]?\s*(.+)$/i);
  return match ? match[1].trim() : null;
}
function getTimeGreeting() {
  const h = new Date().getHours();
  return h < 12 ? 'Good morning' : h < 18 ? 'Good afternoon' : 'Good evening';
}
function hasAny(t, words) { return words.some(w => t.includes(w)); }
function recentUserText() {
  return [...session].reverse().find(x => x.role === 'user')?.text || '';
}
function classify(text) {
  const t = text.toLowerCase().trim();
  if (/^(hi|hello|hey|hiya)\b/.test(t)) return 'greeting';
  if (hasAny(t, ['what do you remember', 'show my memories', 'my saved memories', 'what have you saved'])) return 'recall';
  if (hasAny(t, ['forget that', 'delete that memory', 'remove that memory'])) return 'forget';
  if (hasAny(t, ['remind me', 'create a reminder', 'add a reminder'])) return 'reminder';
  if (hasAny(t, ['plan my day', 'help me plan', 'make a plan', 'organise my day', 'organize my day'])) return 'planning';
  if (hasAny(t, ['compare', 'difference between', 'versus', ' vs '])) return 'compare';
  if (hasAny(t, ['explain', 'teach me', 'how does', 'why does', 'why is'])) return 'explain';
  if (hasAny(t, ['help me decide', 'should i', 'which is better'])) return 'decision';
  if (hasAny(t, ['summarise', 'summarize', 'in short', 'briefly'])) return 'summarise';
  if (hasAny(t, ['who are you', 'what can you do', 'your features'])) return 'capabilities';
  if (hasAny(t, ['continue', 'go on', 'carry on', 'what about it', 'tell me more'])) return 'continue';
  if (hasAny(t, ['gcse', 'revision', 'revise', 'homework', 'school'])) return 'study';
  if (hasAny(t, ['time is it', 'current time'])) return 'time';
  if (hasAny(t, ['weather'])) return 'weather';
  return 'general';
}
function answer(text) {
  const t = text.toLowerCase().trim();
  const remembered = extractRemember(text);
  if (remembered) {
    remember(remembered);
    return 'Saved. I’ll be able to use that detail in later conversations on this browser. You can review or remove it in the Memory File panel.';
  }

  const kind = classify(text);
  if (kind === 'greeting') return `${getTimeGreeting()}. JARVIS is online. What would you like to work through?`;
  if (kind === 'capabilities') return 'I can keep a local memory file, manage reminders while this page is open, speak replies, help structure plans, and guide study or decision-making. I can also break a problem into steps. This build uses local logic rather than a connected large language model, so it cannot reliably answer every open-ended question.';
  if (kind === 'recall') {
    const items = recallMemories();
    return items.length ? 'Here is what is saved in your local memory:\n' + items.map((m, i) => `${i + 1}. ${m}`).join('\n') : 'There are no saved memories yet. You can say “remember that …” or add a note in the Memory File panel.';
  }
  if (kind === 'forget') {
    awaiting = { type: 'forget' };
    return 'Which saved memory would you like removed? Copy a few words from it, or say “cancel”.';
  }
  if (kind === 'reminder') {
    awaiting = { type: 'reminder' };
    return 'I can add that in the Reminders panel. Enter the reminder text and choose a future date and time. Keep this page open for the alert; iPhone may suspend reminders when the site is closed.';
  }
  if (kind === 'planning') {
    awaiting = { type: 'plan' };
    return 'Let’s make a practical plan. First, what is the main thing you need to get done today? I’ll help split it into smaller steps and leave room for breaks.';
  }
  if (kind === 'compare') {
    lastTopic = text;
    awaiting = { type: 'compare' };
    return 'I can structure a comparison. What two things should I compare, and what matters most: cost, quality, time, difficulty, or something else?';
  }
  if (kind === 'decision') {
    lastTopic = text;
    awaiting = { type: 'decision' };
    return 'Let’s make the decision carefully. What options are you choosing between, and what is the most important thing you want the outcome to achieve?';
  }
  if (kind === 'explain') {
    lastTopic = text;
    return 'I can help break that down. I’ll aim to explain the main idea first, then the reasons, then a simple example. What part is most confusing, if any?';
  }
  if (kind === 'summarise') {
    return 'Send me the text or topic you want summarised. I’ll aim to give you the central point, the key supporting details, and what matters most.';
  }
  if (kind === 'study') {
    lastTopic = text;
    return 'Let’s tackle it in a clear order: identify the topic, recall the key knowledge, work through one example, then try a question and check the method. Which subject and exact topic are you working on?';
  }
  if (kind === 'time') return 'The time on this device is ' + new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) + '.';
  if (kind === 'weather') return 'I can’t fetch live weather from this local brain yet. Use a weather service or add a trusted weather data connection in a later version.';
  if (kind === 'continue') {
    return lastTopic ? `We were discussing: “${lastTopic}”. Which part would you like me to develop further?` : 'Of course. Tell me which subject or idea you want to continue with.';
  }

  if (awaiting?.type === 'forget') {
    if (t === 'cancel') { awaiting = null; return 'Okay, I won’t change your saved memories.'; }
    const index = state.memories.findIndex(m => m.toLowerCase().includes(t));
    awaiting = null;
    if (index < 0) return 'I couldn’t find a memory matching that wording. You can remove it directly from the Memory File panel.';
    const removed = state.memories.splice(index, 1)[0];
    saveState();
    return `Removed this memory from this browser: “${removed}”.`;
  }
  if (awaiting?.type === 'plan') {
    awaiting = null;
    lastTopic = text;
    return `Good. For “${text}”, try this structure:\n1. Define what “finished” looks like.\n2. Do the smallest useful first step.\n3. Work in a focused block, then take a short break.\n4. Check what remains and adjust the plan.\nWhat time do you need it completed by?`;
  }
  if (awaiting?.type === 'compare') {
    awaiting = null; lastTopic = text;
    return `For “${text}”, compare both options against the same criteria. List the strongest advantage, biggest drawback, likely cost or effort, and how well each meets your priority. If you give me the two options and your priority, I can help fill in that framework.`;
  }
  if (awaiting?.type === 'decision') {
    awaiting = null; lastTopic = text;
    return `Understood. For “${text}”, we can weigh benefits, drawbacks, risks, and how reversible the choice is. I won’t pretend to know facts you haven’t given me. What are the options?`;
  }

  // Light continuity: if the user sends a short follow-up, connect it to the active topic.
  if (text.split(/\s+/).length <= 5 && lastTopic) {
    return `Are you referring to “${lastTopic}”? If so, tell me what you want to know about it and I’ll build on that.`;
  }
  lastTopic = text;
  return 'I understand the message, but I don’t want to invent an answer. My local brain can guide structured thinking, planning, memory and reminders, but genuine open-ended reasoning needs a connected AI model. I can still help you organise the question into smaller parts.';
}

function send(text) {
  const clean = (text || '').trim();
  if (!clean) return;
  addBubble('user', clean);
  session.push({ role: 'user', text: clean, at: Date.now() });
  saveSession();
  const response = answer(clean);
  say(response);
}

if ($('chatForm')) $('chatForm').addEventListener('submit', e => {
  e.preventDefault(); send($('message').value); $('message').value = '';
});
if ($('clearChat')) $('clearChat').addEventListener('click', () => {
  $('chat').replaceChildren(); session = []; saveSession();
});
function renderMemory() {
  const host = $('memories'); if (!host) return;
  host.replaceChildren();
  state.memories.forEach((m, i) => {
    const row = document.createElement('div'); row.className = 'item';
    const span = document.createElement('span'); span.textContent = m;
    const del = document.createElement('button'); del.textContent = 'Delete';
    del.addEventListener('click', () => { state.memories.splice(i, 1); saveState(); });
    row.append(span, del); host.append(row);
  });
}
function renderReminders() {
  const host = $('reminders'); if (!host) return;
  host.replaceChildren();
  state.reminders.forEach((r, i) => {
    const row = document.createElement('div'); row.className = 'item';
    const content = document.createElement('div');
    const title = document.createElement('span'); title.textContent = r.text;
    const date = document.createElement('small'); date.textContent = new Date(r.at).toLocaleString();
    const del = document.createElement('button'); del.textContent = 'Done / remove';
    del.addEventListener('click', () => { state.reminders.splice(i, 1); saveState(); });
    content.append(title, date); row.append(content, del); host.append(row);
  });
}
if ($('saveMemory')) $('saveMemory').addEventListener('click', () => {
  const value = $('memoryInput').value.trim(); if (!value) return;
  remember(value); $('memoryInput').value = '';
});
if ($('exportMemory')) $('exportMemory').addEventListener('click', () => {
  const blob = new Blob([JSON.stringify({ format: 'JARVIS_MEMORY_V1', exportedAt: new Date().toISOString(), ...state }, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob); const a = document.createElement('a'); a.href = url; a.download = 'memory.json'; a.click(); URL.revokeObjectURL(url);
});
if ($('importMemory')) $('importMemory').addEventListener('change', async e => {
  const file = e.target.files[0]; if (!file) return;
  try {
    const data = JSON.parse(await file.text());
    if (!Array.isArray(data.memories) || !Array.isArray(data.reminders)) throw Error();
    state.memories = data.memories.filter(x => typeof x === 'string');
    state.reminders = data.reminders.filter(x => x && typeof x.text === 'string' && typeof x.at === 'number');
    saveState(); alert('Memory imported.');
  } catch { alert('That is not a valid JARVIS memory backup.'); }
  e.target.value = '';
});
if ($('reminderForm')) $('reminderForm').addEventListener('submit', e => {
  e.preventDefault();
  const text = $('reminderText').value.trim();
  const at = new Date($('reminderTime').value).getTime();
  if (!text || !Number.isFinite(at) || at <= Date.now()) { alert('Choose a future date and time.'); return; }
  state.reminders.push({ text, at, done: false });
  $('reminderText').value = ''; saveState();
});
let notified = new Set();
setInterval(() => {
  const now = Date.now();
  state.reminders.forEach(r => {
    if (!r.done && r.at <= now && !notified.has(r.at + r.text)) {
      notified.add(r.at + r.text);
      const msg = 'Reminder: ' + r.text; say(msg);
      if ('Notification' in window && Notification.permission === 'granted') new Notification('JARVIS reminder', { body: r.text });
      r.done = true;
    }
  });
  if (state.reminders.some(r => r.done)) { state.reminders = state.reminders.filter(r => !r.done); saveState(); }
}, 12000);
const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
if ($('voiceBtn')) {
  if (Recognition) {
    const rec = new Recognition(); rec.lang = 'en-GB'; rec.interimResults = false;
    rec.onstart = () => { $('voiceBtn').classList.add('active'); $('voiceStatus').textContent = 'Listening…'; };
    rec.onresult = e => { $('voiceStatus').textContent = 'Message received'; send(e.results[0][0].transcript); };
    rec.onerror = e => { $('voiceStatus').textContent = e.error === 'not-allowed' ? 'Microphone permission denied' : 'Voice input unavailable — try keyboard dictation'; };
    rec.onend = () => $('voiceBtn').classList.remove('active');
    $('voiceBtn').addEventListener('click', () => { try { rec.start(); } catch { $('voiceStatus').textContent = 'Please wait, then tap again'; } });
  } else {
    $('voiceStatus').textContent = 'Speech recognition unavailable here — use your iPhone keyboard microphone.';
    $('voiceBtn').addEventListener('click', () => $('message')?.focus());
  }
}
renderMemory(); renderReminders();
