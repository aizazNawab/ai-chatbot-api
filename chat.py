import httpx
# Bring in httpx, the tool for sending requests to APIs.

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
# The address of Ollama's chat endpoint on your Mac.
# 127.0.0.1 = this Mac, 11434 = Ollama's port, /api/chat = the "chat" door.
# CAPITALS = a constant (it never changes).

MODEL = "llama3.2"
# Which model (brain) to use. This is the one you downloaded.

question = input("You: ")
# Ask you to type a question and store it.
#   e.g. question = "What is an API?"

response = httpx.post(
# Send a POST request (like POST /notes in your Notes API) and store the reply.

    OLLAMA_URL,
    # Where to send it.

    json={
    # The data to send. httpx converts this dictionary into JSON automatically.

        "model": MODEL,
        # Which model should answer.   e.g. "llama3.2"

        "messages": [{"role": "user", "content": question}],
        # The conversation so far: a list with one message, from you.
        #   e.g. [{"role": "user", "content": "What is an API?"}]

        "stream": False,
        # False = wait and send the whole answer at once.
        # True would send it word by word (we'll learn that later).
    },

    timeout=120,
    # Wait up to 120 seconds for the answer.
    # A local model can be slow (especially the first time it loads), and
    # httpx's default wait is only 5 seconds, which would give up too early.
)

response.raise_for_status()
# If the request failed (e.g. Ollama isn't running), stop with a clear error.
# Otherwise do nothing and continue.

answer = response.json()["message"]["content"]
# Turn the JSON reply into a Python dictionary, then dig into it:
#   ["message"]  -> {"role": "assistant", "content": "An API is..."}
#   ["content"]  -> "An API is..."   (just the answer text)

print(f"AI: {answer}")
# Show the answer.   e.g. "AI: An API is a way for programs to talk to each other."