#!/bin/bash
cd "$(dirname "$0")" || exit 1

echo "================================"
echo "YouTube-Playlist zu Text"
echo "================================"
echo

if command -v python3 >/dev/null 2>&1; then
  PYTHON_CMD="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON_CMD="python"
else
  echo "Python wurde nicht gefunden. Bitte Python 3 installieren."
  read -r -p "Enter zum Beenden ..." _
  exit 1
fi

PLAYLIST_URL="$1"
if [ -z "$PLAYLIST_URL" ]; then
  read -r -p "Bitte YouTube-Playlist-URL einfuegen: " PLAYLIST_URL
fi

if [ -z "$PLAYLIST_URL" ]; then
  echo "Keine URL eingegeben."
  read -r -p "Enter zum Beenden ..." _
  exit 1
fi

echo
echo "Installiere benoetigte Pakete ..."
"$PYTHON_CMD" -m pip install --upgrade pip || exit 1
"$PYTHON_CMD" -m pip install yt-dlp youtube-transcript-api || exit 1

echo
echo "Starte Transkription ..."
"$PYTHON_CMD" playlist_transkript.py "$PLAYLIST_URL" || exit 1

echo
echo "Fertig. Die Dateien liegen im Ordner output."
read -r -p "Enter zum Beenden ..." _
