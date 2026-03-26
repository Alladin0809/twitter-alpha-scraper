import os
import json
import logging
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import re

try:
    import tweepy
    from tweepy import Client
except ImportError:
    print("Please install tweepy: pip install tweepy")
    exit(1)

from config import (
    TWITTER_BEARER_TOKEN,
    TWITTER_API_KEY,
    TWITTER_API_SECRET,
    TWITTER_ACCESS_TOKEN,
    TWITTER_ACCESS_TOKEN_SECRET,
    KEYWORDS,
    OUTPUT_FILE,
    LOG_FILE,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


class TwitterAlphaScraper:
    def __init__(self):
        self.client = None
        self.tweets = []
        self._init_client()

    def _init_client(self):
        if TWITTER_BEARER_TOKEN:
            self.client = tweepy.Client(bearer_token=TWITTER_BEARER_TOKEN)
            logger.info("Twitter client initialized with Bearer Token")
        elif all([TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_TOKEN_SECRET]):
            auth = tweepy.OAuth1UserHandler(
                TWITTER_API_KEY,
                TWITTER_API_SECRET,
                TWITTER_ACCESS_TOKEN,
                TWITTER_ACCESS_TOKEN_SECRET,
            )
            self.client = tweepy.API(auth)
            logger.info("Twitter client initialized with OAuth 1.0a")
        else:
            logger.error("Twitter API credentials not found!")
            logger.error("Please set environment variables:")
            logger.error("  - TWITTER_BEARER_TOKEN (recommended)")
            logger.error("  - Or TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_ACCESS_TOKEN, TWITTER_ACCESS_TOKEN_SECRET")
            exit(1)

    def build_query(self) -> str:
        keyword_query = " OR ".join([f'"{kw}"' for kw in KEYWORDS])
        query = f"{keyword_query} -is:retweet lang:en"
        return query

    def extract_solana_addresses(self, text: str) -> List[str]:
        solana_pattern = r'\b[1-9A-HJ-NP-Za-km-z]{32,44}\b'
        addresses = re.findall(solana_pattern, text)
        return addresses

    def extract_social_handles(self, text: str) -> Dict[str, str]:
        handles = {}
        twitter_pattern = r'@(\w{1,15})'
        handles["twitter"] = re.findall(twitter_pattern, text)
        
        website_pattern = r'(?:https?://)?(?:www\.)?([a-zA-Z0-9-]+\.[a-zA-Z]{2,})(?:/|$)'
        websites = re.findall(website_pattern, text)
        handles["websites"] = list(set(websites))
        
        telegram_pattern = r't\.me/(\w+)'
        handles["telegram"] = re.findall(telegram_pattern, text)
        
        return handles

    def analyze_tweet(self, tweet) -> Dict:
        text = tweet.text
        created_at = tweet.created_at
        
        solana_addresses = self.extract_solana_addresses(text)
        social_handles = self.extract_social_handles(text)
        
        return {
            "id": str(tweet.id),
            "text": text,
            "created_at": created_at.isoformat() if created_at else None,
            "author_id": str(tweet.author_id) if hasattr(tweet, "author_id") else None,
            "username": tweet.author.username if hasattr(tweet, "author") and hasattr(tweet.author, "username") else None,
            "followers_count": tweet.author.public_metrics.followers_count if hasattr(tweet, "author") and hasattr(tweet.author, "public_metrics") else 0,
            "like_count": tweet.public_metrics.like_count if hasattr(tweet, "public_metrics") else 0,
            "retweet_count": tweet.public_metrics.retweet_count if hasattr(tweet, "public_metrics") else 0,
            "reply_count": tweet.public_metrics.reply_count if hasattr(tweet, "public_metrics") else 0,
            "solana_addresses": solana_addresses,
            "social_handles": social_handles,
            "url": f"https://twitter.com/i/web/status/{tweet.id}" if hasattr(tweet, "id") else None,
        }

    def search_tweets(self, max_results: int = 100) -> List[Dict]:
        query = self.build_query()
        logger.info(f"Searching with query: {query}")
        
        start_time = datetime.now() - timedelta(days=1)
        
        try:
            if isinstance(self.client, tweepy.Client):
                tweets = self.client.search_recent_tweets(
                    query=query,
                    max_results=min(max_results, 100),
                    tweet_fields=["created_at", "public_metrics", "author_id", "text"],
                    user_fields=["username", "public_metrics"],
                    expansions=["author_id"],
                    start_time=start_time.isoformat() + "Z",
                )
                
                users = {u.id: u for u in tweets.includes["users"]} if tweets.includes and "users" in tweets.includes else {}
                
                if tweets.data:
                    for tweet in tweets.data:
                        tweet.author = users.get(tweet.author_id)
                        analyzed = self.analyze_tweet(tweet)
                        self.tweets.append(analyzed)
                        
                logger.info(f"Found {len(self.tweets)} tweets")
            else:
                logger.error("Using older tweepy API, please update to v2")
                return []
                
        except tweepy.TooManyRequests:
            logger.error("Rate limit exceeded. Please wait and try again.")
        except Exception as e:
            logger.error(f"Error searching tweets: {e}")
            
        return self.tweets

    def filter_alpha_tweets(self, min_likes: int = 5, min_followers: int = 100) -> List[Dict]:
        filtered = []
        for tweet in self.tweets:
            if tweet["like_count"] >= min_likes and tweet["followers_count"] >= min_followers:
                if any(kw.lower() in tweet["text"].lower() for kw in ["coming soon", "presale", "launch", "airdrop"]):
                    filtered.append(tweet)
        logger.info(f"Filtered to {len(filtered)} potential alpha tweets")
        return filtered

    def save_tweets(self, tweets: List[Dict] = None, filename: str = None):
        if tweets is None:
            tweets = self.tweets
        if filename is None:
            filename = OUTPUT_FILE
            
        filepath = os.path.join(os.path.dirname(__file__), filename)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(tweets, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved {len(tweets)} tweets to {filepath}")

    def run(self, max_results: int = 100):
        logger.info("Starting Twitter Alpha Scraper")
        self.search_tweets(max_results)
        self.save_tweets()
        
        alpha_tweets = self.filter_alpha_tweets()
        if alpha_tweets:
            self.save_tweets(alpha_tweets, "alpha_filtered.json")
            
        return self.tweets


def main():
    scraper = TwitterAlphaScraper()
    tweets = scraper.run(max_results=100)
    
    print(f"\n=== Found {len(tweets)} tweets ===")
    for i, tweet in enumerate(tweets[:5], 1):
        print(f"\n[{i}] {tweet['text'][:200]}...")
        print(f"    Likes: {tweet['like_count']}, Followers: {tweet['followers_count']}")


if __name__ == "__main__":
    main()
