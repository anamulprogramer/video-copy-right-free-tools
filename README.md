# Video Copyright Safe Tool

This tool helps reduce copyright risk by:
- Removing original video audio
- Replacing original audio with your own safe/royalty-free audio
- Adding watermark/text branding
- Exporting MP4 video

Important: No tool can guarantee a video is copyright-free. Use only content you own, licensed content, CC0/public domain content, or content you have permission to use.

## Requirements

1. Install Python 3.10+
2. Install FFmpeg

### Windows FFmpeg Install
- Download FFmpeg from https://ffmpeg.org/
- Add FFmpeg `bin` folder to Windows PATH
- Check in CMD:
```bash
ffmpeg -version
```

## Setup

```bash
pip install -r requirements.txt
python app.py
```

Open browser:
```text
http://127.0.0.1:5000
```

## How to Use

1. Upload video.
2. Select:
   - Mute / Remove Original Audio
   - Replace With My Royalty-Free Audio
3. Optional: add watermark/channel name.
4. Click "Make Video Safer".
5. Download processed video.

## Best Legal-Safe Sources

Use content from:
- Your own recording
- Public domain archives
- CC0 stock footage/music
- Paid licensed stock sites
- YouTube Audio Library music with allowed license

Avoid:
- Movie clips
- TV/web series clips
- Sports clips
- Copyright songs
- Viral videos downloaded from social media
