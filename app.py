import streamlit as st

from harness import Harness, replay_route
from ollama_router import OllamaRouter

st.set_page_config(page_title="Campus-Sim", page_icon="🛠️")
st.title("Support Campus-Sim")
mode = st.sidebar.radio("Routage", ["Hors ligne", "Ollama"])
model = st.sidebar.text_input("Modèle Ollama", "qwen2.5:3b") if mode == "Ollama" else ""
route = OllamaRouter(model) if mode == "Ollama" else replay_route
app = Harness(route=route)
with st.form("new"):
    request = st.text_area("Demande", placeholder="Panne Wi-Fi\nSymptôme: erreur de connexion")
    fault = st.selectbox("Panne simulée du diagnostic", ["none", "once", "always"])
    if st.form_submit_button("Démarrer") and request.strip():
        st.session_state.task = app.run(request, fault=fault)["id"]

existing = st.text_input("ID de la tâche à reprendre")
if st.button("Ouvrir") and existing:
    try:
        app.get(existing)
        st.session_state.task = existing
    except KeyError:
        st.error("Tâche introuvable")

if "task" in st.session_state:
    state = app.get(st.session_state.task)
    if state["status"] == "clarify":
        with st.form("clarify"):
            extra = st.text_input(state["message"])
            if st.form_submit_button("Préciser") and extra.strip():
                app.run(task_id=state["id"], clarification=extra)
                st.rerun()
    if state["status"] == "approval":
        st.write(state["message"])
        yes, no = st.columns(2)
        if yes.button("Autoriser"):
            app.run(task_id=state["id"], approved=True)
            st.rerun()
        if no.button("Refuser"):
            app.run(task_id=state["id"], approved=False)
            st.rerun()
    st.write(state["message"])
    st.code(state["id"])
    if state["result"]:
        st.json(state["result"])
    with st.expander("Trace d'exécution", expanded=True):
        st.json(state["trace"])
