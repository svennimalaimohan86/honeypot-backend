import re
import os
import json
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

# -------------------------
# Load environment variables
# -------------------------
load_dotenv()

# -------------------------
# NVIDIA NIM client
# -------------------------
client = OpenAI(
    api_key=os.getenv("NVIDIA_API_KEY"),
    base_url="https://integrate.api.nvidia.com/v1"
)

# -------------------------
# Honeypot persona
# -------------------------
persona = """You are John, a naive office worker.
Never share real personal data.
Your goal is to keep scammers talking and ask innocent questions.
"""

# -------------------------
# LLM Call
# -------------------------
def honeypot_chat(attacker_message):
    response = client.chat.completions.create(
        model="meta/llama3-8b-instruct",
        messages=[
            {"role": "system", "content": persona},
            {"role": "user", "content": attacker_message}
        ],
        temperature=0.7
    )
    return response.choices[0].message.content.strip()

# -------------------------
# Extraction
# -------------------------
def extract_info(text):
    return {
        "upi": re.findall(r'\b[\w.-]+@[\w]+\b', text),
        "links": re.findall(r'https?://[^\s]+', text)
    }

# -------------------------
# JSON Logger
# -------------------------
def log_json(attacker_message, honeypot_reply):
    record = {
        "attacker_message": attacker_message,
        "honeypot_reply": honeypot_reply,
        "extracted": extract_info(attacker_message),
        "timestamp": datetime.utcnow().isoformat()
    }

    with open("attacker_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    return record

# -------------------------
# Main Loop
# -------------------------
print("=== Honeypot Chat Agent (NVIDIA NIM + JSON) Started ===")
print("Type 'exit' or press Ctrl+C to stop\n")

try:
    while True:
        attacker_msg = input("Attacker says: ").strip()

        if attacker_msg.lower() in {"exit", "quit"}:
            print("Ending honeypot session.")
            break

        reply = honeypot_chat(attacker_msg)
        record = log_json(attacker_msg, reply)

        print("\nJSON OUTPUT:")
        print(json.dumps(record, indent=2, ensure_ascii=False))
        print()

except KeyboardInterrupt:
    print("\nHoneypot stopped safely.")
