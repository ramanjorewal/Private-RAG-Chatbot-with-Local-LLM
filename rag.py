from langchain_community.document_loaders import TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
import os


def build_vector_store(doc_dir="./docs"):
    docs = []
    for fname in os.listdir(doc_dir):
        if fname.endswith(".txt"):
            loader = TextLoader(os.path.join(doc_dir, fname))
            docs.extend(loader.load())
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents(docs)
    embed = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    return FAISS.from_documents(chunks, embed)


def get_retriever(index, top_k=5):
    return index.as_retriever(search_type="similarity", top_k=top_k)


def process_documents(doc_dir="./docs"):
    """Process documents and return vector store"""
    return build_vector_store(doc_dir)


def search_documents(query, retriever, top_k=5):
    """Search documents using the retriever"""
    docs = retriever.get_relevant_documents(query)
    return docs


if __name__ == "__main__":
    # Test RAG functionality
    print("Building vector store...")
    index = build_vector_store()
    retriever = get_retriever(index)
    
    test_query = "What is the main topic?"
    docs = search_documents(test_query, retriever)
    print(f"Found {len(docs)} relevant documents for query: {test_query}")
    for i, doc in enumerate(docs):
        print(f"Document {i+1}: {doc.page_content[:100]}...")
