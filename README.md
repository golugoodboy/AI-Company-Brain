# 🤖 AI Company Brain

AI Company Brain is an intelligent AI-powered knowledge assistant that allows users to upload company documents, build a searchable knowledge base, and interact with the information through a ChatGPT-style interface.

The application combines Retrieval-Augmented Generation (RAG), semantic search, conversation memory, authentication, and document management to provide accurate and context-aware responses.

---

## 🚀 Features

### 📄 Document Knowledge Base

* Upload PDF and TXT documents
* Automatically extract and process document content
* Build a searchable knowledge repository

### 🔍 Retrieval-Augmented Generation (RAG)

* Retrieve relevant document chunks using vector embeddings
* Provide answers grounded in uploaded company knowledge
* Reduce hallucinations by supplying relevant context to the LLM

### 💬 ChatGPT-Style Interface

* Modern Streamlit-based chat interface
* Session-based conversations
* Persistent conversation history

### 🧠 Conversation Memory

* Store chat history in SQLite
* Retrieve previous messages
* Generate conversation summaries
* Long-term and short-term memory architecture

### 🔎 Semantic Conversation Search

* Search past conversations using embeddings
* Find relevant discussions even when exact keywords are not used

### 🔐 Authentication

* User registration and login
* JWT-based authentication
* Protected API endpoints

### 📚 Knowledge Base Management

* Upload new documents
* View available documents
* Organize company knowledge

### 📂 Session Management

* Create new chats
* Rename conversations
* Delete conversations
* View historical chat sessions

### 📖 Source Citations

* Display document sources used to generate responses
* Improve transparency and trust

### ⚡ Streaming Responses

* Stream AI responses in real time
* Improved user experience similar to ChatGPT

---

## 🏗️ Architecture

```text
User
 │
 ▼
Streamlit Frontend
 │
 ▼
FastAPI Backend
 │
 ├── Authentication (JWT)
 │
 ├── Conversation Memory (SQLite)
 │
 ├── Semantic Search (ChromaDB)
 │
 ├── Document Processing
 │
 ├── RAG Pipeline
 │
 └── LLM Integration
```

---

## 🛠️ Tech Stack

### Backend

* FastAPI
* Python
* SQLite
* ChromaDB
* LangChain

### Frontend

* Streamlit

### AI & Machine Learning

* Hugging Face Models
* Sentence Transformers
* Embeddings
* Retrieval-Augmented Generation (RAG)

### Authentication

* JWT
* Passlib
* Bcrypt

---

## 📂 Project Structure

```text
AI-Company-Brain/
│
├── app/
├── frontend/
├── services/
├── models/
├── knowledge_base/
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### Clone Repository

```bash
git clone https://github.com/golugoodboy/AI-Company-Brain.git
cd AI-Company-Brain
```

### Create Virtual Environment

```bash
python -m venv venv
```

Activate:

```bash
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Start Backend

```bash
uvicorn app.main:app --reload
```

### Start Frontend

```bash
streamlit run frontend/app.py
```

---

## 🔮 Future Improvements

* Multi-user document isolation
* Role-based access control
* Cloud database integration
* Real-time token streaming
* Analytics dashboard
* LangGraph agent workflows
* Voice-based interactions
* Production deployment on cloud infrastructure

---

## 📈 Learning Outcomes

This project demonstrates practical experience with:

* FastAPI development
* Streamlit applications
* Retrieval-Augmented Generation (RAG)
* Vector databases
* Semantic search
* JWT authentication
* Session management
* AI application architecture
* Full-stack AI engineering

---

## 👨‍💻 Author

Golu

GitHub: https://github.com/golugoodboy
