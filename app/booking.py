"""Schedule and bookings. The database itself prevents double booking."""
import json
import re
import sqlite3
import uuid
from pathlib import Path
from app import config

TRAINERS = json.loads((Path(__file__).parent.parent / "data" / "trainers.json").read_text(encoding="utf-8"))


def db() -> sqlite3.Connection:
    con = sqlite3.connect(config.DB_PATH)
    con.execute(
        "CREATE TABLE IF NOT EXISTS bookings (ref TEXT PRIMARY KEY, trainer TEXT, day TEXT,"
        " time TEXT, name TEXT, phone TEXT, UNIQUE(trainer, day, time))"
    )
    return con


def free_slots(day: str) -> list[dict]:
    day = day.strip().capitalize()
    con = db()
    taken = set(con.execute("SELECT trainer, time FROM bookings WHERE day = ?", (day,)))
    con.close()
    return [
        {"trainer": t["name"], "specialty": t["specialty"], "day": day, "time": time}
        for t in TRAINERS
        for time in t["slots"].get(day, [])
        if (t["name"], time) not in taken
    ]


def validate(trainer: str, day: str, time: str, name: str, phone: str) -> str | None:
    if not name.strip():
        return "Name is required."
    if not re.fullmatch(r"01[0125]\d{8}", phone):
        return "Phone must be an 11-digit Egyptian mobile number."
    if not any(s["trainer"] == trainer and s["time"] == time for s in free_slots(day)):
        return "That slot is not available."
    return None


def book(trainer: str, day: str, time: str, name: str, phone: str) -> str:
    day = day.strip().capitalize()
    error = validate(trainer, day, time, name, phone)
    if error:
        raise ValueError(error)
    ref = "GYM-" + uuid.uuid4().hex[:6].upper()
    con = db()
    try:
        with con:
            con.execute("INSERT INTO bookings VALUES (?,?,?,?,?,?)", (ref, trainer, day, time, name, phone))
    except sqlite3.IntegrityError:
        raise ValueError("That slot was just taken.")
    finally:
        con.close()
    return ref
