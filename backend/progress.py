from backend.db import get_db


def save_practice_result(material_id, sentence_index, original_text,
                         transcribed_text, accuracy):
    conn = get_db()
    conn.execute(
        """INSERT INTO practice_sessions
           (material_id, sentence_index, original_text, transcribed_text, accuracy)
           VALUES (?, ?, ?, ?, ?)""",
        (material_id, sentence_index, original_text, transcribed_text, accuracy),
    )
    conn.commit()
    conn.close()


def get_progress_summary():
    conn = get_db()

    # Overall stats
    overall = conn.execute("""
        SELECT
            COUNT(*) as total_practices,
            COUNT(DISTINCT material_id) as materials_practiced,
            ROUND(AVG(accuracy), 1) as avg_accuracy
        FROM practice_sessions
    """).fetchone()

    # Per-material stats
    by_material = conn.execute("""
        SELECT
            material_id,
            COUNT(*) as practice_count,
            COUNT(DISTINCT sentence_index) as sentences_practiced,
            ROUND(AVG(accuracy), 1) as avg_accuracy,
            ROUND(MAX(accuracy), 1) as best_accuracy,
            MAX(created_at) as last_practiced
        FROM practice_sessions
        GROUP BY material_id
        ORDER BY last_practiced DESC
    """).fetchall()

    # Recent sessions (last 20)
    recent = conn.execute("""
        SELECT material_id, sentence_index, original_text,
               transcribed_text, accuracy, created_at
        FROM practice_sessions
        ORDER BY created_at DESC
        LIMIT 20
    """).fetchall()

    # Daily stats (last 7 days)
    daily = conn.execute("""
        SELECT
            DATE(created_at) as date,
            COUNT(*) as practice_count,
            ROUND(AVG(accuracy), 1) as avg_accuracy
        FROM practice_sessions
        WHERE created_at >= DATE('now', '-7 days')
        GROUP BY DATE(created_at)
        ORDER BY date DESC
    """).fetchall()

    conn.close()

    return {
        "overall": {
            "total_practices": overall["total_practices"],
            "materials_practiced": overall["materials_practiced"],
            "avg_accuracy": overall["avg_accuracy"] or 0,
        },
        "by_material": [dict(row) for row in by_material],
        "recent": [dict(row) for row in recent],
        "daily": [dict(row) for row in daily],
    }
