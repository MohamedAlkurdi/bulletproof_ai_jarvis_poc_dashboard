import time
from datetime import datetime, timedelta, timezone
import requests
import streamlit as st
from markdowns import *

# ==========================================
# Configuration & Setup
# ==========================================
API_URL = "https://arrest-washtub-repurpose.ngrok-free.dev/api"  # Change this to your actual backend URL when deployed

st.set_page_config(page_title="POC Control Center", page_icon="✨", layout="wide")
st.markdown(markdown1, unsafe_allow_html=True)

# ==========================================
# Session State Initialization
# ==========================================
if "user" not in st.session_state:
    st.session_state.user = None
if "thread" not in st.session_state:
    st.session_state.thread = None
if "trace" not in st.session_state:
    st.session_state.trace = []
if "last_answer" not in st.session_state:
    st.session_state.last_answer = ""
if "pipeline_started_at" not in st.session_state:
    st.session_state.pipeline_started_at = time.time()

# ==========================================
# Helper Functions
# ==========================================
def now():
    return datetime.now().strftime("%H:%M:%S")

def dt(v):
    if not v:
        return None
    if isinstance(v, datetime):
        return v
    try:
        return datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except Exception:
        return None

def render_trace(box, items):
    box.markdown("<div class='logbox'>" + "\n".join(items).replace("\n", "<br>") + "</div>", unsafe_allow_html=True)

# ==========================================
# API Wrapper Functions
# ==========================================
def api_login(phone):
    try:
        res = requests.post(f"{API_URL}/users/login", json={"phone": phone})
        return res.json().get("user") if res.status_code == 200 else None
    except Exception as e:
        st.error(f"Backend connection error: {e}")
        return None

def api_create_user(full_name, phone):
    try:
        res = requests.post(f"{API_URL}/users/create", json={"full_name": full_name, "phone": phone})
        return res.json().get("user") if res.status_code == 200 else None
    except Exception:
        return None

def api_init_thread(user_id):
    try:
        res = requests.post(f"{API_URL}/threads/init", json={"user_id": user_id})
        return res.json().get("thread") if res.status_code == 200 else None
    except Exception:
        return None

def api_get_messages(thread_id):
    try:
        res = requests.get(f"{API_URL}/threads/{thread_id}/messages")
        return res.json().get("messages", []) if res.status_code == 200 else []
    except Exception:
        return []

def api_get_dashboard(user_id):
    try:
        res = requests.get(f"{API_URL}/dashboard/{user_id}")
        if res.status_code == 200:
            data = res.json()
            return data.get("threads", []), data.get("memories", [])
    except Exception:
        pass
    return [], []

def api_run_pipeline(question, user_id, thread_id):
    try:
        res = requests.post(f"{API_URL}/pipeline/run", json={
            "question": question,
            "user_id": user_id,
            "thread_id": thread_id,
        })
        if res.status_code == 200:
            data = res.json()
            return data.get("answer", ""), data.get("trace", [])
        return f"Error: {res.json().get('message', 'Unknown API Error')}", []
    except Exception as e:
        return f"Connection Error: {e}", []


def api_update_memory(user_id, incoming_message, outgoing_message_answer):
    try:
        requests.post(f"{API_URL}/memory/update", json={
            "user_id": user_id,
            "incoming_message": incoming_message,
            "outgoing_message": {"answer": outgoing_message_answer}
        })
        return True
    except Exception:
        return False


def api_add_crm_event(user, thread_id, incoming_message_id, outgoing_message_id):
    try:
        payload = {
            "user": user,
            "thread_id": thread_id,
            "incoming_message": {"id": incoming_message_id},
            "outgoing_message": {"id": outgoing_message_id},
        }
        res = requests.post(f"{API_URL}/crm/add", json=payload)
        return res.status_code == 200
    except Exception:
        return False

