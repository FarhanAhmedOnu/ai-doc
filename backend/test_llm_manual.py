from app.llm import chat

reply = chat([{"role": "user", "content": "Say hello in exactly one word."}])
print("LM Studio replied:", reply)