# Wakhi Voice · X̌ikwor

A simple website where Wakhi speakers read short sentences aloud on their phone or computer and send the recordings back. The recordings are for research on Wakhi speech technology, such as text-to-speech.

![Recording screen](screenshots/record-desktop.png)

## What it does

- Shows one Wakhi sentence at a time in the book alphabet, with an English-letter reading guide. The Common Voice spelling can be shown too.
- Asks for consent first. Name, age, gender and village are optional. Each speaker gets a code such as `WV-4Q2Z98`, so they can ask for their recordings to be removed later.
- Checks each recording right away: too quiet, too loud, noisy, too short or too long.
- Keeps recordings only on the person's device until they choose to send them. Nothing is uploaded to a server.
- Packs everything into one ZIP file that people send by WhatsApp or email.
- Works in English and Urdu, on phones and computers.
- **Works offline.** After the first visit with internet, the page, the sentences and the fonts stay on the phone. It opens and records with weak or no internet. People only need internet again to send the file.
- **Can be added to the phone home screen** like an app (browser menu → *Add to Home screen* or *Install app*).

## Files

| File | What it is |
|---|---|
| `index.html` | The whole website |
| `sentences.js` | 3,804 Wakhi sentences from Mozilla Common Voice (public domain, CC0), converted to the book alphabet. Sentences from the Common Voice test set are left out, so they stay usable for testing models. |
| `sw.js` | Offline support (keeps the app on the device after the first visit) |
| `manifest.webmanifest`, `icon-*.png` | App name and icon (browser tab, page header, *Add to Home screen*) |
| `wakhi-serif.woff2` | A small copy of the Noto Serif font with only the letters used in the sentences, so x̌, ṣ̌, γ̌ show correctly, also offline |
| `combine_recordings.py` | Combines the ZIP files you receive into one dataset |
| `screenshots/` | Pictures for the README or a portfolio |

Keep all these files together in the same folder.

## Before you share it

Open `index.html` in a text editor (Notepad is fine). Near the top of the script you will find this:

```js
const CONFIG = {
  owner: 'Naseer Alam',
  contact: '',
  ...
```

Put an email or WhatsApp number between the quotes after `contact:`. People see it on the consent page and use it to ask for removal. If you leave it empty, the page tells them to contact the person who shared the link.

## Put it online for free (GitHub Pages)

1. Sign in to GitHub and create a new **public** repository, for example `wakhi-voice`.
2. Click **Add file → Upload files**. Drag in all the files from this folder, including the `screenshots` folder. Click **Commit changes**.
3. Open **Settings → Pages**. Under **Build and deployment**, set **Source** to **Deploy from a branch**, choose **main** and **/(root)**, then click **Save**.
4. Wait a minute or two. Your site will be at `https://YOUR-USERNAME.github.io/wakhi-voice/`.

The microphone and offline mode only work on `https://` pages, and GitHub Pages uses `https://`. Do not upload any recordings to this repository, because it is public.

**When you change `index.html` or `sentences.js` later:** open `sw.js` and change `wakhi-voice-v1` to `wakhi-voice-v2` (then v3, and so on). Phones pick up the new version the next time they open the page with internet.

Official steps: [GitHub Pages quickstart](https://docs.github.com/en/pages/quickstart) and [publishing from a branch](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

## When people send you their ZIP files

Each ZIP holds:

- `clips/*.wav` (mono, 24 kHz, 16-bit)
- `metadata.tsv` (sentence, duration, speaker code, quality)
- `speaker.json` (profile and consent)
- `reported_sentences.tsv` (sentences they marked as wrong or hard)

Put all the ZIP files in one folder and run:

```
python combine_recordings.py received_zips combined
```

You get one `metadata.tsv`, one `speakers.tsv` and all clips in `combined/clips/`. Clips that were too loud (clipped) are left out unless you add `--keep-all`.

## Credits

Sentences: [Mozilla Common Voice](https://commonvoice.mozilla.org), Wakhi (`wbl`), released under CC0. Converted to the Wakhi book alphabet. 53 sentences with leftover conversion problems or English words were left out.
Fonts: Noto Sans, Noto Serif and Noto Nastaliq Urdu, under the SIL Open Font License.
Project by Naseer Alam.
