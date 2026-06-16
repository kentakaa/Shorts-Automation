import os
from dotenv import load_dotenv
from curl_cffi import requests
import config

load_dotenv()
class RedditScraper:
    def __init__(self):
        print("✅ Scraper Initialized (Session Authentication Mode).")

    def fetch_story(self):
        print(f"🔄 Fetching from r/{config.SUBREDDIT_NAME}...")
        url = f"https://old.reddit.com/r/{config.SUBREDDIT_NAME}/new.json"
        
        # WAF spoof
        headers = {
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'user-agent': 'Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Mobile Safari/537.36',
        }
        
        #Digital footprint
        cookies = {
            'csv': '2',
            'edgebucket': 'eWdDTZEtSbashS0Xw9',
            'pc': 'xn',
            'csrf_token': 'a6be7c260d3a93c94b4d2426af69ebca',
            '_gcl_au': '1.1.644964062.1781269294',
            'loid':os.getenv('REDDIT_LOID'),
            'token_v2': os.getenv('REDDIT_TOKEN_V2'),
            'session_tracker': os.getenv('SESSION_TRACKER'),
            
        }

        try:
            # Impersonate + Cookies + Headers = Entry!!
            response = requests.get(url, cookies=cookies, headers=headers, impersonate="chrome120")
            response.raise_for_status()
            data = response.json()
            
            for item in data['data']['children']:
                post = item['data']
                story = post.get('selftext', '')
                
                if config.MIN_STORY_LENGTH < len(story) < config.MAX_STORY_LENGTH:
                    print(f"✅ Found Story: {post['title'][:40]}...")
                    return {"title": post['title'], "content": story}
            
            return None
        except Exception as e:
            print(f"❌ Scraper Error: {e}")
            return None