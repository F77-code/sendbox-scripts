import json
import os

import requests

API_KEY = os.environ.get("ANTHROPIC_API_KEY")
URL = "https://api.anthropic.com/v1/messages"

proxy = {
    "http": os.environ.get("PROXY_HTTP"),
    "https": os.environ.get("PROXY_HTTPS"),
}

payload = {
    "model": "claude-3-5-haiku-20241022",
    "messages": [
        {"role": "user", "content": "Привет, как дела?"},
    ],
    "max_tokens": 512,
    "temperature": 0.7,
    "top_p": 0.9,
    "top_k": 40,
}

headers = {
    "x-api-key": API_KEY,
    "anthropic-version": "2023-06-01",
    "Content-Type": "application/json",
}

response = requests.post(URL, headers=headers, json=payload, timeout=60, proxies=proxy)
response.raise_for_status()

data = response.json()

print("=== Response ===")
print(data["content"][0]["text"])

print("\n=== Usage ===")
print(f"Input tokens:  {data['usage']['input_tokens']}")
print(f"Output tokens: {data['usage']['output_tokens']}")
print(f"Model:         {data['model']}")
print(f"Stop reason:   {data['stop_reason']}")

print("\n=== Raw JSON ===")
print(json.dumps(data, indent=2, ensure_ascii=False))
