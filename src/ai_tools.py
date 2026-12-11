import os
import json
from dotenv import load_dotenv
from openai import OpenAI
load_dotenv()
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"), 
    base_url=os.getenv("BASE_URL")
)
def ask_ai(prompt_text,history=None):
    if history is None:
        history=[]
    try:
        messages_payload=[{"role":"system","content":prompt_text}]+history
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages_payload,
            response_format={"type": "json_object"},
            temperature=0
        )
        ai_reply= resp.choices[0].message.content
        try:
            data=json.loads(ai_reply)
        except json.JSONDecodeError:
            clean_text=ai_reply.replace("```json","").replace("```","").strip()
            data={"answer":clean_text}
        return data
    except Exception as e:
        return {"error": str(e)}