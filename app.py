import os
import json
import subprocess
import streamlit as st
from src.studio_engine import VIDEO_SIZES, research_and_plan_video, load_learned_skills

st.set_page_config(page_title="Novavid AI Studio", layout="centered")
st.title("🎬 Novavid - Autonomous AI Video Studio")

with st.sidebar:
    st.header("🧠 AI Self-Training Memory")
    skills = load_learned_skills()
    st.write(f"Learned Techniques: {len(skills['learned_techniques'])}")
    for s in skills["learned_techniques"][-5:]:
        st.caption(f"• {s}")

prompt = st.text_area("✍️ Enter Video Topic / Detailed Prompt:", height=120)

col1, col2 = st.columns(2)
with col1:
    size_key = st.selectbox("📐 Video Size / Aspect Ratio:", list(VIDEO_SIZES.keys()))
    duration_min = st.slider("⏱️ Video Duration (Minutes):", min_value=5, max_value=10, value=6)

with col2:
    composition_style = st.selectbox(
        "🎨 Composition Style:",
        [
            "Cinematic Storytelling",
            "Technical & Educational Documentary",
            "High-Energy Montage & Reels",
            "Split-Screen & Picture-in-Picture",
            "News & Explainer Broadcast"
        ]
    )
    language = st.selectbox("🗣️ Voiceover Language:", ["Gujarati", "Hindi", "English"])

uploaded_files = st.file_uploader(
    "📁 Attach Your Photos & Videos:",
    type=["jpg", "jpeg", "png", "webp", "mp4", "mov"],
    accept_multiple_files=True
)

def auto_push_to_github():
    subprocess.run(["git", "add", "inputs/", "output/current_blueprint.json", "memory/"], check=True)
    subprocess.run(["git", "commit", "-m", "Auto-trigger Novavid Cloud Render"], check=True)
    subprocess.run(["git", "push", "origin", "main"], check=True)

if st.button("🚀 Research, Build Blueprint & Auto-Render on Cloud", use_container_width=True):
    if not prompt:
        st.error("Please enter a prompt first!")
    else:
        os.makedirs("inputs", exist_ok=True)
        saved_paths = []
        for file in uploaded_files:
            file_path = os.path.join("inputs", file.name)
            with open(file_path, "wb") as f:
                f.write(file.getbuffer())
            saved_paths.append(file_path)

        with st.spinner("🌐 Step 1/2: AI is researching the internet & designing your 5-10 min composition..."):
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

        with st.spinner("☁️ Step 2/2: Pushing files to GitHub Cloud to start video rendering..."):
            try:
                auto_push_to_github()
                st.success(f"✅ Success! '{blueprint.get('title', 'Novavid Project')}' is now rendering on GitHub Actions!")
                st.markdown("👉 **[Open GitHub Actions to Download Video](https://github.com/mdhvaj000/Novavid/actions)**")
            except Exception as e:
                st.warning(f"Blueprint saved locally, but Git push failed: {e}")

        st.json(blueprint)
