import os
import uuid
import streamlit as st

from app.ingest import ingest_pdf
from app.retrieve import retrieve_chunks
from app.generate import generate_answer

from app.database import (
    init_db,
    create_chat as db_create_chat,
    save_message,
    get_all_chats,
    get_chat,
    delete_chat as db_delete_chat,
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="LangChain PDF RAG",
    page_icon="📚",
    layout="wide",
)


# ============================================================
# INITIALIZE DATABASE
# ============================================================

init_db()


# ============================================================
# SESSION STATE
# ============================================================

if "chats" not in st.session_state:
    st.session_state.chats = {}

if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None

if "db_loaded" not in st.session_state:
    st.session_state.db_loaded = False


# ============================================================
# LOAD CHATS FROM SQLITE
# ============================================================

if not st.session_state.db_loaded:

    saved_chats = get_all_chats()

    for chat_info in saved_chats:

        chat_id = chat_info["chat_id"]

        full_chat = get_chat(chat_id)

        if full_chat:

            st.session_state.chats[chat_id] = {
                "pdf_name": full_chat["pdf_name"],
                "messages": full_chat["messages"],
                "chunk_count": 0,
            }

    st.session_state.db_loaded = True


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def create_chat(pdf_name):
    """
    Create a new chat in both Streamlit session
    and SQLite database.
    """

    chat_id = str(uuid.uuid4())

    # Save chat to SQLite
    db_create_chat(
        chat_id,
        pdf_name,
    )

    # Save chat to session
    st.session_state.chats[chat_id] = {
        "pdf_name": pdf_name,
        "messages": [],
        "chunk_count": 0,
    }

    st.session_state.current_chat_id = chat_id

    return chat_id


def get_current_chat():
    """
    Return currently selected chat.
    """

    chat_id = st.session_state.current_chat_id

    if chat_id is None:
        return None

    return st.session_state.chats.get(chat_id)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:



    st.title("📚 LangChain PDF RAG")

    st.divider()

    # ========================================================
    # NEW CHAT
    # ========================================================

    if st.button(
        "➕ New Chat",
        use_container_width=True,
    ):

        st.session_state.current_chat_id = None

        st.rerun()

    st.divider()

    # ========================================================
    # RECENT CHATS
    # ========================================================

    st.subheader("Recent Chats")

    if not st.session_state.chats:

        st.caption("No chats yet.")

    else:

        # Newest chats first
        chat_items = list(
            st.session_state.chats.items()
        )

        chat_items.reverse()

        for chat_id, chat in chat_items:

            pdf_name = chat["pdf_name"]

            # ------------------------------------------------
            # CREATE CHAT TITLE
            # ------------------------------------------------

            chat_title = pdf_name

            for message in chat["messages"]:

                if message["role"] == "user":

                    chat_title = message["content"]

                    break

            # Shorten title
            if len(chat_title) > 28:

                chat_title = (
                    chat_title[:28] + "..."
                )

            # ------------------------------------------------
            # ACTIVE CHAT
            # ------------------------------------------------

            is_active = (
                chat_id
                == st.session_state.current_chat_id
            )

            # ------------------------------------------------
            # CHAT + DELETE BUTTON
            # ------------------------------------------------

            chat_col, delete_col = st.columns(
                [5, 1]
            )

            # ------------------------------------------------
            # OPEN CHAT
            # ------------------------------------------------

            with chat_col:

                if st.button(
                    f"📄 {chat_title}",
                    key=f"chat_{chat_id}",
                    use_container_width=True,
                    type=(
                        "primary"
                        if is_active
                        else "secondary"
                    ),
                ):

                    st.session_state.current_chat_id = (
                        chat_id
                    )

                    st.rerun()

            # ------------------------------------------------
            # DELETE CHAT
            # ------------------------------------------------

            with delete_col:

                if st.button(
                    "🗑️",
                    key=f"delete_{chat_id}",
                    help="Delete this chat",
                    use_container_width=True,
                ):

                    # Delete from SQLite
                    db_delete_chat(chat_id)

                    # Delete from session
                    if chat_id in st.session_state.chats:

                        del st.session_state.chats[
                            chat_id
                        ]

                    # If currently selected
                    if (
                        st.session_state.current_chat_id
                        == chat_id
                    ):

                        st.session_state.current_chat_id = (
                            None
                        )

                    st.rerun()


# ============================================================
# MAIN AREA
# ============================================================

st.title("📚 LangChain PDF RAG")


# ============================================================
# CURRENT CHAT
# ============================================================

current_chat = get_current_chat()


# ============================================================
# NO ACTIVE CHAT
# ============================================================

if current_chat is None:

    st.write(
        "Upload a PDF and start a conversation."
    )

    # --------------------------------------------------------
    # PDF UPLOAD
    # --------------------------------------------------------

    uploaded_file = st.file_uploader(
        "Upload your PDF",
        type=["pdf"],
    )

    # --------------------------------------------------------
    # PROCESS PDF
    # --------------------------------------------------------

    if uploaded_file is not None:

        os.makedirs(
            "data",
            exist_ok=True,
        )

        pdf_path = os.path.join(
            "data",
            uploaded_file.name,
        )

        # Save uploaded PDF
        with open(
            pdf_path,
            "wb",
        ) as file:

            file.write(
                uploaded_file.getbuffer()
            )

        # ----------------------------------------------------
        # PROCESS
        # ----------------------------------------------------

        if st.button(
            "🚀 Process PDF",
            type="primary",
        ):

            with st.spinner(
                "Processing PDF..."
            ):

                chunk_count = ingest_pdf(
                    pdf_path
                )

            # Create chat
            chat_id = create_chat(
                uploaded_file.name
            )

            # Store chunk count
            st.session_state.chats[
                chat_id
            ]["chunk_count"] = chunk_count

            st.success(
                "PDF processed successfully!"
            )

            st.rerun()


