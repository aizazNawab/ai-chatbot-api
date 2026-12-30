import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
# Same imports as before.

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL = "llama3.2"
SYSTEM_PROMPT = (
    "You are a friendly coding tutor for a beginner learning Python. "
    "Explain things in simple words with short real-life examples. "
    "Keep answers under 100 words. "
    "If you are not sure about something, say so instead of guessing."
)
# Same settings as before.

app = FastAPI(title="AI Chatbot API")
# Same as before.

conversations: dict[str, list[dict[str, str]]] = {}
# NEW: the "filing cabinet" holding every conversation.
# dict[str, ...] = keys are text (the conversation IDs).
# list[dict[str, str]] = each value is a list of messages.
#   e.g. {"ali-chat": [{"role": "system", ...}, {"role": "user", ...}]}
# ⚠️ In memory only, so it's lost on restart (a database would fix this later).


class ChatRequest(BaseModel):
    conversation_id: str
    # NEW: which conversation this message belongs to.   e.g. "ali-chat"

    message: str
    # Same as before: the user's message.


class ChatResponse(BaseModel):
    reply: str
    # Same as before.


@app.post("/chat")
def chat(chat_request: ChatRequest) -> ChatResponse:

    history = conversations.setdefault(
        chat_request.conversation_id,
        [{"role": "system", "content": SYSTEM_PROMPT}],
    )
    # NEW: get this conversation's history (its drawer).
    # setdefault(key, default) means:
    #   - if the ID already exists -> give back its existing history
    #   - if it's a NEW ID -> create it with the default (just the system prompt),
    #     save it in the dictionary, and give it back
    #   e.g. first message from "ali-chat" -> creates a new drawer
    #        second message from "ali-chat" -> opens the same drawer

    history.append({"role": "user", "content": chat_request.message})
    # NEW: add the user's message to THIS conversation's history.
    # Because "history" points to the list inside the dictionary,
    # adding to it updates the dictionary too.

    try:
        response = httpx.post(
            OLLAMA_URL,
            json={"model": MODEL, "messages": history, "stream": False},
            timeout=120,
        )
        # CHANGED: send the WHOLE history (not just one message),
        # so the AI sees the earlier conversation, like chat.py.

        response.raise_for_status()
        # Same as before.

    except httpx.HTTPError as error:
        history.pop()
        # NEW: remove the user message we just added.
        # .pop() removes the LAST item from a list.
        # Why: the AI never answered it. If we left it, the history would have
        # a question with no reply, which could confuse the AI next time.

        raise HTTPException(
            status_code=503,
            detail="AI service is unavailable. Is Ollama running?",
        ) from error
        # Same as before.

    reply = response.json()["message"]["content"]
    # Same as before.

    history.append({"role": "assistant", "content": reply})
    # NEW: save the AI's answer in the history, so the next request includes it.

    return ChatResponse(reply=reply)
    # Same as before.