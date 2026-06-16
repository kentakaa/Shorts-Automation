import requests
import os
import config

class VoiceEngine:
    def __init__(self):
        self.api_key = config.ELEVENLABS_API_KEY
        self.voice_id = config.ELEVENLABS_VOICE_ID
        self.url = f"https://api.elevenlabs.io/v1/text-to-speech/{self.voice_id}"
        
        # Ensure temp directory exists
        if not os.path.exists("temp"):
            os.makedirs("temp")
            
        print("✅ Voice Engine Initialized.")

    def generate_audio(self, text, output_filename="voiceover.mp3"):
        if not self.api_key:
            print("❌ ElevenLabs API key missing in config.")
            return None

        print("🎙️ Requesting ElevenLabs audio generation...")
        output_path = os.path.join("temp", output_filename)
        
        headers = {
            "Accept": "audio/mpeg",
            "Content-Type": "application/json",
            "xi-api-key": self.api_key
        }
        
        data = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {
                "stability": 0.4,
                "similarity_boost": 0.85
            }
        }
        
        try:
            response = requests.post(self.url, json=data, headers=headers)
            
            if response.status_code == 200:
                with open(output_path, "wb") as f:
                    f.write(response.content)
                print(f"💾 Audio saved successfully: {output_path}")
                return output_path
            else:
                print(f"❌ ElevenLabs API Error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Voice Engine Connection Error: {e}")
            return None