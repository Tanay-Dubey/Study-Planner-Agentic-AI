# Declaration:
# Gemini was used for code debugging and testing
import streamlit as st
import uuid
import sys
import os

# Backend import path setup
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend import get_graph, run_local_chat_turn
from langchain_core.messages import HumanMessage, AIMessage

# page config
st.set_page_config(page_title="OTH Study Planner", page_icon="🎓", layout="wide")

# css
st.markdown("""
<style>
    .stChatMessage {
        border-radius: 10px;
        padding: 10px;
        margin-bottom: 10px;
    }
    .stChatMessage.user {
        background-color: #f0f2f6;
    }
    .stChatMessage.assistant {
        background-color: #e8f0fe;
    }
    .sidebar-content {
        padding: 10px;
    }
</style>
""", unsafe_allow_html=True)


if "sessions" not in st.session_state:
    st.session_state.sessions = {} # Session storage structure

if "current_session_id" not in st.session_state:
    # Create first session
    initial_id = str(uuid.uuid4())
    st.session_state.sessions[initial_id] = {"name": "Plan 1", "messages": [], "context": None}
    st.session_state.current_session_id = initial_id

if "graph" not in st.session_state:
    st.session_state.graph = get_graph()

# sidebar
with st.sidebar:
    st.title("🗂️ Plans")
    
    if st.button("+ New Plan", type="primary", use_container_width=True):
        new_id = str(uuid.uuid4())
        session_count = len(st.session_state.sessions) + 1
        st.session_state.sessions[new_id] = {"name": f"Plan {session_count}", "messages": [], "context": None}
        st.session_state.current_session_id = new_id
        st.rerun()

    st.divider()

    # List Sessions
    for sess_id, sess_data in st.session_state.sessions.items():
        if st.button(sess_data["name"], key=sess_id, use_container_width=True, 
                     type="secondary" if sess_id != st.session_state.current_session_id else "primary"):
            st.session_state.current_session_id = sess_id
            st.rerun()

# main chat interface
current_id = st.session_state.current_session_id
current_session = st.session_state.sessions[current_id]
st.header(f"🎓 {current_session['name']}")

# Initialize messages if empty
if not current_session["messages"]:
    current_session["messages"].append(AIMessage(content="Hello! I am your OTH Study Planner. Which semester are you planning for?"))

# Display History
for msg in current_session["messages"]:
    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    with st.chat_message(role):
        st.markdown(msg.content)

# Handle Input
if prompt := st.chat_input("Type your message..."):
    # 1. Display User Message
    with st.chat_message("user"):
        st.markdown(prompt)
    current_session["messages"].append(HumanMessage(content=prompt))

    # 2. Process based on Mode (Graph vs Local Chat)
    with st.chat_message("assistant"):
        response_msg = ""
        with st.spinner("Thinking..."):
            
            # MODE A: Local Chat (If context exists)
            if current_session.get("context"):
                ctx = current_session["context"]
                response_msg = run_local_chat_turn(
                    history=current_session["messages"][:-1], # Pass history excluding new prompt (added inside func if needed)
                    sql_result=ctx["sql"],
                    rag_content=ctx["rag"],
                    user_input=prompt
                )
            
            # MODE B: Planning Graph (If no context yet)
            else:
                app_input = {"messages": current_session["messages"], "question": prompt}
                config = {"configurable": {"thread_id": current_id}}
                
                final_state = st.session_state.graph.invoke(app_input, config=config)
                
                if final_state.get("messages"):
                    last_msg = final_state["messages"][-1]
                    response_msg = last_msg.content
                    
                    
                    # This enables switching to Local Chat for follow-ups
                    sql_res = final_state.get("sql_result", "No SQL Data.")
                    
                    # RAG Summary extraction
                    rag_res = "No RAG Context found."
                    for msg in reversed(final_state["messages"]):
                        if isinstance(msg, AIMessage) and "**RAG AGENT SUMMARY:**" in str(msg.content):
                            rag_res = msg.content
                            break
                    
                    # Lock context if SQL data exists
                    if sql_res and sql_res != "No SQL Data.":
                        current_session["context"] = {
                            "sql": sql_res,
                            "rag": rag_res
                        }

        st.markdown(response_msg)
        current_session["messages"].append(AIMessage(content=response_msg))

