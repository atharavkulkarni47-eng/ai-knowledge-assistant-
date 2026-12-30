
import streamlit as st
from pathlib import Path

from app.database.sqlite_db import (
    initialize_database,
    list_documents
)

from app.services.notes_service import (
    add_note,
    list_notes,
    search_notes,
    remove_note
)

from app.services.ai_service import (
    ask_question,
    index_documents,
    knowledge_base_ready
)


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Knowledge Assistant",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 AI Knowledge Assistant")
st.caption(
    "Your personal knowledge base powered by Gemini, LangChain and FAISS."
)


# --------------------------------------------------
# 2. INITIALIZATION
# --------------------------------------------------

initialize_database()

DOCUMENTS_PATH = Path("data/documents")
DOCUMENTS_PATH.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 3. NAVIGATION TABS
# --------------------------------------------------

tab1, tab2, tab3 = st.tabs([
    "Documents & RAG",
    "Chat with Documents",
    "My Notes"
])


# --------------------------------------------------
# 4. DOCUMENT UPLOAD AND RAG
# --------------------------------------------------

with tab1:

    st.header("Upload your documents")

    uploaded_files = st.file_uploader(
        "Upload PDF, TXT or DOCX files",
        type=["pdf", "txt", "docx"],
        accept_multiple_files=True
    )

    if st.button("Upload Documents"):

        if not uploaded_files:
            st.warning("Please select at least one document.")

        else:
            uploaded_count = 0

            for uploaded_file in uploaded_files:

                destination = DOCUMENTS_PATH / uploaded_file.name

                destination.write_bytes(
                    uploaded_file.getvalue()
                )

                uploaded_count += 1

            st.success(
                f"Successfully uploaded {uploaded_count} document(s)."
            )

    st.divider()

    st.subheader("Build your knowledge base")

    st.write(
        "After uploading documents, build the FAISS index "
        "so the chatbot can search their contents."
    )

    if st.button("Build / Rebuild FAISS Index"):

        with st.spinner(
            "Reading documents, generating embeddings and building FAISS index..."
        ):

            try:
                chunk_count = index_documents()

                st.success(
                    f"Knowledge base created successfully! "
                    f"Total text chunks: {chunk_count}"
                )

            except Exception as error:
                st.error(f"Indexing failed: {error}")

    st.divider()

    st.subheader("Uploaded documents")

    documents = list_documents()

    if documents:

        for document in documents:
            st.write(f"📄 {document['filename']}")

    else:

        files = [
            file_path
            for file_path in DOCUMENTS_PATH.iterdir()
            if file_path.is_file()
        ]

        if files:
            for file_path in files:
                st.write(f"📄 {file_path.name}")
        else:
            st.info("No documents uploaded yet.")


# --------------------------------------------------
# 5. CHATBOT WITH DOCUMENTS
# --------------------------------------------------

with tab2:

    st.header("Chat with your documents")

    st.caption(
        "Ask multiple questions and have a continuous conversation "
        "about your uploaded documents."
    )

    # Initialize conversation history
    if "chat_messages" not in st.session_state:

        st.session_state.chat_messages = []

    # Check knowledge base
    if not knowledge_base_ready():

        st.warning(
            "Upload documents and build the knowledge base first."
        )

    else:

        # Clear chat button
        if st.button("🗑️ Clear Chat", key="clear_chat"):

            st.session_state.chat_messages = []

            st.rerun()

        st.divider()

        # Display previous messages
        for message in st.session_state.chat_messages:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

                if message.get("sources"):

                    with st.expander("📚 View Sources"):

                        for source in message["sources"]:

                            st.write(f"- {source}")

        # Chat input
        question = st.chat_input(
            "Ask something about your documents..."
        )

        if question:

            # Save previous conversation for follow-up questions
            previous_history = [
                {
                    "role": message["role"],
                    "content": message["content"]
                }
                for message in st.session_state.chat_messages
            ]

            # Add user question to conversation
            st.session_state.chat_messages.append({
                "role": "user",
                "content": question
            })

            # Display user question
            with st.chat_message("user"):

                st.markdown(question)

            # Generate AI answer
            with st.chat_message("assistant"):

                with st.spinner(
                    "Searching your documents and generating an answer..."
                ):

                    try:

                        result = ask_question(
                            question,
                            previous_history
                        )

                        answer = result["answer"]
                        sources = result["sources"]

                        # Display answer
                        st.markdown(answer)

                        # Display source documents
                        if sources:

                            with st.expander("📚 View Sources"):

                                for source in sources:

                                    st.write(f"- {source}")

                        # Save assistant response
                        st.session_state.chat_messages.append({
                            "role": "assistant",
                            "content": answer,
                            "sources": sources
                        })

                    except Exception as error:

                        st.error(
                            f"Unable to generate answer: {error}"
                        )

                        # Remove unanswered user message
                        if (
                            st.session_state.chat_messages
                            and st.session_state.chat_messages[-1]["role"] == "user"
                        ):
                            st.session_state.chat_messages.pop()


# --------------------------------------------------
# 6. PERSONAL NOTES
# --------------------------------------------------

with tab3:

    st.header("My Personal Notes")

    st.write(
        "Save, search and manage your personal notes."
    )

    # Add new note
    st.subheader("Create a new note")

    with st.form("add_note_form"):

        note_title = st.text_input(
            "Note title",
            placeholder="Enter note title"
        )

        note_content = st.text_area(
            "Note content",
            placeholder="Write your note here..."
        )

        submitted = st.form_submit_button("Save Note")

        if submitted:

            try:

                note_id = add_note(
                    note_title,
                    note_content
                )

                st.success(
                    f"Note saved successfully! Note ID: {note_id}"
                )

            except ValueError as error:

                st.error(str(error))

            except Exception as error:

                st.error(f"Unable to save note: {error}")

    st.divider()

    # Search notes
    st.subheader("Search your notes")

    search_query = st.text_input(
        "Search by title or content",
        placeholder="Enter keywords..."
    )

    if search_query.strip():

        notes = search_notes(search_query)

    else:

        notes = list_notes()

    # Display notes
    st.subheader("Your saved notes")

    if notes:

        for note in notes:

            with st.expander(note["title"]):

                st.write(note["content"])

                st.caption(
                    f"Note ID: {note['id']}"
                )

                if st.button(
                    "Delete Note",
                    key=f"delete_note_{note['id']}"
                ):

                    if remove_note(note["id"]):

                        st.success("Note deleted successfully.")

                        st.rerun()

                    else:

                        st.error("Could not delete the note.")

    else:

        st.info("No notes found.")
