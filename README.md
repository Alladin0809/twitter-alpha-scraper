# Twitter Alpha Token Scraper

爬取Twitter上关于Solana生态Alpha代币的推文。

## 安装

```bash
pip install -r requirements.txt
```

## 配置

在 `.env` 文件或环境变量中设置Twitter API凭证：

```bash
# 推荐使用Bearer Token
export TWITTER_BEARER_TOKEN="your_bearer_token_here"

# 或者使用OAuth 1.0a
export TWITTER_API_KEY="your_api_key"
export TWITTER_API_SECRET="your_api_secret"
export TWITTER_ACCESS_TOKEN="your_access_token"
export TWITTER_ACCESS_TOKEN_SECRET="your_access_token_secret"
```

## 获取Twitter API访问

1. 访问 https://developer.twitter.com/
2. 创建开发者账号
3. 创建项目和应用
4. 获取API密钥

注意：Twitter API v2 需要付费订阅才能访问完整功能。

## 运行

```bash
python scraper.py
```

## 关键词

默认关键词包括：
- Coming Soon, Solana, solana, exchange, trading
- $SOL, presale, launch, airdrop, alpha
- gem, moon, bullish, new token, token launch
- $PEPE, $WIF, $BONK, meme coin, degen

可在 `config.py` 中修改关键词。

## 输出

- `alpha_tweets.json` - 所有匹配的推文
- `alpha_filtered.json` - 高质量Alpha推文（筛选后）
- `scraper.log` - 运行日志
