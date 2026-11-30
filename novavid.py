import os
import sys
import json
import glob
import time
import subprocess
from src.system_core import check_live_internet, load_unified_memory
from src.ai_trainer import train_novavid_on_internet
from src.studio_engine import VIDEO_SIZES, research_and_plan_video

def main():
    print("\n=== 🎬 NOVAVID - 100% INTERCONNECTED LIVE AI VIDEO SYSTEM ===")

    if not check_live_internet():
        print("❌ Error: Live internet connection is required. Please check your network.")
        sys.exit(1)
    print("🟢 Live Internet Connection: ACTIVE & VERIFIED")

    # Sync latest state with GitHub Cloud first
    subprocess.run(["git", "pull", "--rebase", "origin", "main"], check=False)

    train_choice = input("\n🧠 Run Live Internet Self-Training on all AI Video Tools? (y/n) [default y]: ").strip().lower() or "y"
    if train_choice == "y":
        train_novavid_on_internet()

    mem = load_unified_memory()
    print(f"🔗 Unified Memory Synced: {len(mem['master'].get('global_ai_tools_studied', []))} Global AI Tools | {len(mem['skills']['learned_techniques'])} Learned Skills")

    prompt = input("\n✍️ Enter Video Topic / Detailed Prompt: ").strip()
    if not prompt:
        print("❌ Error: Prompt cannot be empty.")
        sys.exit(1)

    sizes = list(VIDEO_SIZES.keys())
    print("\n📐 Select Video Size / Aspect Ratio:")
    for i, s in enumerate(sizes, 1):
        print(f"  {i}. {s}")
    size_choice = input("Enter number (1-6) [default 1]: ").strip() or "1"
    size_key = sizes[int(size_choice) - 1] if size_choice.isdigit() and 1 <= int(size_choice) <= len(sizes) else sizes[0]

    styles = [
        "Cinematic Storytelling",
        "Technical & Educational Documentary",
        "High-Energy Montage & Reels",
        "Split-Screen & Picture-in-Picture",
        "News & Explainer Broadcast"
    ]
    print("\n🎨 Select Composition Style:")
    for i, st in enumerate(styles, 1):
        print(f"  {i}. {st}")
    style_choice = input("Enter number (1-5) [default 1]: ").strip() or "1"
    composition_style = styles[int(style_choice) - 1] if style_choice.isdigit() and 1 <= int(style_choice) <= len(styles) else styles[0]

    dur_input = input("\n⏱️ Enter Duration in Minutes (5 to 10) [default 6]: ").strip() or "6"
    duration_min = max(5, min(10, int(dur_input))) if dur_input.isdigit() else 6

    langs = ["Gujarati", "Hindi", "English"]
    print("\n🗣️ Select Voiceover Language:")
    for i, lg in enumerate(langs, 1):
        print(f"  {i}. {lg}")
    lang_choice = input("Enter number (1-3) [default 1]: ").strip() or "1"
    language = langs[int(lang_choice) - 1] if lang_choice.isdigit() and 1 <= int(lang_choice) <= len(langs) else "Gujarati"

    os.makedirs("inputs", exist_ok=True)
    media_paths = glob.glob("inputs/*")
    print(f"\n📁 Attached Media Files in 'inputs/': {len(media_paths)}")

    print("\n🌐 Step 1/3: Live Internet Research & Master Blueprint Synthesis...")
    blueprint = research_and_plan_video(
        prompt=prompt,
        media_paths=media_paths,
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

    print(f"✅ Blueprint Ready: {blueprint.get('title', 'Novavid Project')} ({le
cat << 'EOF' > .github/workflows/render.yml
name: Novavid Live Cloud Video Render

on:
  push:
    paths:
      - 'output/current_blueprint.json'
      - 'inputs/**'
  workflow_dispatch:

jobs:
  render-video:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout Interconnected Repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install FFmpeg & Edge-TTS
        run: |
          sudo apt-get update && sudo apt-get install -y ffmpeg
          pip install edge-tts

      - name: Sync Live AI Training on Cloud
        env:
          GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
        run: |
          python -m src.ai_trainer

      - name: Render 5-10 Minute Interconnected Video
        env:
          GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
        run: |
          python -m src.video_builder

      - name: Upload Final Video Artifact
        uses: actions/upload-artifact@v4
        with:
          name: Novavid-Final-Video
          path: output/Novavid_Final_Video.mp4
          retention-days: 7
