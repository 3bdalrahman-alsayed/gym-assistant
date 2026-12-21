from functools import lru_cache
from openai import OpenAI
from app import config


@lru_cache
def client() -> OpenAI:
    return OpenAI(api_key=config.API_KEY, base_url=config.BASE_URL, timeout=30)


def embed(texts: list[str]) -> list[list[float]]:
    res = client().embeddings.create(model=config.EMBED_MODEL, input=texts)
    return [d.embedding for d in res.data]


def chat(messages: list, tools: list):
    res = client().chat.completions.create(model=config.MODEL, messages=messages, tools=tools)
    return res.choices[0].message
