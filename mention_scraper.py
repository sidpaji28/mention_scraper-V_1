import pandas as pd
from newspaper import Article
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from datetime import datetime
import requests
import praw
import feedparser
from googlesearch import search
from secret import (
    REDDIT_CLIENT_ID,
    REDDIT_CLIENT_SECRET,
    REDDIT_USER_AGENT,
    GNEWS_API_KEY,
    NEWSDATA_API_KEY
)

KEYWORD = "Rites Ltd"
MAX_RESULTS = 10

analyzer = SentimentIntensityAnalyzer()

# ---------- GNews API ----------
def scrape_news_gnews(query, api_key):
    print(f"[GNEWS] Searching GNews for '{query}'...")
    url = f"https://gnews.io/api/v4/search?q={query}&token={api_key}&lang=en&max={MAX_RESULTS}"
    response = requests.get(url)

    results = []
    if response.status_code == 200:
        articles = response.json().get("articles", [])
        for article in articles:
            results.append({
                "source": "GNews",
                "title": article.get("title", ""),
                "link": article.get("url", ""),
                "snippet": article.get("description", ""),
                "date": article.get("publishedAt", "")[:10]
            })
    return results

# ---------- Reddit via PRAW ----------
def scrape_reddit_praw(query):
    print(f"[REDDIT] Searching Reddit for '{query}' via PRAW...")
    reddit = praw.Reddit(
        client_id=REDDIT_CLIENT_ID,
        client_secret=REDDIT_CLIENT_SECRET,
        user_agent=REDDIT_USER_AGENT
    )

    results = []
    for submission in reddit.subreddit("all").search(query, sort="new", limit=MAX_RESULTS):
        results.append({
            "source": "Reddit",
            "title": submission.title,
            "link": f"https://reddit.com{submission.permalink}",
            "snippet": submission.selftext[:200] if submission.selftext else "",
            "date": datetime.utcfromtimestamp(submission.created_utc).strftime('%Y-%m-%d')
        })
    return results

# ---------- Google Search ----------
def scrape_google(query):
    print(f"[GOOGLE] Searching Google for '{query}'...")
    results = []
    for url in search(query, num_results=MAX_RESULTS):
        if not url or "://" not in url:
            continue
        try:
            domain = url.split("/")[2]
        except IndexError:
            domain = "Unknown"
        results.append({
            "source": "Google",
            "title": domain,
            "link": url,
            "snippet": "",
            "date": ""
        })
    return results

# ---------- NewsData.io API ----------
def scrape_newsdata(query, api_key):
    print(f"[NEWSDATA] Searching NewsData.io for '{query}'...")
    url = f"https://newsdata.io/api/1/news?apikey={api_key}&q={query}&language=en"
    response = requests.get(url)

    results = []
    if response.status_code == 200:
        articles = response.json().get("results", [])
        for article in articles[:MAX_RESULTS]:
            results.append({
                "source": "NewsData.io",
                "title": article.get("title", ""),
                "link": article.get("link", ""),
                "snippet": article.get("description", ""),
                "date": article.get("pubDate", "")[:10]
            })
    return results

# ---------- RSS Feeds ----------
def scrape_rss_feed(url, source_name):
    print(f"[RSS] Scraping {source_name} feed...")
    feed = feedparser.parse(url)
    results = []
    for entry in feed.entries[:MAX_RESULTS]:
        results.append({
            "source": source_name,
            "title": entry.title,
            "link": entry.link,
            "snippet": entry.summary if 'summary' in entry else '',
            "date": entry.published[:10] if 'published' in entry else ''
        })
    return results

# ---------- Sentiment Analysis (VADER) ----------
def analyze_article_sentiment(url):
    try:
        article = Article(url)
        article.download()
        article.parse()
        text = article.text

        if not text.strip():
            return "Unknown", 0.0, 0.0

        scores = analyzer.polarity_scores(text)
        positive_pct = round(scores['pos'] * 100, 2)
        negative_pct = round(scores['neg'] * 100, 2)
        classification = "Positive" if positive_pct >= negative_pct else "Negative"
        return classification, positive_pct, negative_pct
    except Exception:
        return "Unknown", 0.0, 0.0

# ---------- Main Runner ----------
def main():
    all_results = []

    all_results += scrape_news_gnews(KEYWORD, GNEWS_API_KEY)
    all_results += scrape_reddit_praw(KEYWORD)
    all_results += scrape_google(KEYWORD)
    all_results += scrape_newsdata(KEYWORD, NEWSDATA_API_KEY)

    rss_urls = {
        "NDTV": "https://feeds.feedburner.com/ndtvnews-top-stories",
        "TOI": "https://timesofindia.indiatimes.com/rssfeedstopstories.cms"
    }
    for name, url in rss_urls.items():
        all_results += scrape_rss_feed(url, name)
    
    for res in all_results:
        sentiment, pos, neg = analyze_article_sentiment(res['link'])
        res['sentiment'] = sentiment
        res['positive_pct'] = pos
        res['negative_pct'] = neg

    df = pd.DataFrame(all_results)
    df.to_csv("mentions.csv", index=False)
    print(f"\n✅ Saved {len(all_results)} mentions to mentions.csv with sentiment analysis.")

if __name__ == "__main__":
    main()
