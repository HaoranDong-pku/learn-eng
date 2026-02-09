import os
import re
import difflib
import uuid
import whisper
from config import RECORDINGS_DIR, WHISPER_MODEL

_model = None


def get_model():
    global _model
    if _model is None:
        _model = whisper.load_model(WHISPER_MODEL)
    return _model


def analyze_recording(audio_data, original_text):
    """Analyze a user recording against the original text.

    Args:
        audio_data: Raw audio bytes (WebM format from browser)
        original_text: The original sentence text to compare against

    Returns:
        dict with accuracy score and word-by-word comparison
    """
    # Save recording to temp file
    os.makedirs(RECORDINGS_DIR, exist_ok=True)
    recording_id = str(uuid.uuid4())
    recording_path = os.path.join(RECORDINGS_DIR, f"{recording_id}.webm")

    with open(recording_path, "wb") as f:
        f.write(audio_data)

    try:
        # Transcribe with Whisper
        model = get_model()
        result = model.transcribe(recording_path, language="en")
        transcribed_text = result["text"].strip()

        # Compare texts
        comparison = compare_texts(original_text, transcribed_text)

        return {
            "recording_id": recording_id,
            "transcribed_text": transcribed_text,
            "original_text": original_text,
            "accuracy": comparison["accuracy"],
            "words": comparison["words"],
        }
    except Exception as e:
        # Clean up on error
        if os.path.exists(recording_path):
            os.remove(recording_path)
        raise e


def compare_texts(original, transcribed):
    """Compare original and transcribed text word by word."""
    orig_words = _normalize(original).split()
    trans_words = _normalize(transcribed).split()

    matcher = difflib.SequenceMatcher(None, orig_words, trans_words)
    words = []
    correct_count = 0

    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal":
            for k in range(i1, i2):
                words.append({"word": orig_words[k], "status": "correct"})
                correct_count += 1
        elif op == "replace":
            for k in range(i1, i2):
                got = trans_words[j1 + k - i1] if (j1 + k - i1) < j2 else ""
                words.append({
                    "word": orig_words[k],
                    "status": "wrong",
                    "got": got,
                })
        elif op == "delete":
            for k in range(i1, i2):
                words.append({"word": orig_words[k], "status": "missed"})
        elif op == "insert":
            for k in range(j1, j2):
                words.append({
                    "word": trans_words[k],
                    "status": "extra",
                })

    total = len(orig_words) if orig_words else 1
    accuracy = round(correct_count / total * 100, 1)

    return {"accuracy": accuracy, "words": words}


def _normalize(text):
    """Normalize text for comparison: lowercase, remove punctuation."""
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text
