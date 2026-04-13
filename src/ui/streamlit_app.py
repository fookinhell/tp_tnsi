"""
Streamlit UI — Driving Adapter

The Streamlit app is a DRIVING adapter: it initiates actions
on the domain through services. Like the API controller, it
depends on the domain but the domain does not know about it.

Run with: python -m streamlit run src/ui/streamlit_app.py
"""

from typing import List

import streamlit as st
from dotenv import load_dotenv

from src.domain.model.chat_history import ChatHistory
from src.domain.model.role import Role
from src.domain.services.chat_service import ChatService
from src.domain.services.conversation_service import ConversationService
from src.infrastructure.llm.cohere_adapter import CohereAdapter
from src.infrastructure.storage.sqlite_storage_adapter import SQLiteStorageAdapter


def _build_services() -> tuple[ChatService, ConversationService]:
    """Wire up real adapters — composition root for Streamlit."""
    load_dotenv()

    llm_provider = CohereAdapter()
    storage = SQLiteStorageAdapter()

    chat_service = ChatService(llm_provider=llm_provider)
    conversation_service = ConversationService(storage=storage)

    return chat_service, conversation_service


def _read_context_files(files) -> List[str]:
    """Read uploaded files and extract text content for LLM context."""
    contexts: List[str] = []
    for file in files:
        raw = file.read()
        if isinstance(raw, str):
            text = raw
        else:
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                text = raw.decode("latin-1", errors="ignore")

        if text.strip():
            contexts.append(f"File: {file.name}\n{text}")
    return contexts


def _ensure_state() -> None:
    """Initialize session state on first run."""
    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = None
    if "history" not in st.session_state:
        st.session_state.history = ChatHistory()
    if "contexts" not in st.session_state:
        st.session_state.contexts = []


def _render_history(history: ChatHistory) -> None:
    """Display all messages in the conversation."""
    for message in history:
        role = "user" if message.role == Role.USER else "assistant"
        with st.chat_message(role):
            if message.role == Role.SYSTEM:
                st.markdown(f"_System_: {message.content}")
            else:
                st.markdown(message.content)


def main() -> None:
    st.set_page_config(page_title="AI Chatbot", page_icon="💬")
    st.title("AI Chatbot")

    chat_service, conversation_service = _build_services()
    _ensure_state()

    conversations = sorted(conversation_service.list_conversations())
    current_id = st.session_state.conversation_id

    # --- Sidebar: conversation management ---
    st.sidebar.subheader("Conversations")
    if st.sidebar.button("New chat"):
        new_id = conversation_service.create_conversation()
        st.session_state.conversation_id = new_id
        st.session_state.history = ChatHistory()
        st.rerun()

    if current_id and current_id not in conversations:
        st.session_state.conversation_id = None
        st.session_state.history = ChatHistory()
        current_id = None

    search_term = st.sidebar.text_input(
        "Search", value="", placeholder="Filter by id"
    ).strip().lower()
    if search_term:
        filtered_conversations = [
            conv_id for conv_id in conversations if search_term in conv_id.lower()
        ]
    else:
        filtered_conversations = conversations

    st.sidebar.caption(f"{len(filtered_conversations)} conversation(s)")

    list_container = st.sidebar.container(height=320)
    with list_container:
        if not filtered_conversations:
            st.caption("No conversations found.")
        for conv_id in filtered_conversations:
            label = f"{conv_id[:16]}...{conv_id[-8:]}" if len(conv_id) > 36 else conv_id
            if conv_id == current_id:
                label = f"▶ {label}"

            if st.button(label, key=f"conversation-{conv_id}"):
                history = conversation_service.load_conversation(conv_id) or ChatHistory()
                st.session_state.conversation_id = conv_id
                st.session_state.history = history
                st.rerun()

    # --- Sidebar: context file upload ---
    uploaded_files = st.sidebar.file_uploader("Context files", accept_multiple_files=True)
    if uploaded_files:
        st.session_state.contexts = _read_context_files(uploaded_files)

    if st.session_state.contexts:
        st.sidebar.caption(f"Context files: {len(st.session_state.contexts)}")

    # --- Main area: conversation display ---
    conversation_id = st.session_state.conversation_id
    if conversation_id:
        st.caption(f"Conversation: {conversation_id}")
        _render_history(st.session_state.history)
    else:
        st.info("Start a new conversation or pick one from the sidebar.")

    # --- Chat input ---
    user_input = st.chat_input("Type your message")
    if user_input:
        if not conversation_id:
            conversation_id = conversation_service.create_conversation()
            st.session_state.conversation_id = conversation_id
            st.session_state.history = ChatHistory()

        history = st.session_state.history
        context = st.session_state.contexts or None

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            with st.spinner("Thinking..."):
                assistant_message = chat_service.send_message(
                    user_input, history, context=context
                )
            message_placeholder.markdown(assistant_message.content)

        conversation_service.save_conversation(conversation_id, history)
        st.rerun()


if __name__ == "__main__":
    main()
