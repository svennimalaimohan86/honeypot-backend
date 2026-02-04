from google import genai
import os

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def ascii_safe(text: str) -> str:
    return text.encode("ascii", "ignore").decode("ascii")

prompt = "Say hello in one sentence and confirm you are working."
prompt = ascii_safe(prompt)

response = client.models.generate_content(
    model="models/gemini-2.0-flash",
    contents=prompt
)
print("Gemini response:")
print(response.text)

