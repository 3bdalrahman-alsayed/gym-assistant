# Iron House Gym Assistant

An AI assistant that answers from the gym's documents and books trainer sessions, in Arabic or English.
It never books without the user's confirmation.

## Architecture
`Streamlit chat` → `FastAPI` → `Agent` → tools: document search (embeddings), free slots, propose booking → `SQLite`

## Run
    python -m venv .venv
    .venv\Scripts\activate        # Linux/Mac: source .venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env        # Linux/Mac: cp; then add your Gemini API key
    uvicorn app.main:app --reload
    streamlit run ui/app.py       # in a second terminal

## Test
    python -m pytest

## Try
- How much is a monthly membership?
- مين المدربين الفاضيين يوم الأحد؟
- Book Ahmed Samir, Sunday 18:00, Omar, 01012345678

## Design decisions
- The model cannot write to the database: it proposes, the user confirms.
- A UNIQUE constraint prevents double booking.
- SQLite and in-memory vectors keep setup simple; PostgreSQL would be the next step.

## Limitations
No authentication, no streaming, no booking dates (weekly slots only).
