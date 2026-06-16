import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload  # 🛠️ MISSING IMPORT ADDED

SCOPES = ['https://www.googleapis.com/auth/drive.file']

class DriveEngine:
    def __init__(self):
        self.creds = None
        self.service = None
        
        self.current_dir = os.path.dirname(os.path.abspath(__file__))
        self.token_path = os.path.join(self.current_dir, 'token.json')
        self.credentials_path = os.path.join(self.current_dir, 'credentials.json')
        
        self.authenticate()

    def authenticate(self):
        print("🔄 Checking Google Drive credentials...")
        
        if os.path.exists(self.token_path):
            self.creds = Credentials.from_authorized_user_file(self.token_path, SCOPES)
            
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                print("🔄 Silently refreshing expired token in background...")
                self.creds.refresh(Request())
            else:
                print("🌐 First time login: Opening browser for authentication...")
                flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, SCOPES)
                self.creds = flow.run_local_server(port=0)
                
            with open(self.token_path, 'w') as token:
                token.write(self.creds.to_json())
                
        try:
            self.service = build('drive', 'v3', credentials=self.creds)
            print("✅ Google Drive Connection Successful! Authentication loop secured.")
        except Exception as e:
            print(f"❌ Drive Connection Error: {e}")

    # 👇 YAHAN SE NICHE KA PURA LOGIC TERE CODE MEIN MISSING THA 👇

    def get_or_create_folder(self, folder_name, parent_id=None):
        query = f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
        if parent_id:
            query += f" and '{parent_id}' in parents"
            
        results = self.service.files().list(q=query, fields="files(id, name)").execute()
        items = results.get('files', [])
        
        if not items:
            folder_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            if parent_id:
                folder_metadata['parents'] = [parent_id]
                
            folder = self.service.files().create(body=folder_metadata, fields='id').execute()
            print(f"📁 Created new Drive folder: {folder_name}")
            return folder.get('id')
        else:
            return items[0].get('id')

    def upload_to_queue(self, file_path, task_id="task_001"):
        if not os.path.exists(file_path):
            print(f"❌ Error: File not found at {file_path}")
            return
            
        print(f"⏳ Preparing to upload {os.path.basename(file_path)}...")
        
        # Tere 'facts void' wale folders ko target kar raha hai
        main_folder_id = self.get_or_create_folder('Shorts_Pipeline')
        pending_folder_id = self.get_or_create_folder('Pending_Jobs', parent_id=main_folder_id)
        
        file_name = os.path.basename(file_path)
        
        file_metadata = {
            'name': f"{task_id}_{file_name}",
            'parents': [pending_folder_id]
        }
        
        if file_path.endswith('.mp3'):
            mime = 'audio/mpeg'
        elif file_path.endswith('.json'):
            mime = 'application/json'
        else:
            mime = 'text/plain'
            
        media = MediaFileUpload(file_path, mimetype=mime, resumable=True)
        file = self.service.files().create(body=file_metadata, media_body=media, fields='id').execute()
        
        print(f"✅ Upload successful! File safely parked in 'Pending_Jobs'.")

# Test karne ke liye
if __name__ == '__main__':
    engine = DriveEngine()
    
    # Check kar lena ki test file ka path sahi target ho raha hai ya nahi
    test_file_path = os.path.join(os.path.dirname(engine.current_dir), 'temp', 'voiceover.mp3') 
    
    if os.path.exists(test_file_path):
        engine.upload_to_queue(test_file_path, task_id="job_TEST")
    else:
        print(f"❌ Test file nahi mili is path par: {test_file_path}")