# ============================================================
# ACTIVE CHAT
# ============================================================

else:

    pdf_name = current_chat["pdf_name"]

    # --------------------------------------------------------
    # PDF INFORMATION
    # --------------------------------------------------------

    st.caption(
        f"📄 {pdf_name}"
    )

    if current_chat.get("chunk_count", 0) > 0:

        st.caption(
            f"📦 {current_chat['chunk_count']} chunks"
        )

    st.divider()

    # ========================================================
    # DISPLAY CHAT HISTORY
    # ========================================================

    for message in current_chat["messages"]:

        role = message["role"]

        # ====================================================
        # ASSISTANT MESSAGE
        # ====================================================

        if role == "assistant":

            # ------------------------------------------------
            # IMPORTANT:
            # SHOW RETRIEVED CHUNKS BEFORE ANSWER
            # ------------------------------------------------

            if "chunks" in message:

                chunks = message["chunks"]

                with st.expander(
                    f"🔍 Retrieved {len(chunks)} relevant chunks"
                ):

                    for i, chunk in enumerate(
                        chunks,
                        start=1,
                    ):

                        st.markdown(
                            f"### 📄 Chunk {i}"
                        )

                        st.write(chunk)

                        if i < len(chunks):

                            st.divider()

            # ------------------------------------------------
            # ASSISTANT ANSWER
            # ------------------------------------------------

            with st.chat_message("assistant"):

                st.markdown(
                    message["content"]
                )

        # ====================================================
        # USER MESSAGE
        # ====================================================

        else:

            with st.chat_message("user"):

                st.markdown(
                    message["content"]
                )


# ============================================================
# GLOBAL CHAT INPUT
# ============================================================

question = st.chat_input(
    "Ask something about your PDF..."
)


# ============================================================
# PROCESS QUESTION
# ============================================================

if question:

    # ========================================================
    # NO PDF
    # ========================================================

    if current_chat is None:

        st.warning(
            "📄 Please upload and process a PDF "
            "before asking questions."
        )

    # ========================================================
    # PDF EXISTS
    # ========================================================

    else:

        # ====================================================
        # USER MESSAGE
        # ====================================================

        with st.chat_message("user"):

            st.markdown(question)

        # ----------------------------------------------------
        # SAVE USER MESSAGE TO SQLITE
        # ----------------------------------------------------

        save_message(
            chat_id=st.session_state.current_chat_id,
            role="user",
            content=question,
        )

        # ----------------------------------------------------
        # SAVE USER MESSAGE TO SESSION
        # ----------------------------------------------------

        current_chat["messages"].append(
            {
                "role": "user",
                "content": question,
            }
        )

        # ====================================================
        # STEP 1 — RETRIEVE CHUNKS
        # ====================================================

        retrieval_status = st.empty()

        retrieval_status.info(
            "🔍 Retrieving relevant information from your PDF..."
        )

        chunks = retrieve_chunks(
            question,
            k=5,
        )

        # ====================================================
        # STEP 2 — SHOW RETRIEVAL RESULT
        # ====================================================

        retrieval_status.success(
            f"🔍 Retrieved {len(chunks)} relevant chunks"
        )

        # ----------------------------------------------------
        # SHOW CHUNKS BEFORE ANSWER
        # ----------------------------------------------------

        with st.expander(
            f"📚 View retrieved {len(chunks)} relevant chunks"
        ):

            for i, chunk in enumerate(
                chunks,
                start=1,
            ):

                st.markdown(
                    f"### 📄 Chunk {i}"
                )

                st.write(
                    chunk.page_content
                )

                if i < len(chunks):

                    st.divider()

        # ====================================================
        # STEP 3 — DOCUMENT CONTEXT
        # ====================================================

        document_context = "\n\n".join(
            chunk.page_content
            for chunk in chunks
        )

        # ====================================================
        # STEP 4 — PREVIOUS CONVERSATION
        # ====================================================

        previous_conversation = ""

        # Exclude current question
        for message in current_chat[
            "messages"
        ][:-1]:

            previous_conversation += (
                f"{message['role'].upper()}: "
                f"{message['content']}\n\n"
            )

        # ====================================================
        # STEP 5 — COMBINE CONTEXT
        # ====================================================

        full_context = f"""
DOCUMENT CONTEXT:

{document_context}


PREVIOUS CONVERSATION:

{previous_conversation}
"""

        # ====================================================
        # STEP 6 — GENERATE ANSWER
        # ====================================================

        generation_status = st.empty()

        generation_status.info(
            "🧠 Generating answer using Llama 3.2..."
        )

        answer = generate_answer(
            question,
            full_context,
        )

        generation_status.success(
            "✅ Answer generated"
        )

        # ====================================================
        # STEP 7 — DISPLAY ANSWER
        # ====================================================

        with st.chat_message("assistant"):

            st.markdown(answer)

        # ====================================================
        # STEP 8 — SAVE ASSISTANT MESSAGE TO SQLITE
        # ====================================================

        save_message(
            chat_id=st.session_state.current_chat_id,
            role="assistant",
            content=answer,
            chunks=[
                chunk.page_content
                for chunk in chunks
            ],
        )

        # ====================================================
        # STEP 9 — SAVE ASSISTANT MESSAGE TO SESSION
        # ====================================================

        current_chat["messages"].append(
            {
                "role": "assistant",
                "content": answer,
                "chunks": [
                    chunk.page_content
                    for chunk in chunks
                ],
            }
        )