import os
from utils_pdf.pdf_utils import read_pdf
from utils_pdf.chunking import chunk_text

#load_knowledge_base
def load_knowledge_base():
    collection.delete(where = {"type" : "document"})
    document_id = 0

    #read all files
    for filename in os.listdir("knowledge_base"):
        filepath = os.path.join("knowledge_base", filename)
        if filename.endswith(".pdf"):
            text = read_pdf(filepath)
        elif filename.endswith(".txt"):
            with open(filepath, "r", encoding = "utf-8") as file:
                text = file.read()
        else:
            print("Skipping unsupported file format:", filename)
            continue
        chunks = chunk_text(text)
        for chunk in chunks:
            embedding = embedding_model.encode(chunk).tolist()
            collection.add(
                documents = [chunk],
                embeddings = [embedding],
                metadatas = [{"type" : "document", "source" : filename}],
                ids = [str(document_id)]
            )
            document_id += 1




#retrieval function
def retrieve_relevant_chunks(user_question,username,top_k = 3):
    question_embedding = embedding_model.encode(user_question).tolist()
    user_collection = get_user_collection(username)
    results = user_collection.query(
        query_embeddings = [question_embedding],
        n_results = top_k,
        include = ["documents", "metadatas", "distances"]
    )
    
    retrieved_chunks = []

    for i in range(len(results["documents"][0])):
        retrieved_chunks.append({
            "text" : results["documents"][0][i],
            "metadata" : results["metadatas"][0][i]["source"],
            "similarity" : 1 - results["distances"][0][i]
        })
    return retrieved_chunks 



#different user collection name
def get_user_collection(username):
    collection_name = f"user_docs_{username}"
    return chroma_client.get_or_create_collection(name = collection_name)