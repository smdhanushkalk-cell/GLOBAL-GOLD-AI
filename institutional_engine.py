
import requests

CFTC_URL = (
    "https://publicreporting.cftc.gov/resource/72hh-3qpy.json"
)

GOLD_CONTRACT_CODE = "088691"


def get_cot_data():
    params = {
        "$where": f"cftc_contract_market_code='{GOLD_CONTRACT_CODE}'",
        "$order": "report_date_as_yyyy_mm_dd DESC",
        "$limit": 2,
        "$select": (
            "report_date_as_yyyy_mm_dd,"
            "market_and_exchange_names,"
            "open_interest_all,"
            "m_money_positions_long_all,"
            "m_money_positions_short_all"
        )
    }

    try:
        response = requests.get(
            CFTC_URL,
            params=params,
            timeout=20
        )
        response.raise_for_status()

        rows = response.json()

        if len(rows) < 2:
            return {
                "status": "INSUFFICIENT DATA",
                "source": "CFTC"
            }

        latest = rows[0]
        previous = rows[1]

        long_now = int(latest["m_money_positions_long_all"])
        short_now = int(latest["m_money_positions_short_all"])

        long_previous = int(
            previous["m_money_positions_long_all"]
        )
        short_previous = int(
            previous["m_money_positions_short_all"]
        )

        net_now = long_now - short_now
        net_previous = long_previous - short_previous

        net_change = net_now - net_previous

        if net_change > 0:
            bias = "INSTITUTIONAL POSITIONING IMPROVING"
        elif net_change < 0:
            bias = "INSTITUTIONAL POSITIONING WEAKENING"
        else:
            bias = "NO SIGNIFICANT CHANGE"

        return {
            "status": "AVAILABLE",
            "source": "CFTC Disaggregated COT",
            "market": latest.get("market_and_exchange_names"),
            "report_date": latest.get(
                "report_date_as_yyyy_mm_dd"
            ),
            "managed_money_long": long_now,
            "managed_money_short": short_now,
            "managed_money_net": net_now,
            "previous_net": net_previous,
            "net_change": net_change,
            "institutional_bias": bias
        }

    except Exception as error:
        return {
            "status": "ERROR",
            "message": str(error),
            "source": "CFTC"
        }


def get_institutional_intelligence():
    cot = get_cot_data()

    return {
        "COT": cot,
        "ETF_FLOWS": {
            "status": "NOT CONNECTED",
            "note": "ETF data integration pending"
        },
        "CENTRAL_BANK_DEMAND": {
            "status": "NOT CONNECTED",
            "note": "World Gold Council data integration pending"
        }
    }


if __name__ == "__main__":
    result = get_institutional_intelligence()
    print(result)
