import os
import subprocess
from config import AUDIO_DIR


def get_audio_path(youtube_id):
    """Get the path to the cached audio file, downloading if needed."""
    audio_path = os.path.join(AUDIO_DIR, f"{youtube_id}.mp3")
    if os.path.exists(audio_path):
        return audio_path

    os.makedirs(AUDIO_DIR, exist_ok=True)

    url = f"https://www.youtube.com/watch?v={youtube_id}"
    output_template = os.path.join(AUDIO_DIR, f"{youtube_id}.%(ext)s")

    cmd = [
        "yt-dlp",
        "-x",
        "--audio-format", "mp3",
        "--audio-quality", "5",
        "-o", output_template,
        "--no-playlist",
        url,
    ]

    subprocess.run(cmd, check=True, capture_output=True, text=True)

    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio download failed for {youtube_id}")

    return audio_path


def is_audio_cached(youtube_id):
    """Check if audio is already downloaded."""
    audio_path = os.path.join(AUDIO_DIR, f"{youtube_id}.mp3")
    return os.path.exists(audio_path)
