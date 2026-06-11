import sqlite3
from .llm_services import model


#get summary function
def get_summary(session_id):
    conn = sqlite3.connect("chat_database.db")
    c = conn.cursor()
    c.execute("""
    SELECT summary_id from summaries where summary_id = ?
    """, (session_id,))
    existing = c.fetchone()
    conn.close()

    if existing:
        return existing[0]
    return None


#save summary function
def save_summary(session_id, summary):
    conn = sqlite3.connect("chat_database.db")
    c = conn.cursor()
    c.execute("""
    INSERT OR REPLACE INTO summaries (summary_id, summary) VALUES(?, ?)
    """, (session_id, summary))
    conn.commit()
    conn.close()


#summarizer function
def generate_summary(session_id,full_history):
   prompt = f""" 
   You are an AI conversation summarizer. 
   Your task is to create a concise, informative summary of the following conversation.
   Keep the summary neutral and objective, capturing all key topics discussed.

   Conversation History:
   {full_history}

   Please provide a concise summary of this conversation.
   """
   
   response = model.invoke([
     {"role" : "user", "content" : prompt}
   ])

   

   summary = response.content
   save_summary(session_id, summary)
   return summary


    




    

    