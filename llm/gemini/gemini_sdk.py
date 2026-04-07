import os

from google import genai
from google.genai import types

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# --- params ---
MODEL = "gemini-2.0-flash"
USER_PROMPT = "Привет, как дела?"

response = client.models.generate_content(
    model=MODEL,
    contents=USER_PROMPT,
    config=types.GenerateContentConfig(
        temperature=0.7,
        max_output_tokens=512,
        top_p=0.9,
        top_k=40,
    ),
)

print("=== Response ===")
print(response.text)

print("\n=== Usage ===")
print(f"Prompt tokens:     {response.usage_metadata.prompt_token_count}")
print(f"Completion tokens: {response.usage_metadata.candidates_token_count}")
print(f"Total tokens:      {response.usage_metadata.total_token_count}")
print(f"Model:             {MODEL}")
print(f"Finish reason:     {response.candidates[0].finish_reason}")
