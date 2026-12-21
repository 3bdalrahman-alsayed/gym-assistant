"""The agent loop: the model picks tools, our code runs them."""
import json
from app import booking, llm
from app.search import search

SYSTEM = """You are the assistant of Iron House Gym. Reply in the user's language (Arabic or English).
Answer only from tool results; if they don't contain the answer, say you don't know.
Cite the source file for facts from documents. Use English day names in tool calls.
To book you need trainer, day, time, name and phone. Never invent them.
You cannot book: propose_booking only prepares a card the user must confirm."""


def tool(name: str, description: str, *params: str) -> dict:
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": {p: {"type": "string"} for p in params},
                       "required": list(params)}}}


TOOLS = [
    tool("search_documents", "Prices, rules, opening hours, offers.", "question"),
    tool("free_slots", "Free trainer slots on an English weekday.", "day"),
    tool("propose_booking", "Prepare a booking for the user to confirm.", "trainer", "day", "time", "name", "phone"),
]


def run(history: list[dict], max_steps: int = 5) -> dict:
    messages = [{"role": "system", "content": SYSTEM}, *history]
    pending = None
    for _ in range(max_steps):
        reply = llm.chat(messages, TOOLS)
        if not reply.tool_calls:
            return {"answer": reply.content or "", "pending": pending}
        messages.append(reply.model_dump(exclude_none=True))
        for call in reply.tool_calls:
            try:
                args = json.loads(call.function.arguments)
                if call.function.name == "search_documents":
                    result = search(**args)
                elif call.function.name == "free_slots":
                    result = booking.free_slots(**args)
                elif call.function.name == "propose_booking":
                    args["day"] = args["day"].strip().capitalize()
                    error = booking.validate(**args)
                    pending = None if error else args
                    result = {"error": error} if error else {"status": "waiting for user confirmation"}
                else:
                    result = {"error": "unknown tool"}
            except (TypeError, KeyError, json.JSONDecodeError) as e:
                result = {"error": f"bad arguments: {e}"}
            messages.append({"role": "tool", "tool_call_id": call.id,
                             "content": json.dumps(result, ensure_ascii=False)})
    return {"answer": "Sorry, I could not finish that. Please try again.", "pending": pending}
