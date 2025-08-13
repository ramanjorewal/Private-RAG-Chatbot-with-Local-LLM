import os
import glob
from langchain_community.document_loaders import TextLoader


def build_simple_vector_store(docs_dir: str):
    """
    Build a simple document store without heavy embeddings
    """
    print("📝 Creating simple document store...")
    
    documents = load_documents_simple(docs_dir)
    if not documents:
        print("⚠️  No documents found in docs directory")
        return None
        
    # Create a simple document store
    class SimpleDocumentStore:
        def __init__(self, docs):
            self.documents = docs
            
        def similarity_search(self, query, k=4):
            # Simple keyword matching
            query_lower = query.lower()
            results = []
            
            for doc in self.documents:
                content_lower = doc.page_content.lower()
                # Simple relevance scoring
                score = sum(1 for word in query_lower.split() if word in content_lower)
                if score > 0:
                    results.append((doc, score))
            
            # Sort by score and return top k
            results.sort(key=lambda x: x[1], reverse=True)
            return [doc for doc, score in results[:k]]
    
    store = SimpleDocumentStore(documents)
    print(f"✅ Simple document store created with {len(documents)} documents")
    return store


def load_documents_simple(docs_dir: str):
    """
    Load documents from the docs directory
    """
    documents = []
    
    # Get all text files in docs directory
    text_files = glob.glob(os.path.join(docs_dir, "*.txt"))
    
    for file_path in text_files:
        try:
            loader = TextLoader(file_path)
            docs = loader.load()
            documents.extend(docs)
            print(f"📄 Loaded: {os.path.basename(file_path)}")
        except Exception as e:
            print(f"⚠️  Failed to load {file_path}: {e}")
    
    return documents


def get_simple_retriever(index):
    """
    Get simple retriever from document store
    """
    if index is None:
        print("⚠️  No document store available")
        return None
        
    # Create a simple retriever wrapper
    class SimpleRetriever:
        def __init__(self, store):
            self.store = store
            
        def get_relevant_documents(self, query):
            if hasattr(self.store, 'similarity_search'):
                return self.store.similarity_search(query, k=4)
            else:
                # Fallback to returning all documents
                return self.store.documents[:4] if hasattr(self.store, 'documents') else []
    
    return SimpleRetriever(index)


if __name__ == "__main__":
    # Test the simple document store creation
    print("Testing simple document store creation...")
    index = build_simple_vector_store("./docs")
    if index:
        print("✅ Simple document store test successful!")
    else:
        print("❌ Simple document store test failed!")
