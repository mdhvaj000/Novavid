import os
import json
import subprocess
from flask import Flask, request, render_template_string
from src.studio_engine import VIDEO_SIZES, research_and_plan_video, load_learned_skills

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Novavid AI Video Studio</title>
    <style>
        body { font-family: sans-serif; background: #0f172a; color: #f8fafc; padding: 16px; max-width: 600px; margin: auto; }
        h1 { color: #38bdf8; text-align: center; font-size: 24px; }
        label { display: block; margin-top: 14px; font-weight: bold; color: #cbd5e1; }
        textarea, select, input { width: 100%; padding: 10px; margin-top: 6px; border-radius: 8px; border: 1px solid #334155; background: #1e293b; color: white; box-sizing: border-box; }
        button { width: 100%; padding: 14px; margin-top: 20px; background: #0284c7; color: white; border: none; border-radius: 8px; font-size: 16px; font-weight: bold; cursor: pointer; }
        button:hover { background: #0369a1; }
        .card { background: #1e293b; padding: 14px; border-radius: 10px; margin-top: 16px; border: 1px solid #334155; }
        .success { background: #064e3b; border-color: #10b981; padding: 12px; border-radius: 8px; margin-top: 16px; }
        a { color: #38bdf8; }
    </style>
</head>
<body>
    <h1>🎬 Novavid AI Studio</h1>
    <div class="card">
        <b>🧠 AI Learned Skills:</b> {{ skill_count }} techniques stored in memory
    </div>
    <form method="POST" enctype="multipart/form-data">
        <label>✍️ Video Topic / Detailed Prompt:</label>
        <textarea name="prompt" rows="4" placeholder="Describe your video idea..." required></textarea>

        <label>📐 Video Size / Aspect Ratio:</label>
        <select name="size_key">
            {% for size in sizes %}
            <option value="{{ size }}">{{ size }}</option>
            {% endfor %}
        </select>

        <label>🎨 Composition Style:</label>
        <select name="composition_style">
            <option>Cinematic Storytelling</option>
            <option>Technical & Educational Documentary</option>
            <option>High-Energy Montage & Reels</option>
            <option>Split-Screen & Picture-in-Picture</option>
            <option>News & Explainer Broadcast</option>
        </select>

        <label>⏱️ Video Duration (5 to 10 Minutes):</label>
        <select name="duration_min">
            <option value="5">5 Minutes</option>
            <option value="6" selected>6 Minutes</option>
            <option value="7">7 Minutes</option>
            <option value="8">8 Minutes</option>
            <option value="9">9 Minutes</option>
            <option value="10">10 Minutes</option>
        </select>

        <label>🗣️ Voiceover Language:</label>
        <select name="language">
            <option value="Gujarati">Gujarati</option>
            <option value="Hindi">Hindi</option>
            <option value="English">English</option>
        </select>

        <label>📁 Attach Photos & Videos:</label>
        <input type="file" name="media_files" multiple accept="image/*,video/*">

        <button type="submit">🚀 Research, Plan & Auto-Render on Cloud</button>
    </form>

    {% if message %}
    <div class="success">
        {{ message | safe }}
    </div>
    {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    message = ""
    skills = load_learned_skills()
    if request.method == "POST":
        prompt = request.form.get("prompt")
        size_key = request.form.get("size_key")
        composition_style = request.form.get("composition_style")
        duration_min = int(request.form.get("duration_min", 6))
        language = request.form.get("language", "Gujarati")

        os.makedirs("inputs", exist_ok=True)
        saved_paths = []
        for file in request.files.getlist("media_files"):
            if file and file.filename:
                path = os.path.join("inputs", file.filename)
                file.save(path)
                saved_paths.append(path)

        blueprint = research_and_plan_video(
            prompt=prompt,
            media_paths=saved_paths,
            size_key=size_key,
            composition_style=composition_style,
            duration_min=duration_min,
            language=language
        )
        blueprint["selected_size"] = size_key
        blueprint["selected_language"] = language

        os.makedirs("output", exist_ok=True)
        with open("output/current_blueprint.json", "w", encoding="utf-8") as f:
            json.dump(blueprint, f, indent=2, ensure_ascii=False)

        try:
            subprocess.run(["git", "add", "inputs/", "output/current_blueprint.json", "memory/"], check=True)
            subprocess.run(["git", "commit", "-m", "Auto-trigger Novavid Cloud Render"], check=True)
            subprocess.run(["git", "push", "origin", "main"], check=True)
            message = f"✅ <b>{blueprint.get('title')}</b> blueprint created and pushed to GitHub Cloud!<br><br>👉 <a href='https://github.com/mdhvaj000/Novavid/actions' target='_blank'>Open GitHub Actions to Download Video</a>"
        except Exception as e:
            message = f"⚠️ Blueprint saved locally, but GitHub push had an issue: {e}"

    return render_template_string(
        HTML_TEMPLATE,
        sizes=list(VIDEO_SIZES.keys()),
        skill_count=len(skills["learned_techniques"]),
        message=message
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
