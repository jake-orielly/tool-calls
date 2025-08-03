import requests
from datetime import datetime

TOOL_LIST = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current time",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_crypto_price",
            "description": "Get the current price of cryptocurrencies in different fiat denomiations",
            "parameters": {
                "type": "object",
                "properties": {
                    "crypto":{
                        "type": "string",
                        "description": "The name of the crypto currency to get the price of, (e.g., bitcoin, ethereum)."
                    },
                    "fiat":{
                        "type": "string",
                        "description": "Optional: the currency code of the fiat currency to display the price in (e.g., 'usd', 'eur', 'gbp')."
                    },
                    "attribute":{
                        "type": "string",
                        "description": "The attribute of the coin to retrieve, (e.g., current_price, market_cap, price_change_24h)"
                    }
                },
                "required": ["crypto","attribute"]
            }
        }
    }
]


def get_crypto_price(crypto, fiat, attribute):
    try:
        crypto = crypto.lower()
        if fiat is None:
            fiat = 'usd'
        fiat = fiat.lower()
        url = f"https://api.coingecko.com/api/v3/coins/markets?vs_currency={fiat}&ids={crypto}"
        response = requests.get(url)
        data = response.json()
        info = data[0][attribute]
        return {"info": info}
    except Exception as e:
        print({"error": str(e)})
        return {"error": str(e)}

def get_current_time():
    return {"current_time": datetime.now().isoformat()}