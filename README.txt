# JARVIS Upgrade Pack

This pack upgrades the GitHub Pages site with:
- Futuristic animated Iron-Man-inspired HUD
- AI chat through a Cloudflare Worker proxy (Gemini API key stays server-side)
- Voice input and spoken replies (browser support varies)
- Local preference memory (stored only in this browser/device)
- Daily planner tasks
- Reminders (checked while the website is open; iOS may pause background activity)
- Local weather through Open-Meteo after location permission

## 1. Replace the website files on GitHub
Upload/replace these files in the ROOT of your `Jarvis` repository:
`index.html`, `style.css`, `app.js`, `manifest.webmanifest`, `sw.js`, `icon-192.png`, `icon-512.png`.
Do not upload `worker.js` as a public website file. It is the backend code to paste into Cloudflare.

After committing, GitHub Pages will redeploy. If your iPhone shows the old version, close the installed web app and reopen it; if needed, refresh Safari.

## 2. Set up the secure AI brain (Cloudflare Worker)
The website can show the interface without this step, but real AI chat needs a model API and an internet connection. Gemini currently offers a free tier for some text models, but quotas and terms can change. Free-tier requests may be used to improve Google's products; do not send private or sensitive information.

1. With a parent/guardian's help if an account or age requirement applies, create/sign in to a Cloudflare account and open Workers & Pages.
2. Create a Worker (for example, `jarvis-brain`).
3. Open its editor and replace the sample code with the contents of `worker.js`.
4. Deploy it. Copy its `https://...workers.dev` address.
5. In the Worker settings, open Variables and Secrets. Add a secret named `GEMINI_API_KEY` and paste the Gemini API key there. Never paste the key into GitHub, `app.js`, a public chat, or this README.
6. Optional variable: `GEMINI_MODEL` = `gemini-3.8-flash`. If this model is unavailable to your account, use a currently available text model from Google's official model list.
7. Save/deploy the Worker again.
8. Set a usage quota/budget limit for the API key/project if available. The Worker endpoint is public; the origin check is not a full authentication system, so don't share its address widely. Add rate limiting in Cloudflare if available.
9. In JARVIS, tap ⚙ Settings and paste the Worker URL. Tap Save Connection.

Official references:
- Gemini API docs: https://ai.google.dev/gemini-api/docs
- Gemini models and pricing: https://ai.google.dev/gemini-api/docs/models and https://ai.google.dev/gemini-api/docs/pricing
- Cloudflare Worker secrets: https://developers.cloudflare.com/workers/configuration/secrets/
- Cloudflare Workers limits: https://developers.cloudflare.com/workers/platform/limits/

## 3. Use it
- Chat: type a message or use Speak.
- Voice: allow microphone access. Speech recognition support varies by browser and device; iPhone dictation is a fallback.
- Memory: type preferences and Save. They remain in this browser's local storage.
- Planner: add and tick off tasks.
- Reminders: choose a future date/time. They are checked while JARVIS is open. They are not guaranteed to fire while the app is closed or suspended.
- Weather: tap Get Local Weather and allow location access. Location is requested only when you tap the button.

## Privacy and limitations
- Chat history, tasks, reminders and memory are stored in local browser storage on this device. Clearing website data can erase them.
- The AI provider receives prompts sent to its API. Avoid sharing addresses, passwords, private details, or sensitive information.
- This is a personal project, not a hardened multi-user service. Do not publish personal data or API keys.
- The website cannot guarantee background alarms on iPhone. For reliable alerts while closed, use iPhone Reminders/Calendar.
- No service is truly unlimited or guaranteed free. Check current provider quotas and terms.


## Voice interface update
The conversation screen now has a voice status console and animated listening/speaking indicators. Browser speech recognition is not available in every iPhone browser build. If JARVIS reports that voice input is unavailable, tap the microphone on the iPhone keyboard to dictate into the message field; spoken replies use iOS speech synthesis when supported.
