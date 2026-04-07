import os
import json
import requests

API_KEY = os.environ.get("OPENAI_API_KEY")
URL = "https://api.openai.com/v1/chat/completions"

proxy = {
    "http": os.environ.get("PROXY_HTTP"),
    "https": os.environ.get("PROXY_HTTPS"),
}

payload = {
    "model": "gpt-4o-mini",
    "messages": [
        {"role": "user",   "content": "Привет, как дела?"},
    ],
    "temperature": 0.7,
    "max_tokens": 512,
    "top_p": 0.9,
    "frequency_penalty": 0.0,
    "presence_penalty": 0.0,
    "n": 1,
}

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

response = requests.post(URL, headers=headers, json=payload, timeout=60, proxies=proxy)
response.raise_for_status()

data = response.json()
choice = data["choices"][0]

print("=== Response ===")
print(choice["message"]["content"])

print("\n=== Usage ===")
print(f"Prompt tokens:     {data['usage']['prompt_tokens']}")
print(f"Completion tokens: {data['usage']['completion_tokens']}")
print(f"Total tokens:      {data['usage']['total_tokens']}")
print(f"Model:             {data['model']}")
print(f"Finish reason:     {choice['finish_reason']}")

# raw json for debugging
print("\n=== Raw JSON ===")
print(json.dumps(data, indent=2, ensure_ascii=False))
