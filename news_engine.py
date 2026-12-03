
import requests
import feedparser
from urllib.parse import quote
from datetime import datetime, timezone

NEWS_TOPICS = [
    "Gold XAUUSD market",
    "Federal Reserve interest rates",
    "US inflation CPI PCE",
    "US dollar DXY Treasury yields",
    "Central bank gold buying",
    "Gold ETF flows"
]

POSITIVE_WORDS = [
    "gold rises", "gold gains", "gold rally",
    "rate cut", "dollar falls", "weak dollar",
    "lower yields", "central bank buying",
    "safe haven demand", "geopolitical tensions"
]

NEGATIVE_WORDS = [
    "gold falls", "gold drops", "gold declines",
    "rate hike", "strong dollar", "higher yields",
    "inflation rises", "hawkish fed",
    "gold selloff"
]


def classify_news(title):
    text = title.lower()

    positive = sum(word in text for word in POSITIVE_WORDS)
    negative = sum(word in text for word in NEGATIVE_WORDS)

    if positive > negative:
        return "POTENTIALLY GOLD POSITIVE"
    elif negative > positive:
        return "POTENTIALLY GOLD NEGATIVE"

    return "NEUTRAL / REVIEW"


def get_global_gold_news():
    articles = []
    seen = set()

    for topic in NEWS_TOPICS:
        url = (
            "https://news.google.com/rss/search?q="
            + quote(topic)
            + "&hl=en-US&gl=US&ceid=US:en"
        )

        try:
            response = requests.get(
                url,
                timeout=15,
                headers={"User-Agent": "GLOBAL-GOLD-AI/1.0"}
            )
            response.raise_for_status()

            feed = feedparser.parse(response.content)

            for item in feed.entries:
                title = item.get("title", "").strip()
                link = item.get("link", "")

                if not title or title in seen:
                    continue

                seen.add(title)

                articles.append({
                    "title": title,
                    "source": item.get("source", {}).get(
                        "title", "Google News"
                    ),
                    "published": item.get("published", "Unknown"),
                    "link": link,
                    "classification": classify_news(title)
                })

        except requests.RequestException:
            continue
        except Exception:
            continue

    return articles


if __name__ == "__main__":
    news = get_global_gold_news()

    print("GLOBAL GOLD AI - NEWS INTELLIGENCE")
    print("Updated:", datetime.now(timezone.utc).isoformat())
    print("Articles:", len(news))

    for article in news:
        print("\n", article["title"])
        print("Classification:", article["classification"])
        print("Source:", article["source"])
        print("Link:", article["link"])
