#!/usr/bin/env python3
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

from youtube_transcript_api import YouTubeTranscriptApi

DEFAULT_LANGUAGES = ["de", "en"]
OUTPUT_DIR = Path("output")


def clean_filename(name: str) -> str:
    name = re.sub(r'[\\/:*?"<>|]+', "_", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name[:150] or "playlist_transkript"


def normalize_text(text: str) -> str:
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def run_yt_dlp(playlist_url: str) -> dict:
    cmd = [
        "yt-dlp",
        "--flat-playlist",
        "--dump-single-json",
        playlist_url,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "yt-dlp konnte die Playlist nicht lesen.")

    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError("yt-dlp hat kein gueltiges JSON zurueckgegeben.") from exc


def get_playlist_entries(playlist_url: str) -> Tuple[str, List[dict]]:
    data = run_yt_dlp(playlist_url)
    title = data.get("title") or "playlist_transkript"
    entries = data.get("entries") or []
    if not entries:
        raise RuntimeError("In der Playlist wurden keine Videos gefunden.")
    return title, entries


def fetch_transcript(video_id: str, languages: List[str]) -> tuple[str, str, bool]:
    api = YouTubeTranscriptApi()
    fetched = api.fetch(video_id, languages=languages)
    text = " ".join(snippet.text for snippet in fetched)
    return normalize_text(text), fetched.language_code, fetched.is_generated


def build_watch_url(video_id: str) -> str:
    return f"https://www.youtube.com/watch?v={video_id}"


def write_outputs(playlist_title: str, entries: List[dict], languages: List[str]) -> Tuple[Path, Path]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    base_name = clean_filename(playlist_title)
    transcript_path = OUTPUT_DIR / f"{base_name}.txt"
    report_path = OUTPUT_DIR / f"{base_name}_report.txt"

    success_count = 0
    fail_count = 0

    with transcript_path.open("w", encoding="utf-8") as transcript_file, report_path.open("w", encoding="utf-8") as report_file:
        transcript_file.write(f"Playlist: {playlist_title}\n")
        transcript_file.write(f"Sprachen (Prioritaet): {', '.join(languages)}\n")
        transcript_file.write(f"Anzahl Videos: {len(entries)}\n\n")

        report_file.write(f"Playlist: {playlist_title}\n")
        report_file.write(f"Anzahl Videos: {len(entries)}\n\n")

        for index, entry in enumerate(entries, start=1):
            video_id = entry.get("id") or ""
            title = entry.get("title") or f"Video {index}"
            url = build_watch_url(video_id) if video_id else ""

            transcript_file.write(f"===== {index}. {title} =====\n")
            if url:
                transcript_file.write(f"URL: {url}\n\n")
            else:
                transcript_file.write("URL: unbekannt\n\n")

            report_file.write(f"{index}. {title}\n")
            if url:
                report_file.write(f"   URL: {url}\n")

            if not video_id:
                fail_count += 1
                transcript_file.write("[Kein Video-ID gefunden.]\n\n")
                report_file.write("   Status: FEHLER - Keine Video-ID gefunden.\n\n")
                continue

            try:
                text, language_code, is_generated = fetch_transcript(video_id, languages)
                success_count += 1
                source_type = "automatisch" if is_generated else "manuell"
                transcript_file.write(f"Sprache: {language_code} | Untertitel: {source_type}\n\n")
                transcript_file.write(text + "\n\n")
                report_file.write(f"   Status: OK | Sprache: {language_code} | Untertitel: {source_type}\n\n")
            except Exception as exc:
                fail_count += 1
                error_msg = normalize_text(str(exc))
                transcript_file.write(f"[Kein Transkript abrufbar: {error_msg}]\n\n")
                report_file.write(f"   Status: FEHLER - {error_msg}\n\n")

        report_file.write("Zusammenfassung\n")
        report_file.write(f"Erfolgreich: {success_count}\n")
        report_file.write(f"Fehlgeschlagen: {fail_count}\n")
        report_file.write(f"Textdatei: {transcript_path.resolve()}\n")

    return transcript_path, report_path


def main() -> int:
    if len(sys.argv) >= 2:
        playlist_url = sys.argv[1].strip()
    else:
        playlist_url = input("YouTube-Playlist-URL einfuegen: ").strip()

    if not playlist_url:
        print("Fehler: Keine Playlist-URL angegeben.")
        return 1

    languages = DEFAULT_LANGUAGES

    try:
        playlist_title, entries = get_playlist_entries(playlist_url)
        transcript_path, report_path = write_outputs(playlist_title, entries, languages)
    except Exception as exc:
        print(f"Fehler: {exc}")
        return 1

    print("Fertig.")
    print(f"Transkript: {transcript_path.resolve()}")
    print(f"Report:     {report_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
