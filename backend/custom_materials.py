import re
import json
import subprocess
from backend.db import get_db


def extract_youtube_id(url):
    """Extract YouTube video ID from various URL formats or a raw 11-char ID."""
    url = url.strip()
    # Raw 11-character video ID
    if re.fullmatch(r'[A-Za-z0-9_-]{11}', url):
        return url
    patterns = [
        r'(?:youtube\.com/watch\?.*v=)([A-Za-z0-9_-]{11})',
        r'(?:youtu\.be/)([A-Za-z0-9_-]{11})',
        r'(?:youtube\.com/embed/)([A-Za-z0-9_-]{11})',
        r'(?:youtube\.com/shorts/)([A-Za-z0-9_-]{11})',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def fetch_video_metadata(youtube_id):
    """Use yt-dlp to get video title and channel name."""
    result = subprocess.run(
        ['yt-dlp', '--dump-json', '--no-download', f'https://www.youtube.com/watch?v={youtube_id}'],
        capture_output=True, text=True, timeout=30,
    )
    if result.returncode != 0:
        raise RuntimeError(f"yt-dlp failed: {result.stderr.strip()}")
    info = json.loads(result.stdout)
    return {
        'title': info.get('title', 'Unknown Title'),
        'channel': info.get('channel', info.get('uploader', 'Unknown')),
        'duration': info.get('duration', 0),
    }


def calculate_wpm_and_classify(youtube_id):
    """Fetch English subtitles via youtube-transcript-api, compute WPM, classify difficulty."""
    from youtube_transcript_api import YouTubeTranscriptApi

    ytt_api = YouTubeTranscriptApi()
    try:
        transcript = ytt_api.fetch(youtube_id, languages=['en', 'en-US', 'en-GB'])
    except Exception:
        raise RuntimeError("无法获取英文字幕 / No English subtitles available for this video")

    entries = list(transcript)
    if not entries:
        raise RuntimeError("字幕为空 / Subtitle track is empty")

    total_words = sum(len(e.text.split()) for e in entries)
    start_time = entries[0].start
    last = entries[-1]
    end_time = last.start + last.duration
    effective_minutes = (end_time - start_time) / 60.0

    if effective_minutes <= 0:
        raise RuntimeError("字幕时长无效 / Invalid subtitle duration")

    wpm = round(total_words / effective_minutes)

    if wpm < 140:
        difficulty = 'beginner'
    elif wpm <= 160:
        difficulty = 'intermediate'
    else:
        difficulty = 'upper'

    return {'wpm': wpm, 'difficulty': difficulty, 'duration': end_time}


def add_custom_material(url):
    """Full pipeline: parse URL -> check dup -> metadata -> WPM -> save to DB."""
    youtube_id = extract_youtube_id(url)
    if not youtube_id:
        raise ValueError("无效的 YouTube 链接 / Invalid YouTube URL")

    # Check duplicate
    db = get_db()
    existing = db.execute(
        "SELECT id FROM custom_materials WHERE youtube_id = ?", (youtube_id,)
    ).fetchone()
    if existing:
        db.close()
        raise ValueError("该视频已添加过 / This video has already been added")

    # Fetch metadata
    meta = fetch_video_metadata(youtube_id)

    # Calculate WPM and classify
    wpm_info = calculate_wpm_and_classify(youtube_id)

    material_id = f"custom_{youtube_id}"
    db.execute(
        """INSERT INTO custom_materials
           (id, youtube_id, title, speaker, difficulty, wpm, segment_start, segment_end)
           VALUES (?, ?, ?, ?, ?, ?, 0, ?)""",
        (material_id, youtube_id, meta['title'], meta['channel'],
         wpm_info['difficulty'], wpm_info['wpm'], wpm_info['duration']),
    )
    db.commit()

    material = {
        'id': material_id,
        'youtube_id': youtube_id,
        'title': meta['title'],
        'speaker': meta['channel'],
        'difficulty': wpm_info['difficulty'],
        'wpm': wpm_info['wpm'],
        'description_zh': '用户添加的自定义材料',
        'segment_start': 0,
        'segment_end': wpm_info['duration'],
        'source': 'custom',
    }
    db.close()
    return material


def get_all_custom_materials():
    """Return all custom materials as list of dicts."""
    db = get_db()
    rows = db.execute(
        "SELECT id, youtube_id, title, speaker, difficulty, wpm, "
        "description_zh, segment_start, segment_end FROM custom_materials "
        "ORDER BY created_at DESC"
    ).fetchall()
    db.close()
    return [_row_to_dict(r) for r in rows]


def get_custom_material_by_id(material_id):
    """Return a single custom material dict or None."""
    db = get_db()
    row = db.execute(
        "SELECT id, youtube_id, title, speaker, difficulty, wpm, "
        "description_zh, segment_start, segment_end FROM custom_materials WHERE id = ?",
        (material_id,),
    ).fetchone()
    db.close()
    if row:
        return _row_to_dict(row)
    return None


def delete_custom_material(material_id):
    """Delete a custom material by id. Returns True if deleted."""
    db = get_db()
    cursor = db.execute("DELETE FROM custom_materials WHERE id = ?", (material_id,))
    db.commit()
    deleted = cursor.rowcount > 0
    db.close()
    return deleted


def _row_to_dict(row):
    return {
        'id': row['id'],
        'youtube_id': row['youtube_id'],
        'title': row['title'],
        'speaker': row['speaker'],
        'difficulty': row['difficulty'],
        'wpm': row['wpm'],
        'description_zh': row['description_zh'],
        'segment_start': row['segment_start'],
        'segment_end': row['segment_end'],
        'source': 'custom',
    }