def api_get_system_stats():
    try:
        res = requests.get(f"{API_URL}/system/stats")
        return res.json() if res.status_code == 200 else {"knowledge_sources": 0, "knowledge_chunks": 0}
    except Exception:
        return {"knowledge_sources": 0, "knowledge_chunks": 0}

def api_get_all_users():
    try:
        res = requests.get(f"{API_URL}/users")
        return res.json().get("users", []) if res.status_code == 200 else []
    except Exception:
        return []

def api_delete_user_history(user_id):
    try:
        requests.delete(f"{API_URL}/users/{user_id}/history")
        st.toast(f"History deleted for user {user_id}", icon="✅")
    except Exception as e:
        st.error("Failed to delete history")

# ==========================================
# Sidebar & Authentication
# ==========================================
with st.sidebar:
    st.markdown("### Session")
    mode = st.radio("Mode", ["Login", "Create account"], horizontal=True)
    phone = st.text_input("Phone number")
    full_name = st.text_input("Full name", placeholder="Jamie Smith") if mode == "Create account" else ""
    
    if st.button("Continue", key="continue_btn", use_container_width=True) and phone.strip():
        if mode == "Create account":
            st.session_state.user = api_create_user(full_name.strip() or "Guest User", phone.strip())
        else:
            st.session_state.user = api_login(phone.strip())
            
        if st.session_state.user:
            st.session_state.thread = api_init_thread(st.session_state.user["id"])
            st.session_state.trace = [f"[{now()}] Session ready via API for {st.session_state.user.get('full_name', 'User')}"]
            st.session_state.last_answer = ""
            st.rerun()
        else:
            st.error("Operation failed. User not found or backend is down.")
            
    if st.button("Reset", key="reset_btn", use_container_width=True):
        st.session_state.user = None
        st.session_state.thread = None
        st.session_state.trace = []
        st.session_state.last_answer = ""
        st.rerun()
    st.markdown("---")
    st.caption("All users are treated as admins in this demo.")

if not st.session_state.user:
    st.markdown("## Open a session")
    st.write("Use the sidebar to create or open a quick session.")
    st.stop()

# ==========================================
# Main Dashboard Layout
# ==========================================
user = st.session_state.user
thread = st.session_state.thread or api_init_thread(user["id"])
st.session_state.thread = thread

st.title("POC Control Center")
st.write("Live pipeline trace, user dashboard, and system overview.")
st.markdown(markdown2, unsafe_allow_html=True)

# Keep previous CSS styles
st.markdown("""
<style>
/* ... (Keep your previous CSS for button colors here) ... */
div[data-testid="stButton"] button.st-key-run_pipeline_btn { background-color: #2563eb !important; color: #ffffff !important; }
</style>
""", unsafe_allow_html=True)

left, right = st.columns([1.25, 0.85], gap="large")

with left:
    st.markdown("### Conversation")
    messages = api_get_messages(thread["id"])
    for msg in messages:
        with st.chat_message("user" if msg.get("direction") == "incoming" else "assistant"):
            st.write(msg.get("content", ""))

    question = st.text_area("Message", placeholder="Ask your question here...", height=120)
    a, b = st.columns([0.28, 0.72])
    with a:
        go = st.button("Run pipeline", key="run_pipeline_btn", type="primary", use_container_width=True)
    with b:
        st.caption("Awaiting response from backend API...")

    if go and question.strip():
        st.session_state.pipeline_started_at = time.time()
        with st.spinner("Processing in backend..."):
            answer, trace_items = api_run_pipeline(question.strip(), user["id"], thread["id"])
        
        st.session_state.trace = trace_items
        st.session_state.last_answer = answer

        # Auto-update memories (best-effort)
        try:
            api_update_memory(user_id=user["id"], incoming_message=question.strip(), outgoing_message_answer=answer)
        except Exception:
            pass

        # Try to auto-create CRM event by extracting IDs from trace (best-effort)
        try:
            import re

            incoming_id = None
            outgoing_id = None
            for t in trace_items or []:
                if incoming_id is None:
                    m = re.search(r"incoming[_ ]message[_ ](?:id|id=|record has been created )[:= ]?(\d+)", t, flags=re.IGNORECASE)
                    if m:
                        incoming_id = int(m.group(1))
                if outgoing_id is None:
                    m2 = re.search(r"outgoing[_ ]message[_ ](?:id|id=|record has been created )[:= ]?(\d+)", t, flags=re.IGNORECASE)
                    if m2:
                        outgoing_id = int(m2.group(1))

            if incoming_id and outgoing_id:
                api_add_crm_event(user, thread.get("id"), incoming_id, outgoing_id)
        except Exception:
            pass

        st.rerun()

    if st.session_state.last_answer:
        st.markdown("### Latest answer")
        st.success(st.session_state.last_answer)

