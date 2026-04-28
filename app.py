import streamlit as st
import json
import os
from datetime import datetime
from ingest import process_pdf_dynamically
from study_brain import get_study_guidance, load_memory, save_weak_topic

# --- 1. CONFIG & CLEAN CSS ---
st.set_page_config(page_title="Architect AI", layout="wide", page_icon="⚡")

st.markdown("""
    <style>
    /* Main Background */
    .stApp { background-color: #0E1117; color: #FFFFFF; }
    
    /* Navigation Card */
    .nav-card {
        background: rgba(255, 255, 255, 0.05);
        padding: 50px 20px;
        border-radius: 20px;
        border: 1px solid rgba(0, 180, 219, 0.3);
        text-align: center;
        transition: 0.4s ease;
        margin-bottom: 10px;
        min-height: 250px;
    }
    .nav-card:hover {
        background: rgba(0, 180, 219, 0.15);
        transform: translateY(-10px);
        border: 1px solid #00B4DB;
        box-shadow: 0px 10px 30px rgba(0, 180, 219, 0.2);
    }
    
    /* Center the Navigator */
    .nav-container {
        display: flex;
        justify-content: center;
        align-items: center;
        padding-top: 50px;
    }

    /* Modern Buttons */
    .stButton>button {
        border-radius: 12px;
        background: linear-gradient(45deg, #00B4DB, #0083B0);
        color: white;
        font-weight: bold;
        border: none;
        padding: 10px 24px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- 2. STATE MANAGEMENT ---
if 'page' not in st.session_state:
    st.session_state.page = "Navigator"

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

memory = load_memory()

def navigate_to(page_name):
    st.session_state.page = page_name

# --- 3. PAGE: NAVIGATOR ---
if st.session_state.page == "Navigator":
    st.markdown("<h1 style='text-align: center;'>⚡ Study Architect Hub</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #888;'>Select a module to manage your learning environment</p>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="nav-card"><h1>📊</h1><h2>Dashboard</h2><p>Analytics & Mastery</p></div>', unsafe_allow_html=True)
        if st.button("View Progress", key="btn_dash", use_container_width=True):
            navigate_to("Dashboard")
            st.rerun()

    with col2:
        st.markdown('<div class="nav-card"><h1>🤖</h1><h2>AI Tutor</h2><p>Interactive RAG Chat</p></div>', unsafe_allow_html=True)
        if st.button("Start Session", key="btn_tutor", use_container_width=True):
            navigate_to("AI Tutor")
            st.rerun()

    with col3:
        st.markdown('<div class="nav-card"><h1>📅</h1><h2>Planner</h2><p>Exam Schedules</p></div>', unsafe_allow_html=True)
        if st.button("Manage Plan", key="btn_plan", use_container_width=True):
            navigate_to("Planner")
            st.rerun()

    with col4:
        st.markdown('<div class="nav-card"><h1>📁</h1><h2>Materials</h2><p>Vector Ingestion</p></div>', unsafe_allow_html=True)
        if st.button("Upload Files", key="btn_mats", use_container_width=True):
            navigate_to("Materials")
            st.rerun()

# --- 4. PAGE: DASHBOARD ---
elif st.session_state.page == "Dashboard":
    st.button("⬅️ Back to Hub", on_click=navigate_to, args=("Navigator",))
    st.title("📊 Performance Analytics")
    
    m1, m2, m3 = st.columns(3)
    m1.metric("Weak Areas Logged", len(memory["weak_topics"]))
    m2.metric("Active Streak", "12 Days")
    days_left = (datetime(2026, 5, 15) - datetime.now()).days
    m3.metric("Countdown", f"{max(0, days_left)} Days")

    st.markdown("---")
    left, right = st.columns([2, 1])
    with left:
        st.subheader("🎯 Syllabus Mastery")
        st.write("Operating Systems")
        st.progress(85)
        st.write("Network Security")
        st.progress(65)
    with right:
        st.subheader("🔍 Recent Weak Topics")
        for topic in memory["weak_topics"][-5:]:
            st.warning(topic)
    # Inside your Dashboard logic:
    try:
        with open('planner.json', 'r') as f:
            plans = json.load(f)
            # Get the first exam in the list for the countdown
            first_exam = list(plans.keys())[0]
            target_date = datetime.strptime(plans[first_exam], "%Y-%m-%d")
            days_left = (target_date - datetime.now()).days
            m3.metric("Countdown", f"{max(0, days_left)} Days")
    except (FileNotFoundError, IndexError):
        m3.metric("Countdown", "No Exams Set")        

# --- 5. PAGE: AI TUTOR ---
elif st.session_state.page == "AI Tutor":
    st.button("⬅️ Back to Hub", on_click=navigate_to, args=("Navigator",))
    st.title("🤖 RAG-Powered AI Tutor")
    
    for chat in reversed(st.session_state.chat_history):
        with st.chat_message("user"): st.write(chat["q"])
        with st.chat_message("assistant"): st.write(chat["a"])

    with st.form("chat_form", clear_on_submit=True):
        col_input, col_btn = st.columns([4, 1])
        user_input = col_input.text_input("Consult Knowledge Base...")
        if col_btn.form_submit_button("Ask"):
            answer = get_study_guidance(user_input, "2026-05-15")
            st.session_state.chat_history.append({"q": user_input, "a": answer})
            st.rerun()

# --- 6. PAGE: MATERIALS ---
elif st.session_state.page == "Materials":
    st.button("⬅️ Back to Hub", on_click=navigate_to, args=("Navigator",))
    st.title("📁 Materials Management")
    
    # List current files in ChromaDB (Mock-up logic for UI)
    st.subheader("📚 Currently Indexed Files")
    # In a real app, you'd fetch collection names from ChromaDB here
    st.info("Files Available: syllabus.pdf, network_security_notes.pdf")

    st.markdown("---")
    uploaded_file = st.file_uploader("Upload New PDF", type="pdf")
    if uploaded_file and st.button("Vectorize Content"):
        with st.status("Processing..."):
            chunks = process_pdf_dynamically(uploaded_file, uploaded_file.name)
        st.success(f"Embedded {chunks} vectors into ChromaDB.")

# --- 7. PAGE: PLANNER ---
elif st.session_state.page == "Planner":
    st.button("⬅️ Back to Hub", on_click=navigate_to, args=("Navigator",))
    st.title("📅 Smart Exam Planner")
    
    with st.form("planner_form"):
        exam_name = st.text_input("Exam Name", placeholder="e.g., GATE 2026")
        exam_date = st.date_input("Exam Date", datetime(2026, 5, 15))
        submit_plan = st.form_submit_button("Save Exam to Schedule")

    if submit_plan:
        # Load existing or create new
        try:
            with open('planner.json', 'r') as f:
                plans = json.load(f)
        except FileNotFoundError:
            plans = {}
        
        plans[exam_name] = str(exam_date)
        
        with open('planner.json', 'w') as f:
            json.dump(plans, f, indent=4)
        st.success(f"Successfully saved {exam_name}!")