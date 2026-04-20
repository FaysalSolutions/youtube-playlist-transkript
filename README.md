# YouTube Playlist Transcript Tool

A small Python tool to extract transcripts from YouTube playlist videos and save them as text files.

## Features

- Extracts all videos from a YouTube playlist
- Fetches available transcripts for each video
- Prioritizes German (`de`) and then English (`en`)
- Creates:
  - one combined text file with all transcripts
  - one report file with the processing status of each video
- Includes simple start scripts for Windows and Mac

## Files

- `playlist_transkript.py` – main Python script
- `windows_start.bat` – start script for Windows
- `mac_start.command` – start script for macOS
- `.gitignore` – ignores generated files and Python cache

## Requirements

- Python 3.10+
- Internet connection

## Installation

Install the required packages:

```bash
pip install yt-dlp youtube-transcript-api
