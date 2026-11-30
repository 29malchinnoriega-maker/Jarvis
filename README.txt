JARVIS WEBSITE STARTER
=======================

Included:
- Futuristic responsive JARVIS interface
- Browser speech input (where supported) and spoken replies
- Local reminders (stored in this browser)
- Optional Gemini API connection
- PWA manifest and service worker for install/offline shell

IMPORTANT LIMITATIONS
- This is a starter website, not a fully autonomous always-listening assistant.
- Voice recognition support varies by browser/device and may require internet.
- Reminders are stored locally. Browser notifications and background alarms are not implemented/reliable when the site is closed.
- Weather is a placeholder, not live weather.
- Memory is limited to local browser settings/reminders; it does not yet have cross-device synced memory.
- Gemini key is stored in this browser's localStorage for a personal prototype. Do not use this design for a public multi-user service or publish your key. A secure server-side proxy is recommended before public deployment.
- AI use is subject to provider availability, quotas, age requirements and terms. Never enter sensitive personal information.

LOCAL TEST
Open index.html for a visual preview. PWA install/service worker requires HTTPS or localhost.

IPHONE INSTALL
1. Deploy the folder to a static HTTPS host.
2. Open the deployed website in Safari.
3. Tap Share -> Add to Home Screen -> Add.
4. Open JARVIS from the new home-screen icon.

FREE HOSTING OPTION
GitHub Pages can host static files from a public repository. Create a repository, upload these files to its root, then enable Pages in repository Settings. Wait for the published HTTPS URL.
