import os
import json
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload 

# Yahan apne local PC ke folder ka path daal de (Same as Instagram script)
COMPLETED_DIR = r"Completed_Jobs"

class YouTubeEngine:
    def __init__(self):
        self.SCOPES = ['https://www.googleapis.com/auth/youtube.upload']
        self.CLIENT_SECRET_FILE = 'modules/client_secret.json'
        self.TOKEN_FILE = 'modules/youtube_token.json'
        
        print("🔧 Booting up YouTube API Engine...")
        self.youtube = self._authenticate()

    def _authenticate(self):
        creds = None
        if os.path.exists(self.TOKEN_FILE):
            creds = Credentials.from_authorized_user_file(self.TOKEN_FILE, self.SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                print("🔄 Token expired. Refreshing automatically in background...")
                creds.refresh(Request())
            else:
                print("🌐 First time setup: Opening browser for YouTube Login...")
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.CLIENT_SECRET_FILE, self.SCOPES
                )
                creds = flow.run_local_server(port=0)
                
            with open(self.TOKEN_FILE, 'w') as token:
                token.write(creds.to_json())
                print("✅ YouTube OAuth Token securely saved!")

        return build('youtube', 'v3', credentials=creds)

    def upload_video(self, video_path, title, description, tags):
        print(f"🚀 Preparing to upload: {os.path.basename(video_path)}")

        body = {
            'snippet': {
                'title': title,
                'description': description,
                'tags': tags,
                'categoryId': '24' 
            },
            'status': {
                'privacyStatus': 'public', # 🟢 Set to Public now!
                'selfDeclaredMadeForKids': False
            }
        }

        media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype='video/mp4')

        request = self.youtube.videos().insert(
            part=','.join(body.keys()),
            body=body,
            media_body=media
        )

        response = None
        print("📤 Starting chunked upload to YouTube...")
        while response is None:
            status, response = request.next_chunk()
            if status:
                progress = int(status.progress() * 100)
                print(f"⏳ Uploading... {progress}%")

        print("✅ BINGO! Video Uploaded Successfully!")
        print(f"🔗 YouTube Link: https://youtube.com/shorts/{response['id']}")
        
        return response['id']


# --- AUTOMATED ORCHESTRATOR ---
def auto_upload_youtube():
    if not os.path.exists(COMPLETED_DIR):
        print(f"❌ Folder not found: {COMPLETED_DIR}")
        return

    mp4_files = [f for f in os.listdir(COMPLETED_DIR) if f.endswith('.mp4')]
    if not mp4_files:
        print("📭 Completed folder khali hai. Koi nayi video nahi mili.")
        return

    # 1. Target Video & JSON mapping
    target_video = mp4_files[0]
    video_path = os.path.join(COMPLETED_DIR, target_video)
    
    base_name = os.path.splitext(target_video)[0]
    parts = base_name.split('_')
    task_id = parts[-1] if len(parts) > 1 else ""
    
    json_filename = f"story_meta_{task_id}.json"
    json_path = os.path.join(COMPLETED_DIR, json_filename)
    
    # 2. Extract Metadata (Placeholder for your future AI script)
    title = "My Daily Thoughts 🌿 #shorts"
    description = "Unspoken truths and deep thoughts... Like and Subscribe!"
    tags = ["confession", "storytime", "relatable"]
    
    if os.path.exists(json_path):
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Use JSON title if available
            title = f"{data.get('title', 'Confession')} #shorts"[:100] # YT limit 100 chars
            print(f"📄 Basic metadata fetched from JSON: {title}")

    # 3. Fire the Engine
    yt_engine = YouTubeEngine()
    try:
        video_id = yt_engine.upload_video(video_path, title, description, tags)
        
        if video_id:
            # 4. THE STATE MANAGEMENT & DELETE LOGIC
            print("\n🧹 Initiating State Check & Cleanup Protocol...")
            if os.path.exists(json_path):
                with open(json_path, 'r', encoding='utf-8') as f:
                    state_data = json.load(f)
                
                # YT upload flag true kar do
                state_data['yt_uploaded'] = True
                
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(state_data, f, indent=4)
                
                # Check karo ki kya Insta ne bhi apna kaam kar diya hai?
                if state_data.get('ig_uploaded') == True:
                    print("💥 Dono (YT + IG) par upload ho gaya! Deleting files permanently...")
                    os.remove(video_path)
                    os.remove(json_path)
                else:
                    print("⏳ YT par ho gaya, par IG upload abhi bacha hai. File abhi delete nahi hogi.")
            else:
                print("⚠️ JSON file missing! Cannot verify IG status. Skipping deletion.")

    except Exception as e:
        print(f"❌ YouTube Upload Failed: {e}")

if __name__ == '__main__':
    print("🚀 YouTube Auto-Upload Pipeline Started!\n")
    auto_upload_youtube()