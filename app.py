import streamlit as st

from harness import Harness
from support_agent import DEFAULT_OLLAMA_MODEL

st.set_page_config(page_title="Campus-Sim", page_icon="🛠️")
st.title("Support Campus-Sim")
mode = st.sidebar.radio("Exécution", ["Hors ligne", "Ollama"])
model = None
if mode == "Ollama":
    model = st.sidebar.text_input("Modèle Ollama", DEFAULT_OLLAMA_MODEL).strip() or DEFAULT_OLLAMA_MODEL
app = Harness(model=model)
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
