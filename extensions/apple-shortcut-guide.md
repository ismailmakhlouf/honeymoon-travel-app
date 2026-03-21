# Apple Shortcut: YouTube Transcript & Calendar

Set up two Siri Shortcuts that call your API to extract transcripts, summarise
videos, and create calendar events — all triggered from the Share Sheet or by
voice ("Hey Siri, summarise this video").

---

## Prerequisites

- Your FastAPI server running and accessible (e.g. `https://your-server.com`)
- iOS 16+ / macOS Ventura+

---

## Shortcut 1 — "Summarise YouTube Video"

> Trigger: Share Sheet (share a YouTube link) **or** Siri voice command

### Steps to create in the Shortcuts app

1. **Receive** input from **Share Sheet** (accept **URLs**)
2. **Set variable** `videoURL` to **Shortcut Input**
3. **Get Contents of URL**
   - URL: `https://your-server.com/api/youtube/summarize`
   - Method: **POST**
   - Headers: `Content-Type: application/json`
   - Request Body (JSON):
     ```json
     {
       "url": videoURL,
       "save_bookmark": true,
       "tags": ["siri"]
     }
     ```
4. **Get Dictionary Value** for key `summary` → set variable `summary`
5. **Get Dictionary Value** for key `title` → set variable `title`
6. **Get Dictionary Value** for key `key_points` → set variable `keyPoints`
7. **Show Alert**: Title = `title`, Message = `summary` + newline + `keyPoints`
8. *(Optional)* **Add to Notes** — append `summary` to a note called "YouTube Bookmarks"

### Enable Siri

- In Shortcut settings, give it the name **"Summarise YouTube Video"**
- Say: *"Hey Siri, summarise YouTube video"* — it will ask you to paste a link

---

## Shortcut 2 — "YouTube to Calendar"

> Extracts action items from a video and creates calendar events

### Steps

1. **Receive** input from **Share Sheet** (accept **URLs**)
2. **Set variable** `videoURL` to **Shortcut Input**
3. **Get Contents of URL**
   - URL: `https://your-server.com/api/youtube/calendar-events`
   - Method: **POST**
   - Headers: `Content-Type: application/json`
   - Request Body (JSON):
     ```json
     {
       "url": videoURL
     }
     ```
4. **Get Dictionary Value** for key `events` → set variable `events`
5. **Repeat with Each** item in `events`:
   - **Get Dictionary Value** for key `title` from **Repeat Item**
   - **Get Dictionary Value** for key `description` from **Repeat Item**
   - **Add New Event**:
     - Title: `title`
     - Notes: `description`
     - Calendar: *choose your calendar*
     - All Day: ON (or set specific time if `suggested_date` is present)
6. **Show Alert**: "Created X calendar events from video"

---

## Shortcut 3 — "Batch YouTube Summary" (bonus)

> For when you've saved multiple links to a note or list

1. **Ask for Input** — "Paste YouTube URLs (one per line)"
2. **Split Text** by **New Lines**
3. **Get Contents of URL**
   - URL: `https://your-server.com/api/youtube/batch`
   - Method: **POST**
   - Body:
     ```json
     {
       "urls": [the split list],
       "summarize": true,
       "save_bookmarks": true
     }
     ```
4. **Get Dictionary Value** for key `results`
5. **Repeat with Each** result:
   - Show or save `title` + `summary`

---

## Tips

- **Siri voice trigger**: Name your shortcut something short like "Summarise Video"
  so you can say "Hey Siri, summarise video"
- **Automation**: Create a Personal Automation → "When I open YouTube" →
  ask if you want to summarise the current video
- **Share Sheet**: Enable "Show in Share Sheet" in the shortcut settings so it
  appears when you share any YouTube link from Safari, Chrome, or the YouTube app
- **Widgets**: Add the shortcut to your Home Screen for one-tap access
