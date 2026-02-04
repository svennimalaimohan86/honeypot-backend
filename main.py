from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()

import os

app = FastAPI()

# -------------------------
# DeepSeek Client
# -------------------------
client = OpenAI(
    api_key=os.getenv("NVIDIA_API_KEY"),
    base_url="https://integrate.api.nvidia.com/v1"
)

# -------------------------
# Agent Memory
# -------------------------
def init_state(conversation_id):
    return {
        "conversation_id": conversation_id,
        "conversation": [],
        "collected": {
            "upi": None,
            "bank": None,
            "links": []
        },
        "turns": 0
    }

# -------------------------
# LLM Call (DeepSeek)
# -------------------------
def call_llm(system, user):
    prompt = f"""
SYSTEM:
{system}

USER:
{user}
"""
    response = client.chat.completions.create(
        model="meta/llama3-8b-instruct",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.4
    )
    return response.choices[0].message.content.strip()

# -------------------------
# Level-3 PLANNER
# -------------------------
def plan(state, message):
    prompt = f"""
Conversation so far:
{state['conversation']}

Extracted info:
{state['collected']}

New message:
{message}

Decide NEXT action:
ASK_UPI
ASK_BANK
ASK_LINK
TERMINATE

Return only one action.
"""
    return call_llm("You are an AI scam-honeypot planner.", prompt)

# -------------------------
# ACTOR
# -------------------------
def act(action, message):
    prompt = f"""
You are a confused elderly person.
Do not sound like AI.

Goal: {action}
Scammer message: {message}

Reply naturally.
"""
    return call_llm("You are acting as a human victim.", prompt)

# -------------------------
# REFLECTION
# -------------------------
def reflect(state):
    prompt = f"""
Conversation:
{state['conversation']}

Goal: extract payment details.
Is strategy working? Answer YES or CHANGE.
"""
    return call_llm("You are reflecting on your strategy.", prompt)

# -------------------------
# API INPUT
# -------------------------
class ScamInput(BaseModel):
    conversation_id: str
    message: str

# -------------------------
# MAIN ENDPOINT
# -------------------------
@app.post("/agent")
def agent(input: ScamInput):
    state = init_state(input.conversation_id)

    state["conversation"].append({"scammer": input.message})

    action = plan(state, input.message)

    if "TERMINATE" in action:
        return {
            "status": "completed",
            "state": state
        }

    reply = act(action, input.message)
    state["conversation"].append({"agent": reply})

    reflection = reflect(state)

    return {
        "action": action,
        "reply": reply,
        "reflection": reflection,
        "state": state
    }
