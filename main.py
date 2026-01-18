import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime, timedelta
import os

# CONFIGURATION
FILE_NAME = "drishti_news.csv"

def get_daily_news():
    # 1. Determine Date (Today or Yesterday fallback)
    today = datetime.now()
    date_str = today.strftime("%d-%m-%Y")
    base_url = "https://www.drishtiias.com/current-affairs-news-analysis-editorials/news-analysis/"
    target_url = f"{base_url}{date_str}"
    
    print(f"Attempting to fetch: {target_url}")
    response = requests.get(target_url)

    # Fallback to yesterday if today is 404
    if response.status_code == 404:
        print("Today not found. Checking yesterday...")
        yesterday = today - timedelta(days=1)
        date_str = yesterday.strftime("%d-%m-%Y")
        target_url = f"{base_url}{date_str}"
        response = requests.get(target_url)

    if response.status_code != 200:
        print("No data found.")
        return

    # 2. Parse Data
    soup = BeautifulSoup(response.text, 'html.parser')
    news_items = []
    
    # Try finding articles (Adjusting selectors for Drishti's structure)
    articles = soup.find_all('a', class_='box-hide') 
    if not articles:
        articles = soup.find_all('h3')

    print(f"Found {len(articles)} articles.")

    for item in articles:
        title = item.get_text().strip()
        if title:
            news_items.append({
                "Date": date_str,
                "Title": title,
                "Link": item.get('href', target_url),
                "Fetched_At": datetime.now().strftime("%Y-%m-%d %H:%M")
            })

    # 3. Save Data
    if news_items:
        df = pd.DataFrame(news_items)
        
        # If file exists, append without header; if new, write with header
        if os.path.exists(FILE_NAME):
            df.to_csv(FILE_NAME, mode='a', header=False, index=False)
        else:
            df.to_csv(FILE_NAME, index=False)
            
        print("Data saved to CSV.")

if __name__ == "__main__":
    get_daily_news()
