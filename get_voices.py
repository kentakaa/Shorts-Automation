import requests
import config

headers = {"xi-api-key": config.ELEVENLABS_API_KEY}
response = requests.get("https://api.elevenlabs.io/v1/voices", headers=headers)

print("\n✅ YOUR FREE ALLOWED VOICES:\n")
for voice in response.json().get('voices', []):
    # Sirf wahi voices print hongi jo completely free 'premade' category ki hain
    if voice.get('category') == 'premade':
        print(f"Name: {voice['name']}  -->  ID: {voice['voice_id']}")