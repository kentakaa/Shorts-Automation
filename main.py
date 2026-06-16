from modules.scraper import RedditScraper
from modules.ai_brain import NvidiaScriptGenerator
from modules.voice_engine import VoiceEngine
# from modules.video_engine import VideoEditor 

def run_pipeline():
    print("🚀 Automation Pipeline Started...\n")

    # Step 1: Scrape
    scraper = RedditScraper()
    raw_story = scraper.fetch_story() # Returns {'title': '...', 'content': '...'}
    
    if not raw_story:
        print("❌ Pipeline Stopped: No suitable story found.")
        return

    # Step 2: Generate Script
    ai_brain = NvidiaScriptGenerator()
    # Data Handshake: Passing only the content string
    final_script = ai_brain.generate_script(raw_story['content']) 
    
    if not final_script:
        print("❌ Pipeline Stopped: AI failed to generate script.")
        return

    # Step 3: Generate Voice
    voice = VoiceEngine()
    audio_path = voice.generate_audio(final_script)

    if not audio_path:
        print("❌ Pipeline Stopped: Audio generation failed.")
        return

    # Step 4: Video Editing (Placeholder)
    print("\n✅ Phase 1 & 2 Complete! Audio is ready.")
    print(f"📂 Location: {audio_path}")
    print("⏳ Next Step: Connecting the Video Engine...")

if __name__ == "__main__":
    run_pipeline()