with right:
    st.markdown("### Behind the scenes (API Trace)")
    render_trace(st.empty(), st.session_state.trace or ["No pipeline executed yet."])

st.markdown("---")

# ==========================================
# Statistics & Analytics
# ==========================================
st.markdown("## User Statistics")
user_threads, user_memories = api_get_dashboard(user["id"])

# Compute recent and active threads locally based on fetched data
cutoff = datetime.now(timezone.utc) - timedelta(days=7)
user_recent = []
active_threads = []

for th in user_threads:
    if th.get("last_message_at"):
        active_threads.append(th)
        last_dt = dt(th.get("last_message_at"))
        if last_dt:
            if last_dt.tzinfo is None:
                last_dt = last_dt.replace(tzinfo=timezone.utc)
            if last_dt >= cutoff:
                user_recent.append((th, last_dt))

user_recent = sorted(user_recent, key=lambda x: x[1], reverse=True)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Active threads", len(active_threads))
m2.metric("Snapshots", len(user_memories))
m3.metric("7-day conversations", len(user_recent))
m4.metric("Role", "Admin")

c1, c2 = st.columns(2, gap="large")
with c1:
    st.markdown("### User activity")
    if not active_threads:
        st.info("No active thread activity yet.")
    for th in sorted(active_threads, key=lambda x: dt(x.get("last_message_at")) or datetime.min, reverse=True)[:8]:
        last = dt(th.get("last_message_at"))
        st.markdown(f"<div class='card'><strong>Thread #{th['id']}</strong><br>Status: {th.get('status', 'unknown')}<br>Last message: {last.strftime('%Y-%m-%d %H:%M') if last else 'N/A'}</div>", unsafe_allow_html=True)
with c2:
    st.markdown("### Recent memories")
    if not user_memories:
        st.info("No memory snapshots available.")
    for mem in user_memories[:6]:
        st.markdown(f"<div class='card'><strong>{mem.get('memory_type', 'general')}</strong><br>{(mem.get('content', '')[:220])}</div>", unsafe_allow_html=True)

st.markdown("---")
st.markdown("## System Overview")
sys_stats = api_get_system_stats()
q1, q2 = st.columns(2)
q1.metric("Knowledge Sources", sys_stats.get("knowledge_sources", 0))
q2.metric("Knowledge Chunks", sys_stats.get("knowledge_chunks", 0))

st.markdown("## System Statistics")
users = api_get_all_users()

cols = st.columns([3, 2, 2, 3, 2])
headers = ["User", "Status", "Messages Count", "Last Activity", "Action"]
for col, header in zip(cols, headers):
    col.markdown(f"**{header}**")

st.divider()

for u in users:
    cols = st.columns([3, 2, 2, 3, 2])
    cols[0].write(u.get("full_name", "Unnamed"))
    cols[1].write(u.get("status", "active"))
    cols[2].write(u.get("messages_count", 0))  # Provided by the new API
    
    # Optional: Format the created_at date if available
    last_act = u.get("created_at")
    cols[3].write(last_act[:10] if last_act else "N/A") 
    
    if cols[4].button("Delete", key=f"del_{u['id']}", use_container_width=True):
        api_delete_user_history(u["id"])
        st.rerun()

    st.divider()