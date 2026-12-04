
import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import quote


HEADERS = {
    "User-Agent": "Mozilla/5.0 GLOBAL-MARKET-AI/3.0"
}

NEWS_QUERIES = {
    "gold": [
        "Gold XAUUSD market price forecast",
        "Federal Reserve interest rates gold price",
        "US dollar treasury yields gold"
    ],
    "bitcoin": [
        "Bitcoin BTC market news",
        "Bitcoin ETF institutional investment",
        "Bitcoin cryptocurrency market outlook"
    ],
    "macro": [
        "US CPI inflation PCE NFP FOMC Federal Reserve",
        "US economic data interest rates dollar"
    ]
}

BULLISH_WORDS = [
    "surge", "rally", "gain", "rise", "bullish",
    "record high", "inflow", "strong demand",
    "rate cut", "dovish", "recovery", "breakout"
]

BEARISH_WORDS = [
    "crash", "drop", "fall", "decline", "bearish",
    "selloff", "outflow", "weak demand",
    "rate hike", "hawkish", "recession", "liquidation"
]


def fetch_news(query, limit=8):
    url = (
        "https://news.google.com/rss/search?q="
        + quote(query)
        + "&hl=en-US&gl=US&ceid=US:en"
    )

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=12
        )
        response.raise_for_status()

        root = ET.fromstring(response.content)
        articles = []

        for item in root.findall(".//item")[:limit]:
            title = item.findtext("title", default="")
            link = item.findtext("link", default="")
            pub_date = item.findtext("pubDate", default="")
            source = item.findtext("source", default="News")

            published = None

            try:
                published = parsedate_to_datetime(pub_date)
            except Exception:
                pass

            articles.append({
                "title": title,
                "link": link,
                "source": source,
                "published": published.isoformat()
                if published else pub_date
            })

        return articles

    except Exception:
        return []


def analyze_sentiment(articles):
    bullish = 0
    bearish = 0

    for article in articles:
        title = article.get("title", "").lower()

        bullish += sum(
            1 for word in BULLISH_WORDS if word in title
        )

        bearish += sum(
            1 for word in BEARISH_WORDS if word in title
        )

    total = bullish + bearish

    if total == 0:
        bias = "NEUTRAL"
        strength = 0
    elif bullish > bearish:
        bias = "BULLISH"
        strength = round(
            (bullish - bearish) / total * 100
        )
    elif bearish > bullish:
        bias = "BEARISH"
        strength = round(
            (bearish - bullish) / total * 100
        )
    else:
        bias = "NEUTRAL"
        strength = 0

    return {
        "bias": bias,
        "strength": strength,
        "bullish_mentions": bullish,
        "bearish_mentions": bearish,
        "total_articles": len(articles)
    }


def get_category_news(category):
    queries = NEWS_QUERIES.get(category, [])
    all_articles = []
    seen_titles = set()

    for query in queries:
        articles = fetch_news(query)

        for article in articles:
            title = article.get("title", "").strip()

            if title and title not in seen_titles:
                seen_titles.add(title)
                all_articles.append(article)

    sentiment = analyze_sentiment(all_articles)

    return {
        "category": category.upper(),
        "bias": sentiment["bias"],
        "strength": sentiment["strength"],
        "bullish_mentions": sentiment["bullish_mentions"],
        "bearish_mentions": sentiment["bearish_mentions"],
        "total_articles": sentiment["total_articles"],
        "articles": all_articles[:15],
        "updated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }


def get_news_analysis():
    return {
        "gold": get_category_news("gold"),
        "bitcoin": get_category_news("bitcoin"),
        "macro": get_category_news("macro"),
        "updated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }


def get_market_news_summary():
    news = get_news_analysis()

    return {
        "gold_bias": news["gold"]["bias"],
        "bitcoin_bias": news["bitcoin"]["bias"],
        "macro_bias": news["macro"]["bias"],
        "gold_articles": news["gold"]["articles"],
        "bitcoin_articles": news["bitcoin"]["articles"],
        "macro_articles": news["macro"]["articles"]
    }
