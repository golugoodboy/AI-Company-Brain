import sqlite3
from services.memory_vector_service import (
    store_conversation_embeddings,
    semantic_search_conversation
)



#save message function
def save_message(role, message, session_id):
    conn = sqlite3.connect("chat_database.db")
    c = conn.cursor()
    c.execute("""
        INSERT INTO conversations (session_id, role, message)
        VALUES (?, ?, ?)
    """, (session_id, role, message))
    conn.commit()
    conn.close()

    store_conversation_embeddings(session_id, role, message)




#load conversation history
def load_conversation_history(session_id):
    conn = sqlite3.connect("chat_database.db")
    c = conn.cursor()
    c.execute("""
        SELECT role, message FROM conversations WHERE session_id = ? ORDER BY id ASC
    """, (session_id,))

    rows = c.fetchall()
    conn.close()

    memory = []
    for role, message in rows:
        memory.append(f"{role} : {message}")
    
    return "\n".join(memory)


#create recent message loader
def get_recent_message(session_id, limit = 20):
    conn = sqlite3.connect("chat_database.db")
    c = conn.cursor()
    c.execute("""
        SELECT role,message from conversations
        WHERE session_id = ? ORDER BY id DESC LIMIT ?
    """, (session_id, limit))
    rows = c.fetchall()
    conn.close()

    memory = []
    for role, message in rows:
        memory.append(f"{role}:{message}")
    return "\n".join(memory)


#search conversation 
def search_conversation(query):
    conn = sqlite3.connect("chat_database.db")
    c = conn.cursor()
    c.execute("""
        SELECT session_id,role,message from conversations
        WHERE message LIKE ? ORDER BY id DESC LIMIT 10
    """, (f"%{query}%",))
    rows = c.fetchall()
    conn.close()

    return rows



#rename chat function
def update_title(session_id: str, title: str):
    conn = sqlite3.connect("chat_database.db")
    c = conn.cursor()
    c.execute("""
        UPDATE sessions SET title = ? WHERE session_id = ?
    """, (title, session_id))
    conn.commit()
    conn.close()

    return {
        "message": "Title updated successfully"
    }





