# YouTube Downloader (Video & MP3)

A Python script to download YouTube videos and playlists easily. It supports both video (MP4 480p) and audio (MP3) formats.

## Features

- **Download Playlists**: Automatically detects playlist links and downloads all videos.
- **Select Range**: choose to download the whole playlist or start from a specific video.
- **Format Options**: Choose between Video (MP4) or Audio (MP3).
- **Auto-Translation**: Automatically translates video titles to English (configurable).
- **Manual Rename**: Option to manually rename files before downloading.

## Requirements

- Python 3.12+
- `yt-dlp` library (`pip install yt-dlp`)
- `deep-translator` library (`pip install deep-translator`)
- FFmpeg (for MP3 conversion)

## how to run

Double click `Run_Downloader.bat` to verify your python installation path is correct, or run:

```bash
python download_playlist.py
```
