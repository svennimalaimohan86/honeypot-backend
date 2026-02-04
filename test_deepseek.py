import re
import os
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# NVIDIA NIM client (OpenAI compatible)
client = OpenAI(
    api_key=os.getenv("NVIDIA_API_KEY"),
    base_url="https://integrate.api.nvidia.com/v1"
)

# Fake persona (honeypot identity)
persona = """You are John, a naive office worker.
Never share real personal data.
Your goal is to keep scammers talking and ask innocent questions.
"""

# Generate honeypot replies
def honeypot_chat(attacker_message):
    response = client.chat.completions.create(
        model="meta/llama3-8b-instruct",
        messages=[
            {"role": "system", "content": persona},
            {"role": "user", "content": attacker_message}
        ],
        temperature=0.7
    )
    return response.choices[0].message.content

# Extract URLs
def extract_urls(text):
    return re.findall(r'https?://[^\s]+', text)

# Log attacker data
def log_data(attacker_message, honeypot_reply):
    urls = extract_urls(attacker_message)
    with open("attacker_log.txt", "a", encoding="utf-8") as f:
        f.write(f"Attacker: {attacker_message}\n")
        f.write(f"Honeypot: {honeypot_reply}\n")
        f.write(f"Extracted URLs: {urls}\n\n")

# Chat loop
print("=== Honeypot Chat Agent (NVIDIA NIM) Started ===")

while True:
    attacker_msg = input("Attacker says: ")

    if attacker_msg.lower() in ["exit", "quit"]:
        print("Ending honeypot session.")
        break

    reply = honeypot_chat(attacker_msg)
    log_data(attacker_msg, reply)
    print("\nHoneypot replies:", reply, "\n")
