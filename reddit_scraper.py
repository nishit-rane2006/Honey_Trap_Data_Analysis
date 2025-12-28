import requests
import pandas as pd
import time
import random
import datetime

# --- 1. CONFIGURATION ---
TARGET_ROWS = 4000
OUTPUT_FILE = "honey_trap_dataset_no_api.csv"

KEYWORDS = [
    'honey trap', 'honeytrap', 'honeypot',
    'sextortion', 'blackmail nudes', 'video call blackmail',
    'romance scam', 'dating app scam', 'catfish money',
    'pig butchering scam', 'sugar baby scam', 'crypto romance',
    'wrong number scam', 'yahoo boys', 'military romance scam'
]

SUBREDDITS = [
    'Scams', 'Sextortion', 'legaladvice', 'SocialEngineering',
    'confession', 'dating', 'Tinder', 'Bumble', 'r4r',
    'relationship_advice', 'scambait', 'IdentityTheft'
]

USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0.3 Safari/605.1.15',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0'
]

# --- 2. THE SCRAPER FUNCTION ---
def fetch_posts():
    all_data = []
    seen_ids = set()
    
    print(f"Starting scrape. Target: {TARGET_ROWS} rows.")
    print("------------------------------------------------")

    for sub in SUBREDDITS:
        if len(all_data) >= TARGET_ROWS: break
        
        for key in KEYWORDS:
            if len(all_data) >= TARGET_ROWS: break
            
            print(f"Scanning r/{sub} for '{key}'... (Total so far: {len(all_data)})")
            
            after = None
            
            while True:
                if len(all_data) >= TARGET_ROWS: break
                
                url = f"https://old.reddit.com/r/{sub}/search.json"
                params = {
                    'q': key, 'restrict_sr': 'on', 'sort': 'relevance',
                    'limit': 100, 'after': after
                }
                headers = {'User-Agent': random.choice(USER_AGENTS)}

                try:
                    response = requests.get(url, params=params, headers=headers, timeout=10)
                    
                    if response.status_code == 429:
                        print("  !! Rate limited. Sleeping 10s...")
                        time.sleep(10)
                        continue
                    
                    if response.status_code != 200:
                        break # Skip if error

                    data = response.json()
                    posts = data.get('data', {}).get('children', [])
                    
                    if not posts: break

                    for post in posts:
                        p = post['data']
                        if p['id'] in seen_ids: continue
                        
                        # Filter Minecraft noise
                        text_blob = (str(p.get('title')) + " " + str(p.get('selftext'))).lower()
                        if "minecraft" in text_blob or "bee farm" in text_blob:
                            continue

                        seen_ids.add(p['id'])
                        all_data.append({
                            'id': p.get('id'),
                            'subreddit': sub,
                            'title': p.get('title'),
                            'selftext': p.get('selftext'),
                            'score': p.get('score'),
                            'url': p.get('url'),
                            'keyword': key
                        })
                    
                    after = data.get('data', {}).get('after')
                    if not after: break
                    
                    time.sleep(random.uniform(2, 4))

                except Exception as e:
                    print(f"  Error: {e}")
                    break

    # --- 3. SAVE ---
    df = pd.DataFrame(all_data)
    df.to_csv(OUTPUT_FILE, index=False)
    print("------------------------------------------------")
    print(f"Done! Saved {len(df)} rows to {OUTPUT_FILE}")

if __name__ == "__main__":
    fetch_posts()