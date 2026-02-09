import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
AUDIO_DIR = os.path.join(DATA_DIR, "audio")
RECORDINGS_DIR = os.path.join(DATA_DIR, "recordings")
MATERIALS_FILE = os.path.join(DATA_DIR, "materials.json")
DB_PATH = os.path.join(DATA_DIR, "progress.db")

WHISPER_MODEL = "base"
FLASK_PORT = 5000
FLASK_DEBUG = True
