import os

import anthropic

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

# --- params ---
MODEL = "claude-3-5-haiku-20241022"
USER_PROMPT = "Привет, как дела?"

response = client.messages.create(
    model=MODEL,
    messages=[
        {"role": "user", "content": USER_PROMPT},
    ],
    max_tokens=512,
    temperature=0.7,
    top_p=0.9,
    top_k=40,
)

print("=== Response ===")
print(response.content[0].text)

print("\n=== Usage ===")
print(f"Input tokens:  {response.usage.input_tokens}")
print(f"Output tokens: {response.usage.output_tokens}")
print(f"Model:         {response.model}")
print(f"Stop reason:   {response.stop_reason}")
