import os
import json
from dotenv import load_dotenv
from openai import OpenAI
load_dotenv()
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"), 
    base_url=os.getenv("BASE_URL")
)
def ask_ai_stream(prompt_text, history=None):
    if history is None:
        history = []
    try:
        messages_payload = [{"role": "system", "content": prompt_text}] + history
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages_payload,
            stream=True,
            temperature=0
        )
        for chunk in resp:
            if chunk.choices[0].delta.content is not None:
                yield chunk.choices[0].delta.content
    except Exception as e:
        yield f"出错了：{e}"
