
from datetime import datetime, timezone


def safe_score(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def get_technical_score(result):
    if not isinstance(result, dict):
        return 0

    bias = str(result.get("bias", result.get("signal", "WAIT"))).upper()
    strength = safe_score(
        result.get("strength", result.get("score", 0))
    )

    if "BUY" in bias or "BULLISH" in bias:
        return min(max(strength, 0), 100)

    if "SELL" in bias or "BEARISH" in bias:
        return -min(max(strength, 0), 100)

    return 0


def get_fundamental_score(result, market):
    if not isinstance(result, dict):
        return 0

    analysis = result.get("analysis", result)

    if not isinstance(analysis, dict):
        return 0

    key = "gold_bias" if market.lower() == "gold" else "bitcoin_bias"
    bias = str(analysis.get(key, "NEUTRAL")).upper()

    score = safe_score(
        analysis.get(
            "gold_score" if market.lower() == "gold"
            else "bitcoin_score",
            0
        )
    )

    if "BULLISH" in bias:
        return max(score, 1)

    if "BEARISH" in bias:
        return min(score, -1)

    return 0


def get_news_score(result, market):
    if not isinstance(result, dict):
        return 0

    market_news = result.get(market.lower(), {})

    if not isinstance(market_news, dict):
        return 0

    bias = str(market_news.get("bias", "NEUTRAL")).upper()
    strength = safe_score(market_news.get("strength", 0))

    if bias == "BULLISH":
        return min(strength, 100)

    if bias == "BEARISH":
        return -min(strength, 100)

    return 0


def calculate_signal(
    technical,
    fundamental,
    news,
    market="gold"
):
    technical_score = get_technical_score(technical)
    fundamental_score = get_fundamental_score(
        fundamental, market
    )
    news_score = get_news_score(news, market)

    # Weighted combination
    combined_score = (
        technical_score * 0.60
        + fundamental_score * 10 * 0.20
        + news_score * 0.20
    )

    # Missing or weak technical confirmation means WAIT.
    if abs(technical_score) < 30:
        decision = "WAIT"
    elif combined_score >= 35:
        decision = "BUY"
    elif combined_score <= -35:
        decision = "SELL"
    else:
        decision = "WAIT"

    # Confidence is a score, not a verified probability.
    confidence = min(
        95,
        round(abs(combined_score))
    )

    return {
        "market": market.upper(),
        "decision": decision,
        "combined_score": round(combined_score, 2),
        "confidence": confidence,
        "technical_score": round(technical_score, 2),
        "fundamental_score": round(fundamental_score, 2),
        "news_score": round(news_score, 2),
        "updated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "note": (
            "WAIT until market data and price confirmation "
            "are available."
            if decision == "WAIT"
            else "Preliminary signal. Confirm with live price action."
        )
    }


def generate_market_signals(
    technical_results,
    fundamental_results,
    news_results
):
    signals = {}

    for market in ["gold", "bitcoin"]:
        technical = technical_results.get(market, {})

        signals[market] = calculate_signal(
            technical=technical,
            fundamental=fundamental_results,
            news=news_results,
            market=market
        )

    return signals
