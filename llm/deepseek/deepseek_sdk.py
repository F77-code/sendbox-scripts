import os

from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
)

# --- params ---
MODEL = "deepseek-chat"
USER_PROMPT = "Привет, как дела?"

response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "user", "content": USER_PROMPT},
    ],
    temperature=0.7,
    max_tokens=512,
    top_p=0.9,
    frequency_penalty=0.0,
    presence_penalty=0.0,
    n=1,
)

msg = response.choices[0].message
print("=== Response ===")
print(msg.content)

print("\n=== Usage ===")
print(f"Prompt tokens:     {response.usage.prompt_tokens}")
print(f"Completion tokens: {response.usage.completion_tokens}")
print(f"Total tokens:      {response.usage.total_tokens}")
print(f"Model:             {response.model}")
print(f"Finish reason:     {response.choices[0].finish_reason}")
