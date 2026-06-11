#importing all the libraries for the programme
from contextlib import asynccontextmanager
from fastapi import FastAPI
from sentence_transformers import SentenceTransformer
import numpy as np
import sqlite3
import chromadb
from fastapi import File, UploadFile
import shutil
from fastapi.responses import StreamingResponse
import time
from passlib.context import CryptContext
from pwdlib import PasswordHash
from jose import jwt, JWTError
from fastapi import Header, HTTPException
#Pydantic Model
from models.schemas import chatrequest, userrequest
#pdf utility
from utils_pdf.pdf_utils import read_pdf
#chunk utility
from utils_pdf.chunking import chunk_text
#vector services
from services.vector_services import load_knowledge_base, retrieve_relevant_chunks, get_user_collection
#summary services
from services.summary_services import get_summary, save_summary
#chat services
from services.chat_services import save_message, load_conversation_history, get_recent_message, search_conversation, update_title
#llm services
from services.llm_services import model
from fastapi import Query
from services.memory_vector_service import store_conversation_embeddings, semantic_search_conversation
import uuid

####################################################  




#database function
def setup_database():
    conn = sqlite3.connect("chat_database.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS conversations 
        (id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id text,
        role text,
        message text)
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS users
        (id INTEGER PRIMARY KEY AUTOINCREMENT,
        username text UNIQUE,
        hashed_password text)
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS sessions
        (id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT UNIQUE,
        title TEXT)
    """)
    c.execute("""
    CREATE TABLE IF NOT EXISTS summaries
    (summary_id TEXT PRIMARY KEY,
    summary TEXT)
    """)
    conn.commit()
    conn.close()



#chromaDB client
chroma_client = chromadb.PersistentClient(path = "chroma_db")
collection = chroma_client.get_or_create_collection(name = "brain_ai")


#embedding model
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')


#passlibrary setup
#pwd_context = CryptContext(schemes = ["bcrypt"], deprecated = "auto")
pwd_context = PasswordHash.recommended()


#secret config
secret_key = "secretkey12345"
algorithm = "HS256"


#@asynccontextmanager
#async def lifespan(app: FastAPI):
# load knowledge base on startup
#    print("Loading knowledge base...")
#    load_knowledge_base()
#    print("Knowledge base loaded!")
#    #load database
#    print("Loading database...")
setup_database()
print("Database loaded!")

#fastapi object
app = FastAPI()


#streaming response
def stream_response(text):
    words = text.split()
    for word in words:
        yield word + " "
        time.sleep(0.01)



#create token function
def create_access_tokens(username):
    payload = {"username" : username}
    encoded_jwt = jwt.encode(payload, secret_key, algorithm)
    return encoded_jwt



#token verification function
def verify_token(token : str = Header(...)):
    try:
        token = token.split(" ")[1]
        payload = jwt.decode(token, secret_key, algorithms = [algorithm])

        username = payload.get("username")

        if username is None:
            raise Exception("Invalid Token")
        return username
    except:
        raise HTTPException(status_code=401, detail="Invalid Token")



#session function
def create_session(session_id,first_message):
    conn = sqlite3.connect("chat_database.db")
    c = conn.cursor()
    c.execute("""
        select session_id from sessions where session_id = ?
    """,(session_id,))

    existing = c.fetchone()

    if not existing:
        title = first_message[:30] + "..."
        c.execute("""
            INSERT INTO sessions (session_id,title) VALUES(?,?)
        """,(session_id,title))
        conn.commit()
    conn.close()



@app.get("/")
def home():
    return {"message" : "Welcome to the Brain AI API"}

@app.get("/about")
def about():
    return {"Project" : "Brain AI", "Version" : "1.0.0", "Description" : "An AI Assistant API"}

@app.get("/status")
def status():
    return {"Status" : "Active and Running"}

@app.post("/chat")
def chat(request : chatrequest, token : str = Header(...)):
    try:
        username = verify_token(token)
        context = retrieve_relevant_chunks(request.message,username)
        info = ""
        for chunk in context:
            info += f"Document: {chunk['metadata']}\nContent: {chunk['text']}\n\n"
        create_session(request.session_id, request.message)
        # Save the user's question to the database BEFORE loading history
        save_message("Human", request.message, request.session_id)
        #conversation history
        prompt = load_conversation_history(request.session_id)
        if len(prompt) > 3000:
            generate_summary(request.session_id, prompt)
        summary = get_summary(request.session_id)
        recent = get_recent_message(request.session_id)
        prompt_engineering = f"""
        You are an AI customer support assistant.
        Answer only using the information below.
        Relevant company information:
        {info}
        Conversation Summary:
        {summary}
        Recent Messages:
        {recent}
        User question:
        {request.message}
        If you don't find the answer just say "I can't find the answer" or answer based on your general knowledge.
        """
        result = model.invoke([{"role" : "user", "content" : prompt_engineering}]).content
        save_message("AI", result, request.session_id)
        sources = []
        for chunk in context:
            sources.append(
                {
                    "source" : chunk["metadata"],
                    "content" : chunk["text"],
                    "similarity" : chunk["similarity"]
                }
            )
        return {"response" : result, "sources" : sources}
    except Exception as e:
        return {"error" : str(e)}



@app.post("/history/{session_id}")
def get_history(session_id : str):
    try:
        conn = sqlite3.connect("chat_database.db")
        c = conn.cursor()
        c.execute("""
        SELECT role,message FROM conversations WHERE session_id = ? ORDER BY id ASC
        """,(session_id,))
        result = c.fetchall()

        conn.close()

        history= []

        for role,message in result:
            history.append(
                {
                    "role" : role,
                    "message" : message
                }
            )
        return history
    except Exception as e:
        return {"error" : str(e)}




@app.post("/upload")
def upload_file(file : UploadFile = File(...),token : str = Header(...)):
    try:
        username = verify_token(token)
        filepath = os.path.join("knowledge_base", file.filename)
        with open(filepath, "wb") as f:
            shutil.copyfileobj(file.file,f)
        
        if file.filename.endswith(".pdf"):
            content = read_pdf(filepath)
        
        elif file.filename.endswith(".txt"):
            with open(filepath, "r", encoding = "utf-8") as f:
                content = f.read()
        else:
            return {"error" : "Unsupported file type"}

        chunks = chunk_text(content)

        user_collection = get_user_collection(username)
        current_count = user_collection.count()

        for idx, chunk in enumerate(chunks):
            embedding = embedding_model.encode(chunk).tolist()
            user_collection.add(
                documents = [chunk],
                embeddings = [embedding],
                metadatas = [{"source" : file.filename, "type" : "document"}],
                ids = [str(current_count + idx)]
            )
        
        return {"message" : f"{file.filename} file uploaded successfully",
                "count" : len(chunks)
                }

    except Exception as e:
        return {"error" : str(e)}


@app.post("/stream_chat")
def chat_stream(request : chatrequest, token : str = Header(...)):
    try: 
        username = verify_token(token)
        save_message(
            "User",
            request.message,
            request.session_id
        )

        history = load_conversation_history(request.session_id)

        retrieved_chunks = retrieve_relevant_chunks(request.message, username)

        context = ""
        for chunk in retrieved_chunks:
            context += f"""
            source : {chunk['metadata']},
            content : {chunk['text']},
            """
        
        prompt = f"""
        You are an AI customer support assistant.
        Answer the user's question using only the information provided below.

        Relevant Company Information:
        {context}

        Conversation history:
        {history}

        User question:
        {request.message}

        Instruction:
        Give the answer from the relevant documents.
        If you don't have the answer try to give the answer from your knowledge and if you are not able to find the answer just reply "I don't know the answer".
        """

        response = model.invoke([{"role" : "user", "content" : prompt}]).content
        save_message(
            "AI",
            response,
            request.session_id
        )

        return StreamingResponse(
            stream_response(response),
            media_type = "text/event-stream"
        )
    except Exception as e:
        return {"error" : str(e)}



@app.post("/register")
def register(user : userrequest):
    try:
        password_bytes = user.password.encode('utf-8')[:72]
        safe_password = password_bytes.decode('utf-8', 'ignore')
        hashed_password = pwd_context.hash(safe_password)
        conn = sqlite3.connect("chat_database.db")
        c = conn.cursor()
        c.execute("""
        INSERT INTO users (username, hashed_password)
        VALUES (?, ?)
        """, (user.username, hashed_password))

        conn.commit()
        conn.close()
        return {"message" : "User registered successfully"}
    except Exception as e:
        return {"error" : str(e)}



@app.post("/login")
def login(user : userrequest):
    try:
        conn = sqlite3.connect("chat_database.db")
        c = conn.cursor()
        c.execute("""
        select hashed_password from users where username = ?
        """,(user.username,))

        result = c.fetchone()

        conn.close()

        if result is not None:
            password = result[0]
            print("User found, Checking Password Now...")
            password_bytes = user.password.encode('utf-8')[:72]
            safe_password = password_bytes.decode('utf-8', 'ignore')
            valid_password = pwd_context.verify(safe_password, password)
            if valid_password:
                token = create_access_tokens(user.username)
                return {"access_token" : token,"token_type" : "bearer"}
            else:
                return {"error" : "Invalid Password"}
        else:
            return {"error" : "User Not Found."}
        
    except Exception as e:
        return {"error" : str(e)}



@app.get("/sessions")
def get_sessions():
    conn = sqlite3.connect("chat_database.db")
    c = conn.cursor()
    c.execute("""
    select session_id, title from sessions order by session_id asc
    """)
    result = c.fetchall()
    conn.close()

    sessions = []

    for session_id, title in result:
        sessions.append(
            {
                "session_id" : session_id,
                "title" : title
            }
        )

    return sessions



@app.delete("/delete_session/{session_id}")
def delete_session(session_id : str):
    conn = sqlite3.connect("chat_database.db")
    c = conn.cursor()
    c.execute("""
    DELETE FROM conversations WHERE session_id = ?
    """,(session_id,))
    c.execute("""
    DELETE FROM sessions WHERE session_id = ?
    """,(session_id,))
    conn.commit()
    conn.close()

    return {"message" : "Session Deleted successfully"}



#get summary on session id
@app.get("/get_summary/{session_id}")
def get_summary(session_id : str):
    try:
        summary = get_summary(session_id)
        return {"summary" : summary,
                "session_id" : session_id}
    except Exception as e:
        return {"error" : str(e)}



#manually trigger summary point
@app.post("/generate_summary/{session_id}")
def generate_summary(session_id : str):
    try:
        history = load_conversation_history(session_id)
        summary = generate_summary(session_id, history)
        return {"summary" : summary}
    except Exception as e:
        return {"error" : str(e)}



#search history
@app.get("/search")
def search(query : str = Query(..., description = "Query to search in the conversation history")):
    try:
        rows = search_conversation(query)

        results = []

        for session_id, role, message in rows:
            results.append(
                {
                    "session_id" : session_id,
                    "role" : role,
                    "message" : message
                }
            )
        return results
    except Exception as e:
        return {"error" : str(e)}


@app.get("/semantic_search")
def semantic_search(query : str = Query(..., description = "Query to search in the conversation history")):
    try:
        rows = semantic_search_conversation(query)

        results = []

        for session_id, role, message in rows:
            results.append(
                {
                    "session_id" : session_id,
                    "role" : role,
                    "message" : message
                }
            )
        return results
    except Exception as e:
        return {"error" : str(e)}




@app.get("/documents")
def get_documents():
    files = []

    for filename in os.listdir("knowledge_base"):
        files.append(filename)
    return {"files" : files}




@app.post("/new_session")
def new_session():
    try:
        session_id = str(uuid.uuid4())
        conn = sqlite3.connect("chat_database.db")
        c = conn.cursor()
        c.execute("""
        INSERT INTO sessions (session_id, title)
        VALUES (?, ?)
        """,(session_id, "New Chat"))
        conn.commit()
        conn.close()
        return {
            "session_id" : session_id,
            "title" : "New Chat"
        }
    except Exception as e:
        return {"error" : str(e)}


@app.put("/update_title")
def update_title(session_id: str, title: str):
    try:
        update_title(session_id, title)
        return {"message": "Title updated successfully"}
    except Exception as e:
        return {"error": str(e)}




if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)





