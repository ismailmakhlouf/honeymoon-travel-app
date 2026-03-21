# iOS Shortcut: Summarise Video from Share Sheet

A minimal Siri Shortcut so you can share a YouTube link from your phone
and get a summary + Google Calendar links back.

## Setup (one time)

1. Open **Shortcuts** app on your iPhone
2. Tap **+** to create a new shortcut
3. Name it **"Summarise Video"**
4. Set **"Show in Share Sheet"** → ON, accept **URLs**

## Shortcut Steps

1. **Receive URLs** from Share Sheet
2. **URL** → `https://YOUR-SERVER/api/youtube/summarize`
3. **Get Contents of URL**
   - Method: POST
   - Headers: `Content-Type: application/json`
   - Body (JSON): `{"url": "Shortcut Input", "save_bookmark": true}`
4. **Get Dictionary Value** → key `summary`
5. **Show Alert** with the summary

That's it — 5 actions. Share any YouTube link → tap your shortcut → get the summary.

To trigger by voice: say **"Hey Siri, summarise video"** and paste the link when prompted.

## Tip: Open Google Calendar Links

If you also want calendar events, change the URL in step 2 to
`.../api/youtube/calendar-events`. The response includes
`google_calendar_link` for each action item — open those links
in Chrome/Safari and they pre-fill a Google Calendar event.
