import os
from openai import OpenAI
from dotenv import load_dotenv
import requests
from datetime import datetime

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Warm up connection to shorten time to first token
client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "ping"}],
    max_tokens=1,
    stream=False
)

tools = [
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
            "name": "get_bitcoin_price",
            "description": "Get the current price of Bitcoin in USD",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]

SYSTEM_PROMPT = "You are an assistant."

def get_current_time():
    return {"current_time": datetime.now().isoformat()}

COIN_GECKO_URL = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"

def get_bitcoin_price():
    try:
        response = requests.get(COIN_GECKO_URL)
        data = response.json()
        price = data['bitcoin']['usd']
        return {"btc_usd_price": price}
    except Exception as e:
        print({"error": str(e)})
        return {"error": str(e)}


if __name__ == "__main__":
    print("Start chatting. Type 'exit' to stop.\n")
    while True:
        user_input = input("You: ")
        if user_input.lower() == 'exit':
            break

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_input}
            ],
            tools=tools,
            tool_choice="auto", 
            stream=False
        )

        choice = response.choices[0]


        if choice.finish_reason == "tool_calls":
            tool_call = choice.message.tool_calls[0]
            function_name = tool_call.function.name
            if function_name == "get_current_time":
                result = get_current_time()
            elif function_name == "get_bitcoin_price":
                result = get_bitcoin_price()
            else:
                result = {"error": "Unknown tool"}

            followup = client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_input},
                        {"role": "assistant", "tool_calls": [tool_call]},
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "name": "get_current_time",
                            "content": str(result)
                        }
                    ],
                    stream=True
                )

            for chunk in followup:
                    content = chunk.choices[0].delta.content
                    if content:
                        print(content, end="", flush=True)
            print("\n")

        else:
            print(choice.message.content)
