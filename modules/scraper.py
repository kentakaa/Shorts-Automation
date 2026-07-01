import os
import re
import time
from dotenv import load_dotenv
from curl_cffi import requests
import config

load_dotenv()

class RedditScraper:
    def __init__(self):
        print("✅ Scraper Initialized (Session Authentication Mode - Auto Pagination & Batch Active).")
        self.history_file = "history.txt"
        
        # Create history file if it doesn't exist
        if not os.path.exists(self.history_file):
            open(self.history_file, 'w').close()

    def load_history(self):
        """Loads previously posted story IDs to avoid duplicates."""
        with open(self.history_file, 'r') as f:
            return set(f.read().splitlines())

    def save_to_history(self, post_id):
        """Saves the posted story ID."""
        with open(self.history_file, 'a') as f:
            f.write(f"{post_id}\n")

    @staticmethod
    def is_female_confession(title, body_text):
        """Advanced Regex to filter strictly Female POVs from Title AND Body."""
        title = str(title).lower() if title else ""
        text = str(body_text).lower() if body_text else ""
        
        combined_text = f"{title} {text}"

        male_tags_pattern = r'\[\s*\d{1,2}\s*[m]\s*\]|\(\s*\d{1,2}\s*[m]\s*\)|\b\d{1,2}m\b'
        male_phrases_pattern = r'\b(i am|i\'m|as a)\s+(guy|man|male|boy|husband|father|dad)\b|\b(my wife|my gf|my girlfriend)\b'
        
        if re.search(male_tags_pattern, combined_text) or re.search(male_phrases_pattern, combined_text):
            return False

        female_tags_pattern = r'\[\s*\d{1,2}\s*[f]\s*\]|\(\s*\d{1,2}\s*[f]\s*\)|\b\d{1,2}f\b'
        female_phrases_pattern = r'\b(i am|i\'m|as a)\s+(girl|woman|female|wife|mother|mom)\b|\b(my husband|my bf|my boyfriend)\b'
        
        if re.search(female_tags_pattern, combined_text) or re.search(female_phrases_pattern, combined_text):
            return True

        return False

    def fetch_batch_stories(self, batch_size=3):
        print(f"🔄 Hunting for a batch of {batch_size} Female Confessions in r/{config.SUBREDDIT_NAME}...")
        
        history = self.load_history()
        after = None 
        page_count = 1
        valid_stories = [] 

        headers = {
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'user-agent': 'Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Mobile Safari/537.36',
        }
        cookies = {
            'csv': '2',
            'edgebucket': 'eWdDTZEtSbashS0Xw9',
            'pc': 'xn',
            'csrf_token': 'a6be7c260d3a93c94b4d2426af69ebca',
            '_gcl_au': '1.1.644964062.1781269294',
            'loid': os.getenv('REDDIT_LOID'),
            'token_v2': os.getenv('REDDIT_TOKEN_V2'),
            'session_tracker': os.getenv('SESSION_TRACKER'),
        }

        
        while len(valid_stories) < batch_size:
            url = f"https://old.reddit.com/r/{config.SUBREDDIT_NAME}/new.json"
            if after:
                url += f"?after={after}"
            
            print(f"📄 Scanning Page {page_count}...")
            
            try:
                response = requests.get(url, cookies=cookies, headers=headers, impersonate="chrome120")
                response.raise_for_status()
                data = response.json()
                
                for item in data['data']['children']:
                    post = item['data']
                    post_id = post.get('id')
                    story = post.get('selftext', '')
                    title = post.get('title', '')
                    
                    if post_id in history:
                        continue
                        
                    if config.MIN_STORY_LENGTH < len(story) < config.MAX_STORY_LENGTH:
                        if not self.is_female_confession(title, story):
                            continue 
                            
                        print(f"\n🎯 VALID FEMALE STORY FOUND! ({len(valid_stories) + 1}/{batch_size})")
                        print(f"📝 Title: {title[:50]}...")
                        
                        self.save_to_history(post_id)
                        
                        # Dictionary with post_id added
                        valid_stories.append({
                            "id": post_id, 
                            "title": title, 
                            "content": story
                        })

                        # Batch complete hote hi wapas bhej do
                        if len(valid_stories) == batch_size:
                            print("📦 Batch collection complete!\n")
                            return valid_stories
                
                after = data['data'].get('after')
                
                if not after:
                    print("Reached the end of the subreddit. Returning whatever i found.")
                    return valid_stories
                    
                page_count += 1
                time.sleep(2) 
                
            except Exception as e:
                print(f"Scraper Error: {e}")
                return valid_stories