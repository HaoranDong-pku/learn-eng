import re
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter


def fetch_transcript(youtube_id, segment_start=0, segment_end=None):
    """Fetch YouTube transcript and split into sentences with timestamps."""
    ytt_api = YouTubeTranscriptApi()
    transcript = ytt_api.fetch(youtube_id, languages=["en"])

    # Filter to segment range
    snippets = []
    for entry in transcript:
        start = entry.start
        duration = entry.duration
        end = start + duration
        if segment_end and start > segment_end:
            break
        if end < segment_start:
            continue
        snippets.append({
            "text": entry.text.replace("\n", " ").strip(),
            "start": start,
            "duration": duration,
        })

    if not snippets:
        return []

    # Merge snippets into sentences
    sentences = _merge_into_sentences(snippets)
    return sentences


def _merge_into_sentences(snippets):
    """Merge transcript snippets into proper sentences based on punctuation."""
    sentences = []
    current_text = ""
    current_start = None

    for snippet in snippets:
        text = snippet["text"]
        if not text:
            continue

        if current_start is None:
            current_start = snippet["start"]

        if current_text:
            current_text += " " + text
        else:
            current_text = text

        # Check if this snippet ends a sentence
        if re.search(r'[.!?][\s]*$', text):
            sentences.append({
                "text": _clean_text(current_text),
                "start": current_start,
                "end": snippet["start"] + snippet["duration"],
            })
            current_text = ""
            current_start = None

    # Don't lose trailing text that doesn't end with punctuation
    if current_text.strip():
        last = snippets[-1]
        sentences.append({
            "text": _clean_text(current_text),
            "start": current_start,
            "end": last["start"] + last["duration"],
        })

    # Post-process: split overly long sentences and merge very short ones
    sentences = _split_long_sentences(sentences)
    sentences = _merge_short_sentences(sentences)

    # Add index
    for i, s in enumerate(sentences):
        s["index"] = i

    return sentences


def _clean_text(text):
    """Clean up transcript text."""
    text = re.sub(r'\s+', ' ', text).strip()
    # Remove common transcript artifacts
    text = re.sub(r'\[.*?\]', '', text).strip()
    return text


def _split_long_sentences(sentences, max_words=30):
    """Split sentences that are too long at clause boundaries."""
    result = []
    for s in sentences:
        words = s["text"].split()
        if len(words) <= max_words:
            result.append(s)
            continue

        # Try to split at comma, semicolon, or conjunction
        text = s["text"]
        duration = s["end"] - s["start"]
        parts = re.split(r'(?<=[,;])\s+|\b(and|but|or|so|because|which|that|when|while)\s+', text)

        # re.split with a capturing group keeps the delimiters — rejoin them
        merged_parts = []
        i = 0
        while i < len(parts):
            chunk = parts[i] or ""
            # If next element is a captured conjunction, prepend it to the following chunk
            if i + 1 < len(parts) and parts[i + 1] is not None:
                conj = parts[i + 1]
                following = parts[i + 2] if i + 2 < len(parts) else ""
                if merged_parts:
                    merged_parts.append(conj + " " + (following or ""))
                else:
                    merged_parts.append(chunk + " " + conj + " " + (following or ""))
                i += 3
            else:
                if chunk.strip():
                    merged_parts.append(chunk)
                i += 1
        parts = [p for p in merged_parts if p.strip()]

        if len(parts) == 1:
            result.append(s)
            continue

        # Distribute time proportionally by character count
        total_chars = sum(len(p) for p in parts)
        current_time = s["start"]
        for part in parts:
            part = part.strip()
            if not part:
                continue
            part_duration = duration * (len(part) / total_chars)
            result.append({
                "text": part,
                "start": current_time,
                "end": current_time + part_duration,
            })
            current_time += part_duration

    return result


def _merge_short_sentences(sentences, min_words=3):
    """Merge very short sentences with the next one."""
    if not sentences:
        return sentences

    result = []
    i = 0
    while i < len(sentences):
        s = sentences[i]
        words = s["text"].split()
        if len(words) < min_words and i + 1 < len(sentences):
            next_s = sentences[i + 1]
            merged = {
                "text": s["text"] + " " + next_s["text"],
                "start": s["start"],
                "end": next_s["end"],
            }
            result.append(merged)
            i += 2
        else:
            result.append(s)
            i += 1

    return result
