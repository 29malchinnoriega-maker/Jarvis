JARVIS LOCAL AI-BRAIN STARTER

Upload/replace these files in the root of your GitHub Pages repository:
- index.html
- style.css
- app.js
- manifest.webmanifest

What this version does:
- Voice input where the browser supports SpeechRecognition.
- Spoken replies using the device speech engine.
- Local conversation logic for basic assistant tasks.
- Reminders stored in the browser and checked while the page is open.
- Local memory list with export/import of memory.json.

Important limitations:
- This is a local assistant core, not a connected large language model. It does not yet provide genuinely open-ended AI reasoning.
- Browser reminders cannot be guaranteed while the website is closed or iOS suspends it.
- Memory is stored in this browser/device. Export memory.json for a backup; import it on another device.
- Do not put passwords, private account details, or sensitive information in the memory file.
- No API key or backend secret is included. Never publish secret keys in a public GitHub repository.

For GitHub Pages, keep files at the repository root. After committing, open the Pages URL and refresh. If an older version remains, close and reopen the Home Screen app or refresh Safari.
