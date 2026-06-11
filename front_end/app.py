import streamlit as st
import requests
from services.api import get_session, get_history, send_message, upload_documents, get_documents,login, create_session, delete_session, update_title
import uuid


st.set_page_config(
    page_title = "AI Company Brain",
    page_icon = "🤖",
    layout = "wide"
)



if "token" not in st.session_state:

    st.title("Login")

    username = st.text_input(
        "Username"
    )

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        result = login(
            username,
            password
        )

        if "access_token" in result:
            st.session_state["token"] = result["access_token"]
            st.session_state["logged_in"] = True
            st.success("Logged in 🔓")
            st.rerun()

        else:

            st.error(
                "Login failed"
            )

    st.stop()




st.title("🧠 Company Brain")

sessions = get_session()

st.sidebar.title("Sessions")

session_titles = {}

for session in sessions:
    session_titles[session["title"]] = session["session_id"]



#new chat button 

if st.sidebar.button("+ New Chat"):
    new_chat = create_session()
    st.session_state["selected_session_id"] = new_chat["session_id"]
    st.session_state["selected_title"] = new_chat["title"]
    st.rerun()


if sessions:
    if ("selected_title" not in st.session_state):
        st.session_state["selected_title"] = None

    selected_title = st.sidebar.radio(
        "Select a session",
        list(session_titles.keys()),
        index = 0
    )

    selected_session_id = session_titles[selected_title]


#Documents
documents = get_documents()

st.sidebar.divider()

st.sidebar.subheader(
    "Documents"
)

for document in documents:
    st.sidebar.write(f"📜 {document} 📁")


st.sidebar.divider()

st.sidebar.subheader(
    "Upload Document"
)

uploaded_file = st.sidebar.file_uploader(
    "Choose a file",
    type=["pdf", "txt"]
)

if (
    uploaded_file
    and st.sidebar.button("Upload")
):

    result = upload_document(
        uploaded_file
    )

    if "message" in result:

        st.sidebar.success(
            result["message"]
        )

    elif "error" in result:

        st.sidebar.error(
            result["error"]
        )

st.sidebar.divider()

if st.sidebar.button("Logout"):
    del st.session_state["token"]
    st.rerun()

if not sessions:
    st.info("Create your first chat.")
else:
    st.subheader(selected_title)

    new_title = st.text_input(
        "Rename Chat",
        value=selected_title
    )

    if st.button("Update Title"):
        update_title(selected_session_id, new_title)
        st.success("Title updated successfully")
        st.rerun()





    #delete chat button 
    if st.button("Delete Chat"):
        delete_session(selected_session_id)
        st.rerun()



    chat_container = st.container()

    history = get_history(selected_session_id)

    with chat_container:
        for message in history["history"]:
            if message["role"] == "User":

                st.chat_message(
                    "user"
                ).write(
                    message["message"]
                )

            else:

                st.chat_message(
                    "assistant"
                ).write(
                    message["message"]
                )



    #Sources
    if "latest_sources" in st.session_state:    
        st.divider()

        st.subheader(
            "Sources"
        )

        for source in st.session_state[
            "latest_sources"
        ]:

            st.markdown(
                f"""
                📄 **{source['source']}**
                (score: {source['similarity']:.3f})
                """
            )




    user_message = st.chat_input("Ask Question to your company Brain!")

    if user_message:
       with st.chat_message("user"):
            st.write(user_message)
       with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            response = stream_message(
                selected_session_id,
                user_message,
                st.session_state["token"]
                )
            for chunk in response.iter_lines():
                if chunk:
                    full_response += chunk.decode("utf-8")
                    message_placeholder.markdown(full_response)
            st.session_state["latest_sources"] = response.json().get("sources", [])
            st.rerun()
            


            



if st.sidebar.button("Create New Session"):
    new_session_id = str(uuid.uuid4())
    st.session_state["session_id"] = new_session_id
    st.rerun()


    

