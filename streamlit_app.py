import streamlit as st
import json
import urllib.request
import urllib.error
import os

# Set page configuration for a premium look and feel
st.set_page_config(
    page_title="RAG Assistant",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Custom CSS for premium styling (sleek dark/light cards, glowing button effects)
st.markdown(
    """
    <style>
    .main {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    .stTextInput>div>div>input {
        border-radius: 10px;
        border: 2px solid #5a67d8;
        padding: 10px 15px;
    }
    .stButton>button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 10px 24px;
        border-radius: 10px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(118, 75, 162, 0.4);
    }
    .response-card {
        background-color: white;
        padding: 24px;
        border-radius: 16px;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.05);
        border-left: 5px solid #764ba2;
        margin-top: 20px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Header
st.title("🤖 RAG Knowledge Assistant")
st.write("Ask questions and get answers grounded in your ingested document context.")

# API Backend Configuration
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/query")
HEALTH_URL = API_URL.replace("/query", "/health")

# Check API health
with st.sidebar:
    st.header("Settings & Status")
    try:
        req = urllib.request.Request(HEALTH_URL, method="GET")
        with urllib.request.urlopen(req, timeout=2) as response:
            if response.status == 200:
                st.success("🟢 Connected to RAG Backend")
            else:
                st.warning("⚠️ RAG Backend unhealthy")
    except Exception:
        st.error("🔴 Backend Offline (Start it with: `uv run uvicorn rag.main:app --reload`)")

# Form for user queries
with st.form("query_form", clear_on_submit=False):
    user_query = st.text_input(
        "Enter your question:",
        placeholder="e.g. What is RAG?",
        help="Type your question here to query the backend database."
    )
    submit_button = st.form_submit_button(label="Submit Question")

if submit_button:
    if not user_query.strip():
        st.warning("Please enter a valid question.")
    else:
        with st.spinner("Querying context and generating response..."):
            try:
                data = json.dumps({"question": user_query}).encode("utf-8")
                req = urllib.request.Request(
                    API_URL,
                    data=data,
                    headers={"Content-Type": "application/json"},
                    method="POST"
                )
                with urllib.request.urlopen(req, timeout=30) as response:
                    res_body = response.read().decode("utf-8")
                    if response.status == 200:
                        res_json = json.loads(res_body)
                        answer = res_json.get("answer", "No answer field found in response.")
                        st.markdown(
                            f"""
                            <div class="response-card">
                                <h3>Answer</h3>
                                <p>{answer}</p>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                    else:
                        st.error(f"Error {response.status}: {res_body}")
            except urllib.error.URLError as e:
                st.error("Could not connect to the backend. Please make sure the FastAPI server is running on port 8000.")
            except Exception as e:
                st.error(f"An unexpected error occurred: {e}")

