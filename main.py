import json
import os
import time
from modules.scraper import RedditScraper
from modules.ai_brain import NvidiaScriptGenerator
from modules.voice_engine import VoiceEngine
from modules.drive_engine import DriveEngine  

def run_pipeline():
    print("🚀 Automation Batch Pipeline Started...\n")

    # Step 1: Scrape a Batch of 3
    scraper = RedditScraper()
    stories_batch = scraper.fetch_batch_stories(batch_size=3) 
    
    if not stories_batch:
        print("❌ Pipeline Stopped: No suitable stories found.")
        return

    print(f"🚀 Found {len(stories_batch)} stories. Starting AI Production...\n")

    ai_brain = NvidiaScriptGenerator()
    voice = VoiceEngine()
    drive = DriveEngine()

    # Loop through each story
    for index, story in enumerate(stories_batch):
        print(f"{'='*45}")
        print(f"🎬 Processing Story {index + 1} of {len(stories_batch)}")
        print(f"🆔 Post ID: {story['id']}")
        print(f"{'='*45}")

        # Step 2: Generate Script
        final_script = ai_brain.generate_script(story['content']) 
        
        if not final_script:
            print(f"⚠️ AI failed to generate script for story {index+1}. Skipping to next...")
            continue

        # Step 3: Generate Voice
        raw_audio_path = voice.generate_audio(final_script)

        if not raw_audio_path:
            print(f"⚠️ Audio generation failed for story {index+1}. Skipping to next...")
            continue

        # Rename audio file to be unique (e.g., task_1a2b3c_voiceover.mp3)
        unique_audio_name = f"task_{story['id']}_voiceover.mp3"
        unique_audio_path = os.path.join("temp", unique_audio_name)
        
        # Safely rename the file so Drive gets a unique name
        if os.path.exists(raw_audio_path):
            if os.path.exists(unique_audio_path):
                os.remove(unique_audio_path) # Delete if old one exists
            os.rename(raw_audio_path, unique_audio_path)
        else:
            unique_audio_path = raw_audio_path

        # Step 4: Push to Google Drive
        print("\n☁️ Preparing Payload for Google Drive Sync...")
        try:
            # Making the JSON filename unique too
            meta_payload_path = os.path.join("temp", f"story_meta_{story['id']}.json")
            with open(meta_payload_path, "w", encoding="utf-8") as f:
                json.dump(story, f, indent=4)
            print(f"📦 Metadata payload created at: {meta_payload_path}")

            print(f"📤 Uploading Audio ({unique_audio_path}) to Drive...")
            drive.upload_to_queue(unique_audio_path)
            
            print(f"✅ Producer Data for Story {index + 1} successfully pushed to Drive!")

        except Exception as e:
            print(f"❌ Drive Sync Failed for Story {index + 1}: {e}")
            continue

        # Step 5: Rest before the next story
        if index < len(stories_batch) - 1:
            print(f"\n⏳ Cooling down CPU for 5 seconds before Story {index + 2}...")
            time.sleep(5)

    print("\n✅ BATCH PROCESSING COMPLETE! All Audios and Metadata are on Drive.")
    print("⏳ Next Step: Connecting the Video Engine...")

if __name__ == "__main__":
    run_pipeline()