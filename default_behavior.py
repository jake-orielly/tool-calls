import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

client.chat.completions.create(
    model="gpt-4o",
    messages=[{"role": "user", "content": "ping"}],
    max_tokens=1,
    stream=False
)

if __name__ == "__main__":
    print("Start chatting. Type 'exit' to stop.\n")
    while True:
        user_input = input("You: ")
        if user_input.lower() == 'exit':
            break

        stream = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are an assistant."},
                {"role": "user", "content": user_input}
            ],
            stream=True
        )

        print("ChatGPT: ", end="", flush=True)
        for chunk in stream:
            content = chunk.choices[0].delta.content
            if content:
                print(content, end="", flush=True)
        print("\n")
