import json
import os

import requests

API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL = "gemini-2.0-flash"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

proxy = {
    "http": os.environ.get("PROXY_HTTP"),
    "https": os.environ.get("PROXY_HTTPS"),
}

payload = {
    "contents": [
        {"role": "user", "parts": [{"text": "Привет, как дела?"}]},
    ],
    "generationConfig": {
        "temperature": 0.7,
        "maxOutputTokens": 512,
        "topP": 0.9,
        "topK": 40,
    },
}

headers = {
    "Content-Type": "application/json",
}

response = requests.post(
    URL,
    headers=headers,
    json=payload,
    params={"key": API_KEY},
    timeout=60,
    proxies=proxy,
)
response.raise_for_status()

data = response.json()
candidate = data["candidates"][0]

print("=== Response ===")
print(candidate["content"]["parts"][0]["text"])

print("\n=== Usage ===")
print(f"Prompt tokens:     {data['usageMetadata']['promptTokenCount']}")
print(f"Completion tokens: {data['usageMetadata']['candidatesTokenCount']}")
print(f"Total tokens:      {data['usageMetadata']['totalTokenCount']}")
print(f"Model:             {MODEL}")
print(f"Finish reason:     {candidate['finishReason']}")

print("\n=== Raw JSON ===")
print(json.dumps(data, indent=2, ensure_ascii=False))
