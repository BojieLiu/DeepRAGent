from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

_client: OpenAI | None = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=os.environ["DEEPSEEK_API_KEY"],
            base_url=os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        )
    return _client


MODEL = "deepseek-v4-flash"


def chat(messages: list[dict], **kwargs) -> str:
    resp = get_client().chat.completions.create(
        model=MODEL,
        messages=messages,
        **kwargs,
    )
    return resp.choices[0].message.content or ""


def chat_stream(messages: list[dict], **kwargs):
    resp = get_client().chat.completions.create(
        model=MODEL,
        messages=messages,
        stream=True,
        **kwargs,
    )
    for chunk in resp:
        delta = chunk.choices[0].delta
        if delta and delta.content:
            yield delta.content
