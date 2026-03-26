import os

TWITTER_API_KEY = os.getenv("TWITTER_API_KEY", "")
TWITTER_API_SECRET = os.getenv("TWITTER_API_SECRET", "")
TWITTER_ACCESS_TOKEN = os.getenv("TWITTER_ACCESS_TOKEN", "")
TWITTER_ACCESS_TOKEN_SECRET = os.getenv("TWITTER_ACCESS_TOKEN_SECRET", "")
TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN", "")

KEYWORDS = [
    "Coming Soon",
    "solana",
    "Solana",
    "SOLANA",
    "exchange",
    "trading",
    "$SOL",
    "presale",
    "launch",
    "airdrop",
    "alpha",
    "gem",
    "moon",
    "bullish",
    "new token",
    "token launch",
    "$PEPE",
    "$WIF",
    "$BONK",
    "meme coin",
    "degen",
]

OUTPUT_FILE = "alpha_tweets.json"
LOG_FILE = "scraper.log"
