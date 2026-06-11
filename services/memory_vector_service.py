import chromadb
from sentence_transformers import SentenceTransformer
import uuid


#chroma client
chroma_client = chromadb.PersistentClient(path = "chroma_db")

#conversation vector 
conversation_collection = (chroma_client.get_or_create_collection(name = "conversations"))

#embeddings model
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

#store conversation embeddings function
def store_conversation_embeddings(session_id,role,message):
    embeddings = embedding_model.encode(message).tolist()
    conversation_collection.add(
        documents = [message],
        embeddings = [embeddings],
        metadata = [{"session_id" : session_id, "role" : role}],
        ids = [str(uuid.uuid4())]
    )


#semantic search conversation function
def semantic_search_conversation(query, top = 3):
    """
    Search conversation history using semantic similarity.
    """
    query_embedding = embedding_model.encode(query).tolist()
    results = conversation_collection.query(
        query_embeddings = [query_embedding],
        n_results = top
    )

    result = []

    documents = result["documents"][0]
    metadatas = result["metadatas"][0]

    for document, metadata in zip(documents, metadatas):
        result.append({"document": document, "metadata": metadata})

    return result
    



