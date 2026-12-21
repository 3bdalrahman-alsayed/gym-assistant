from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app import agent, booking

app = FastAPI(title="Gym Assistant")


class ChatIn(BaseModel):
    history: list[dict[str, str]]


class BookingIn(BaseModel):
    trainer: str
    day: str
    time: str
    name: str
    phone: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/slots/{day}")
def slots(day: str):
    return booking.free_slots(day)


@app.post("/chat")
def chat(body: ChatIn):
    history = [{"role": m.get("role"), "content": m.get("content", "")}
               for m in body.history if m.get("role") in ("user", "assistant")]
    try:
        return agent.run(history[-10:])
    except Exception:
        raise HTTPException(502, "The model is unavailable. Check your API key and try again.")


@app.post("/bookings")
def confirm(body: BookingIn):
    try:
        return {"reference": booking.book(**body.model_dump())}
    except ValueError as e:
        raise HTTPException(409, str(e))
