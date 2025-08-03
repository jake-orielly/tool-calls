import os
from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOL_LIST, get_current_time, get_crypto_price
import json

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Warm up connection to shorten time to first token
client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "ping"}],
    max_tokens=1,
    stream=False
)

SYSTEM_PROMPT = "You are an assistant."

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
            tools=TOOL_LIST,
            tool_choice="auto", 
            stream=False
        )

        choice = response.choices[0]


        if choice.finish_reason == "tool_calls":
            tool_calls = choice.message.tool_calls
            tool_call_results = []

            for call in tool_calls:
                function_name = call.function.name
                args = json.loads(call.function.arguments or "{}")
                
                if function_name == "get_current_time":
                    result = get_current_time()
                elif function_name == "get_crypto_price":
                    fiat = args.get("fiat")
                    crypto = args.get("crypto")
                    attribute = args.get("attribute")
                    result = get_crypto_price(crypto, fiat, attribute)
                else:
                    result = {"error": "Unknown tool"}
                tool_call_results.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "name": function_name,
                    "content": str(result)
                })

            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_input},
                {"role": "assistant", "tool_calls": tool_calls}
            ]
            messages.extend(tool_call_results)
            followup = client.chat.completions.create(
                    model="gpt-4o",
                    messages=messages,
                    stream=True
                )

            for chunk in followup:
                    content = chunk.choices[0].delta.content
                    if content:
                        print(content, end="", flush=True)
            print("\n")

        else:
            print(choice.message.content)
