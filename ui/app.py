import httpx
import streamlit as st

API = "http://127.0.0.1:8000"
st.title("🏋️ Iron House Gym Assistant")
st.session_state.setdefault("history", [])
st.session_state.setdefault("pending", None)

for m in st.session_state.history:
    st.chat_message(m["role"]).write(m["content"])

if text := st.chat_input("اسأل أو احجز..."):
    st.session_state.history.append({"role": "user", "content": text})
    st.chat_message("user").write(text)
    with st.spinner("Thinking..."):
        r = httpx.post(f"{API}/chat", json={"history": st.session_state.history}, timeout=90)
    data = r.json()
    answer = data["answer"] if r.is_success else data["detail"]
    st.session_state.history.append({"role": "assistant", "content": answer})
    st.session_state.pending = data.get("pending")
    st.rerun()

if p := st.session_state.pending:
    st.info(f"{p['trainer']} · {p['day']} {p['time']} · {p['name']} · {p['phone']}")
    if st.button("✅ Confirm booking"):
        r = httpx.post(f"{API}/bookings", json=p, timeout=30)
        msg = f"Booked: {r.json()['reference']}" if r.is_success else r.json()["detail"]
        st.session_state.history.append({"role": "assistant", "content": msg})
        st.session_state.pending = None
        st.rerun()
