import os
from flask import Flask, request, jsonify, render_template, send_file
from config import FLASK_PORT, FLASK_DEBUG
from backend.db import init_db
from backend.materials import get_materials, get_material_by_id
from backend.custom_materials import add_custom_material, delete_custom_material
from backend.transcripts import fetch_transcript
from backend.audio_download import get_audio_path, is_audio_cached
from backend.speech_analysis import analyze_recording
from backend.progress import save_practice_result, get_progress_summary

app = Flask(
    __name__,
    template_folder="frontend/templates",
    static_folder="frontend/static",
)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/practice/<material_id>")
def practice(material_id):
    material = get_material_by_id(material_id)
    if not material:
        return "Material not found", 404
    return render_template("practice.html", material=material)


@app.route("/progress")
def progress_page():
    return render_template("progress.html")


# --- API Routes ---

@app.route("/api/materials")
def api_materials():
    difficulty = request.args.get("difficulty")
    materials = get_materials(difficulty)
    # Add cached status
    for m in materials:
        m["audio_cached"] = is_audio_cached(m["youtube_id"])
    return jsonify(materials)


@app.route("/api/transcript/<material_id>")
def api_transcript(material_id):
    material = get_material_by_id(material_id)
    if not material:
        return jsonify({"error": "Material not found"}), 404

    try:
        sentences = fetch_transcript(
            material["youtube_id"],
            material.get("segment_start", 0),
            material.get("segment_end"),
        )
        return jsonify({"sentences": sentences, "material": material})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/audio/status/<material_id>")
def api_audio_status(material_id):
    material = get_material_by_id(material_id)
    if not material:
        return jsonify({"error": "Material not found"}), 404
    cached = is_audio_cached(material["youtube_id"])
    return jsonify({"cached": cached})


@app.route("/api/audio/<material_id>")
def api_audio(material_id):
    material = get_material_by_id(material_id)
    if not material:
        return jsonify({"error": "Material not found"}), 404

    try:
        audio_path = get_audio_path(material["youtube_id"])
        return send_file(audio_path, mimetype="audio/mpeg")
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    if "audio" not in request.files:
        return jsonify({"error": "No audio file provided"}), 400

    audio_file = request.files["audio"]
    original_text = request.form.get("original_text", "")
    material_id = request.form.get("material_id", "")
    sentence_index = request.form.get("sentence_index", 0, type=int)

    if not original_text:
        return jsonify({"error": "No original text provided"}), 400

    try:
        audio_data = audio_file.read()
        result = analyze_recording(audio_data, original_text)

        # Save to progress DB
        save_practice_result(
            material_id=material_id,
            sentence_index=sentence_index,
            original_text=original_text,
            transcribed_text=result["transcribed_text"],
            accuracy=result["accuracy"],
        )

        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/progress")
def api_progress():
    try:
        summary = get_progress_summary()
        return jsonify(summary)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/materials/add", methods=["POST"])
def api_add_material():
    data = request.get_json()
    if not data or not data.get("url"):
        return jsonify({"error": "请提供 YouTube 链接 / Please provide a YouTube URL"}), 400
    try:
        material = add_custom_material(data["url"])
        return jsonify(material), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 422
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/materials/custom/<material_id>", methods=["DELETE"])
def api_delete_material(material_id):
    deleted = delete_custom_material(material_id)
    if deleted:
        return jsonify({"success": True})
    return jsonify({"error": "Material not found"}), 404


if __name__ == "__main__":
    init_db()
    app.run(port=FLASK_PORT, debug=FLASK_DEBUG)
