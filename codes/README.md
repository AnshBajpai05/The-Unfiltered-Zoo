# Zoo Studio

An English Instagram drafting desk for a personal account. Everything runs locally. No account credentials, subscription, paid API or cloud scheduler.

## Windows

1. Download the entire **organized-studio** branch from GitHub and extract the ZIP. Keep codes beside the brand, character and content folders.
2. Install [Python 3.10 or later](https://www.python.org/downloads/windows/) if needed. Include the Python launcher.
3. Double-click **Start.bat** inside codes. Keep the terminal open. If the browser does not launch, visit http://127.0.0.1:8765 in Edge or Chrome. On macOS or Linux run `python3 studio.py` inside codes. Ctrl+C stops the server.

## ChatGPT Plus workflow

No separate model required. Click **Plan 7 days** then **Copy ChatGPT batch prompt**. Paste into ChatGPT and copy the complete JSON array back into **Import ChatGPT drafts**. Up to seven earliest untouched planned entries are eligible. Review each draft before approval. This manual handoff uses ChatGPT directly. Plus does not include external API usage.

For a **Me & Twin** post select the format and choose T001–T012. Upload a shared image of both characters or use the paired poster crops. For **Picture** choose **Full image · outlined text** for a reaction meme. Uploaded images use a centered crop. Check the preview. You can ask ChatGPT to illustrate the pose using your character references without lettering, then upload the image in Studio. The logo is added on export.

## First post

Try Z076. Edit the line breaks and caption. The circular portrait comes from the approved poster. Pose notes are instructions for an artist. Upload a square image for a different expression. Custom images stay in memory only, so export before closing the page. The official logo comes from the repository.

Approve unlocks **Export ZIP**. Extract it and upload the numbered PNGs in order in Instagram. Copy caption.txt into the caption field. Reels export the script and caption only. Record and edit separately. Mark posted only after upload. That locks the entry locally.

## Planning

Search or filter first. **Plan 7 days** uses up to seven unused matches, one per free day at 6 pm local time. It penalizes recent repeats of cast, mood, format and wording. Dates are editable suggestions. Drafts, approvals, reminders and posted history live in localStorage in the same browser profile on this computer. Clearing site data removes them. Avoid simultaneous editing in multiple tabs. The queue highlights due items while open. It never contacts Instagram.

## Fresh writing

- **ChatGPT** — Expand Write a fresh take. Optionally enter a new situation, copy the prompt, paste it in ChatGPT, then paste the JSON response back and click Review draft. This shares the selected voice brief and copy with ChatGPT only if you paste them. Free usage limits may apply.
- **Optional local generation** — Install [Ollama](https://ollama.com/) and run `ollama pull qwen2.5:3b` once. Keep Ollama running on its default loopback port. This model requires a multi-GB download and adequate RAM. Use local AI for a suggestion or draft up to seven untouched planned items from the queue. Batch uses the earliest eligible items across all filters, skips similar copy and never approves. The model is separate from ChatGPT. Review wording, English, claims, slide count and text fit yourself. Similarity checks use word overlap and can miss paraphrases.
- Without a model, the 186 English drafts, planning, manual editing and export work offline. Edits stay attached to the source ID. Restart for changes to the repository library. The source Markdown is never rewritten.

## Development

Keep the server on loopback. Only listed files and the local model endpoint are served. For the optional smoke test, run the server first, install Playwright and Chromium in a development environment, then run `python check.py`. The test uses an isolated browser profile and mocks batch generation.

Search **siblings** for eight paired pictures and four Reel scripts. Edit the siblingIdeas array in app.js and the [series guide](../06_Content_Bank/03_Sibling_Memes/README.md) together.

## Writers’ room

Open **Compare takes & brief the team**. Add an anonymous detail, a story angle and any feedback. The notebook is per idea and stays in this browser. Its text is included in prompts and handoffs, including batch prompts. Leave private details out.

Use **Copy 3-take prompt**, paste into ChatGPT and paste the JSON reply under **Write with ChatGPT**. Review draft shows three options. Click to preview or restore the original. Save the chosen one before switching. Alternatives are temporary. Copy handoff prepares a text brief for the other assistant. It does not send it or change GitHub.

The editor looks for stock phrases, repeated captions, similar wording and missing visual cues. These are suggestions. Exact wording overlap is easier to catch than a repeated premise. Check the last few posts yourself.

Try **Small victories** or **Caught in the act** in the collection filter. Both are Picture layouts. The landscape uses a procedural background and a portrait inset. Close-ups use a centre crop. Replace the portrait to match the expression. Existing saved drafts retain their caption.

## Art direction

Open Z076 for an itemised bill, Z083 for a developer carousel, Z002 for a notebook, H003 for textured hills or R001 for a close-up. The suggestions use local rules for format, keywords and mood. They update when the copy changes. Manual selections override them. **Reset styling** restores automatic controls inside the chosen layout.

- Choose the palette, type and blur strength beneath the preview. Each new line is a separate beat on cards and a new slide on carousels. Use the writing hint to decide where to cut. A single palette carries across the carousel.
- On a close-up, move the focus controls to protect the eyes or an important prop. The circular mask softens the outside. Text placement samples brightness and detail across horizontal strips, avoids the focus height when possible and adds a contrast wash. Check the overlap warning and move the text if needed. The logo remains fixed. This uses geometry, not face detection.
- Duo cards keep text above the scene. Landscapes and cards blur only the backdrop. Uploaded artwork is temporary. Save the draft to remember styling, and export before closing the tab.
- **Copy art prompt** supplies a text-free illustration brief for ChatGPT. Attach the approved references. The posture and setting are suggestions until you supply a matching image. Studio draws the type and logo. The ZIP includes design notes in brief.txt.
