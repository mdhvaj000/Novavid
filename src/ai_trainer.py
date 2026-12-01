from src.system_core import call_live_gemini, save_unified_memory, MASTER_DB

def train_novavid_on_internet():
    print("🌐 Novavid AI Trainer: Connecting live to the internet to study HeyGen, Kling AI, Google Veo, Leonardo AI, and Runway Gen-3 cinematography techniques...")

    training_prompt = """
    You are the Chief AI Architect & Master Film Director training 'Novavid' to become the world's best 5-10 minute AI video generator.
    Search the live internet right now (2026) for:
    1. All top AI video generation models, tools, services, and APIs (Google Veo, Sora, Runway, Kling, LTX-Video, Wan 2.1, HeyGen, ElevenLabs, FFmpeg advanced filters).
    2. Best techniques to maintain 100% character face, voice, lighting, and background continuity across multi-scene 5-10 minute videos.
    3. Advanced camera movements, color grading LUTs, pacing, sound design (audio ducking), and dynamic retention hooks.
    4. Exact FFmpeg filter chains for professional transitions, zoompan, Ken Burns, split-screen, and crisp typography.

    Return ONLY valid JSON with this exact schema:
    {
      "global_ai_tools_studied": ["tool 1", "tool 2"],
      "continuity_master_rules": ["rule 1", "rule 2"],
      "cinematic_prompt_formulas": ["formula 1", "formula 2"],
      "editing_and_pacing_secrets": ["secret 1", "secret 2"],
      "ffmpeg_pro_techniques": ["technique 1", "technique 2"]
    }
    """

    knowledge, model, searched = call_live_gemini([{"text": training_prompt}], use_search=True, expect_json=True)
    save_unified_memory(master_update=knowledge)
    print(f"✅ Live Training Complete via {model} (Web Search: {searched})! Studied {len(knowledge.get('global_ai_tools_studied', []))} AI tools -> Saved to {MASTER_DB}.")
    return knowledge

if __name__ == "__main__":
    train_novavid_on_internet()
