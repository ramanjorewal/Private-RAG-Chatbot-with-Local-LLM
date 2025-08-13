from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.retrievers import ContextualCompressionRetriever
from langchain.retrievers.document_compressors import LLMChainExtractor
import os
import glob


def build_vector_store(docs_dir: str):
    """
    Build vector store from documents with fallback for network issues
    """
    try:
        # Try to load embeddings with network fallback
        embed = load_embeddings_with_fallback()
        
        # Load and process documents
        documents = load_documents(docs_dir)
        
        if not documents:
            print("⚠️  No documents found in docs directory")
            return None
            
        # Split documents
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        splits = text_splitter.split_documents(documents)
        
        # Create vector store
        vectorstore = FAISS.from_documents(splits, embed)
        print(f"✅ Vector store created with {len(splits)} chunks")
        return vectorstore
        
    except Exception as e:
        print(f"❌ Error building vector store: {e}")
        print("🔄 Using simple text-based fallback...")
        return create_simple_fallback_store(docs_dir)


def load_embeddings_with_fallback():
    """
    Load embeddings with multiple fallback options
    """
    try:
        # Try the standard embedding model
        print("Loading embeddings...")
        embed = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        print("✅ Embeddings loaded successfully!")
        return embed
        
    except Exception as e:
        print(f"⚠️  Standard embeddings failed: {e}")
        
        try:
            # Try with local cache only
            print("🔄 Trying with local cache...")
            embed = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True},
                cache_folder="./hf_cache"
            )
            print("✅ Embeddings loaded from cache!")
            return embed
            
        except Exception as e2:
            print(f"⚠️  Cache loading also failed: {e2}")
            print("🔄 Using simple text matching (no embeddings)")
            return None


def create_simple_fallback_store(docs_dir: str):
    """
    Create a simple text-based fallback when embeddings fail
    """
    print("📝 Creating simple text-based document store...")
    
    documents = load_documents(docs_dir)
    if not documents:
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


def load_documents(docs_dir: str):
    """
    Load documents from the docs directory
    """
    from langchain_community.document_loaders import TextLoader
    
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


def get_retriever(index):
    """
    Get retriever from vector store
    """
    if index is None:
        print("⚠️  No vector store available")
        return None
        
    try:
        # Try to create a standard retriever
        retriever = index.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 4}
        )
        return retriever
        
    except Exception as e:
        print(f"⚠️  Standard retriever failed: {e}")
        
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
    # Test the vector store creation
    print("Testing vector store creation...")
    index = build_vector_store("./docs")
    if index:
        print("✅ Vector store test successful!")
    else:
        print("❌ Vector store test failed!")
