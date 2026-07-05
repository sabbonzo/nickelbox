#!/usr/bin/env python3
"""
Nickelbox — local jukebox generator.

Reads a simple CSV catalog + your own audio/cover files and builds a single
self-contained HTML jukebox you can open in a browser. No server, no
database, no external services required.

Usage:
    python generate_jukebox.py \
        --catalog sample_data/catalog.csv \
        --audio-dir sample_data/audio \
        --covers-dir sample_data/covers \
        --output nickelbox.html

Catalog CSV columns (header required):
    Album, Title, Genre, Language, Style, File, Cover

- File is the audio filename, resolved relative to --audio-dir.
- Cover is the cover image filename, resolved relative to --covers-dir
  (optional per row; falls back to "<album-slug>.jpg" if left blank).
- Lyrics are picked up automatically from --lyrics-dir/<audio filename
  stem>.txt if present (optional).

Tracks whose audio file can't be found are still listed (so you can see
what's missing) but marked as not playable.
"""
import argparse
import base64
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

try:
    from mutagen.mp3 import MP3
    from mutagen import File as MutagenFile
except ImportError:
    print("This script needs mutagen: pip install mutagen", file=sys.stderr)
    raise


def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def get_duration(path):
    if not path or not path.exists():
        return 0
    try:
        audio = MutagenFile(str(path))
        if audio and audio.info:
            return round(audio.info.length)
    except Exception:
        pass
    return 0


def img_to_data_uri(path):
    if not path or not path.exists():
        return ""
    ext = path.suffix.lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    data = path.read_bytes()
    b64 = base64.b64encode(data).decode("ascii")
    return f"data:image/{mime};base64,{b64}"


def load_lyrics(lyrics_dir, audio_filename):
    if not lyrics_dir or not audio_filename:
        return ""
    stem = Path(audio_filename).stem
    lyr_path = lyrics_dir / f"{stem}.txt"
    if lyr_path.exists():
        return lyr_path.read_text(encoding="utf-8").strip()
    return ""


def build_albums(rows, audio_dir, covers_dir, lyrics_dir):
    by_album = defaultdict(list)
    for r in rows:
        by_album[r["Album"].strip()].append(r)

    albums_out = []
    total_tracks = 0
    published_tracks = 0
    with_lyrics = 0

    for album, album_rows in by_album.items():
        slug = slugify(album)
        default_cover = covers_dir / f"{slug}.jpg"
        tracks_out = []
        published_count = 0

        for r in album_rows:
            total_tracks += 1
            fname = r.get("File", "").strip()
            audio_path = (audio_dir / fname) if fname else None
            playable = bool(audio_path and audio_path.exists())
            if playable:
                published_count += 1
                published_tracks += 1

            cover_name = r.get("Cover", "").strip()
            cover_path = (covers_dir / cover_name) if cover_name else default_cover

            lyrics = load_lyrics(lyrics_dir, fname) if playable else ""
            if lyrics:
                with_lyrics += 1

            tracks_out.append({
                "title": r.get("Title", "").strip(),
                "genre": r.get("Genre", "").strip(),
                "lang": r.get("Language", "").strip(),
                "style": r.get("Style", "").strip(),
                "duration": get_duration(audio_path) if playable else 0,
                "audioUri": audio_path.resolve().as_uri() if playable else "",
                "published": playable,
                "lyrics": lyrics,
            })

        albums_out.append({
            "name": album,
            "cover": img_to_data_uri(cover_path) if cover_path.exists() else "",
            "trackCount": len(album_rows),
            "publishedCount": published_count,
            "tracks": tracks_out,
        })

    stats = {
        "totalAlbums": len(albums_out),
        "totalTracks": total_tracks,
        "publishedTracks": published_tracks,
        "withLyrics": with_lyrics,
    }
    return albums_out, stats


def main():
    here = Path(__file__).parent
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--catalog", default=str(here / "sample_data" / "catalog.csv"))
    ap.add_argument("--audio-dir", default=str(here / "sample_data" / "audio"))
    ap.add_argument("--covers-dir", default=str(here / "sample_data" / "covers"))
    ap.add_argument("--lyrics-dir", default=str(here / "sample_data" / "lyrics"))
    ap.add_argument("--template", default=str(here / "jukebox_template.html"))
    ap.add_argument("--output", default=str(here / "nickelbox.html"))
    args = ap.parse_args()

    catalog_path = Path(args.catalog)
    if not catalog_path.exists():
        print(f"Catalog not found: {catalog_path}", file=sys.stderr)
        sys.exit(1)

    rows = list(csv.DictReader(open(catalog_path, encoding="utf-8-sig")))
    audio_dir = Path(args.audio_dir)
    covers_dir = Path(args.covers_dir)
    lyrics_dir = Path(args.lyrics_dir)

    albums, stats = build_albums(rows, audio_dir, covers_dir, lyrics_dir)

    template = Path(args.template).read_text(encoding="utf-8")
    html = template.replace("__ALBUMS_DATA__", json.dumps(albums, ensure_ascii=False))
    html = html.replace("__STATS_DATA__", json.dumps(stats, ensure_ascii=False))

    out_path = Path(args.output)
    out_path.write_text(html, encoding="utf-8")
    print(f"Wrote {out_path}")
    print(f"Albums: {stats['totalAlbums']}, playable tracks: {stats['publishedTracks']}/{stats['totalTracks']}, "
          f"with lyrics: {stats['withLyrics']}")


if __name__ == "__main__":
    main()
