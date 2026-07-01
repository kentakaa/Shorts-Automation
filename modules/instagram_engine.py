import os
import json
import time
import requests
import threading
import http.server
import socketserver
import functools
from pyngrok import ngrok
from dotenv import load_dotenv

# Apne drive_engine ko yaha import kiya
from drive_engine import DriveEngine

load_dotenv()

ACCESS_TOKEN = os.getenv('META_PAGE_ACCESS_TOKEN')
INSTA_ACCOUNT_ID = os.getenv('INSTA_ACCOUNT_ID')
GRAPH_API_VERSION = "v25.0"
BASE_URL = f"https://graph.facebook.com/{GRAPH_API_VERSION}"

# Ab Local folder ki jhanjhat khtam, hum temp directory banayenge run time pe
TEMP_DIR = "temp_workspace"
PORT = 8000

# --- LOCAL SERVER AUTOMATION ---
def start_local_server():
    Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=TEMP_DIR)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("", PORT), Handler)
    httpd.serve_forever()

# --- INSTA GRAPH API LOGIC ---
def create_media_container(video_url, caption):
    url = f"{BASE_URL}/{INSTA_ACCOUNT_ID}/media"
    payload = {'media_type': 'REELS', 'video_url': video_url, 'caption': caption, 'access_token': ACCESS_TOKEN}
    print("⏳ Creating container on Meta servers...")
    res = requests.post(url, data=payload).json()
    if 'id' in res:
        print(f"✅ Container created! ID: {res['id']}")
        return res['id']
    print(f"❌ Error creating container: {res}")
    return None

def check_container_status(creation_id):
    url = f"{BASE_URL}/{creation_id}"
    params = {'fields': 'status_code', 'access_token': ACCESS_TOKEN}
    while True:
        res = requests.get(url, params=params).json()
        status = res.get('status_code')
        print(f"🔄 Processing status: {status}...")
        if status == 'FINISHED': 
            return True
        elif status == 'ERROR':
            print("Video processing failed on Meta's end.")
            return False
        time.sleep(10)

def publish_reel(creation_id):
    url = f"{BASE_URL}/{INSTA_ACCOUNT_ID}/media_publish"
    payload = {'creation_id': creation_id, 'access_token': ACCESS_TOKEN}
    print("⏳ Publishing Reel...")
    res = requests.post(url, data=payload).json()
    if 'id' in res:
        print(f" reel are live. Post ID: {res['id']}")
        return res['id']
    print(f" Error publishing reel: {res}")
    return None

# --- THE PURE API ORCHESTRATOR ---
def auto_upload():
    print("🚀 Firing up Drive Engine to check Cloud Queue...")
    drive = DriveEngine()
    
    # 1. Drive API se job fetch karke temp folder mein daalo
    job = drive.fetch_job_for_upload(TEMP_DIR)
    
    if not job:
        print("📭 Completed_Jobs folder is empty on Google Drive. Idling...")
        return

    target_video = job['mp4_name']
    video_path = job['mp4_path']
    json_path = job['json_path']
    
    # Default caption setup
    caption = "Unspoken thoughts... 🌿\n\n#unsaidconfess #deepquotes #confessions #relatable"
    
    # Agar JSON mojood hai toh uska title utha lo
    if json_path and os.path.exists(json_path):
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            title = data.get('title', '')
            caption = f"{title}\n\n{caption}"
            print(f" Caption extracted from JSON: {title[:40]}...")

    print(f"\n Starting Instagram Upload Pipeline for: {target_video}")

    # 2. Start Server
    server_thread = threading.Thread(target=start_local_server, daemon=True)
    server_thread.start()

    # 3. Start Ngrok
    print(" Opening Pyngrok Tunnel...")
    http_tunnel = ngrok.connect(PORT)
    video_url = f"{http_tunnel.public_url}/{target_video}"
    
    # 4. Hit Meta API
    container_id = create_media_container(video_url, caption)
    if container_id and check_container_status(container_id):
        if publish_reel(container_id):
            
            # --- THE CLOUD STATE MANAGEMENT ---
            print("\n Syncing state to Cloud and cleaning up...")
            drive.sync_state_and_cleanup(json_path, job['json_id'], job['mp4_id'], 'ig')

    
    print("🔌 Closing Pyngrok Tunnel and freeing port...")
    ngrok.disconnect(http_tunnel.public_url)
    ngrok.kill()
    
    
    if os.path.exists(video_path):
        os.remove(video_path)
    if json_path and os.path.exists(json_path):
        os.remove(json_path)

if __name__ == "__main__":
    auto_upload()