# Nickelbox

A self-contained, retro coin-op jukebox for **your own** music catalog.
One Python script reads a CSV + your audio/cover files and writes a single
HTML file you can open in any browser — no server, no database, no
external services, no build step.

![status](https://img.shields.io/badge/status-stable-brass) ![license](https://img.shields.io/badge/license-MIT-blue)

## Features

- **Coin-op UI** — insert a (simulated) coin to unlock the player. No real
  payment is wired up; it's a UI gate you can replace with a real one.
- **Full transport controls** — play/pause, next/previous, shuffle, mute,
  volume.
- **Lyrics panel** — shows a `.txt` lyrics file per track if you provide one.
- **Session recording (REC)** — genuinely records whatever is currently
  playing using the Web Audio API + `MediaRecorder`, and downloads it as a
  `.webm` file. Gated behind a second simulated "unlock" button so you can
  wire it to a real paywall later.
- **Originality-check button** — a labeled demo stub. It does **not** call
  any external service. Wire up a real audio-fingerprinting API (ACRCloud,
  Audible Magic, Pex...) if you need an actual check.
- **Sponsor banner slot** — a ready-made ad/sponsor block in the header,
  ready to be filled in or removed.
- **Album browser** — grid of cover art, click through to a per-album
  tracklist with status pills (playable / missing audio) and durations.

## Quick start

```bash
pip install mutagen pillow      # pillow only needed for tools/make_demo_assets.py
python tools/make_demo_assets.py   # generates a few synthetic demo tracks + covers
python generate_jukebox.py
open nickelbox.html                # or just double-click it
```

The demo catalog ships with four short synthetic tones (procedurally
generated sine/triangle waves, not real music) so you can see the whole
thing working before plugging in your own catalog.

## Using your own catalog

1. Put your audio files somewhere (any folder mutagen can read: mp3, wav,
   flac, m4a...).
2. Put your cover art somewhere too — one image per album is enough.
3. Write a `catalog.csv` with these columns:

   | Column   | Required | Notes                                              |
   |----------|----------|-----------------------------------------------------|
   | Album    | yes      | groups tracks into an album card                    |
   | Title    | yes      | track title                                          |
   | Genre    | no       | shown in the tracklist and now-playing panel         |
   | Language | no       | not shown in the UI, kept for your own bookkeeping   |
   | Style    | no       | free-text mood/style note, shown in now-playing       |
   | File     | yes      | audio filename, resolved relative to `--audio-dir`   |
   | Cover    | no       | cover filename relative to `--covers-dir`; if blank, falls back to `<album-slug>.jpg` |

4. (Optional) Drop a `<audio-file-stem>.txt` per track into `--lyrics-dir`
   for the lyrics panel.
5. Generate:

   ```bash
   python generate_jukebox.py \
     --catalog path/to/catalog.csv \
     --audio-dir path/to/audio \
     --covers-dir path/to/covers \
     --lyrics-dir path/to/lyrics \
     --output my_jukebox.html
   ```

Tracks whose audio file can't be found are still listed (greyed out,
marked "missing audio") so you can spot gaps in your catalog.

## How the audio works

`generate_jukebox.py` never copies or embeds your audio — it resolves each
track to a `file://` URI and lets the browser stream it directly from
disk. That means:

- The generated HTML must be opened locally (it won't work if you upload
  it to a web server, since the `file://` paths are specific to the
  machine that generated it).
- Cover art *is* embedded as base64 inside the HTML, so the page is
  portable as far as artwork goes — just not the audio.
- If you want a fully portable, uploadable jukebox, point `--audio-dir` at
  a folder of files you're willing to serve over HTTP instead, and swap
  the `file://` URIs for real URLs (a small change to `generate_jukebox.py`).

## Customizing the look

Everything lives in `jukebox_template.html` — a single file, no build
step. The color palette is defined as CSS custom properties at the top of
the `<style>` block (`--brass`, `--neon`, `--cream`, etc.) — change those
to re-theme the whole thing. The sponsor banner, coin-slot copy, and
button labels are plain HTML/JS you can edit directly.

## Before you publish anything derived from this

If you fork this to build a jukebox over *your* real catalog, run the
included privacy scanner before committing or sharing:

```bash
python tools/pre_commit_scan.py
```

It blocks commits containing emails, API keys, tokens, or personal home
directory paths. Cheap insurance.

## License

MIT — see [LICENSE](LICENSE).
