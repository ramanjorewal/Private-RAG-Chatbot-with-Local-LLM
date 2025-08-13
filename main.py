from app.web_search import web_search
from app.cloud import log_interaction
from app.user import get_current_user
import config

# Initialize components sequentially to avoid memory issues
print("Initializing RAG components...")

# Step 1: Try lightweight document store first
try:
    from app.rag_light import build_simple_vector_store, get_simple_retriever
    print("🔄 Loading lightweight document store...")
    index = build_simple_vector_store("./docs")
    retriever = get_simple_retriever(index)
    print("✅ Lightweight document store loaded")
except Exception as e:
    print(f"⚠️  Lightweight document store failed: {e}")
    print("🔄 Trying standard RAG...")
    try:
        from app.rag import build_vector_store, get_retriever
        index = build_vector_store("./docs")
        retriever = get_retriever(index)
        print("✅ Standard RAG loaded")
    except Exception as e2:
        print(f"⚠️  Standard RAG also failed: {e2}")
        index = None
        retriever = None
        print("🔄 Using web search only mode")

# Step 2: Load language model
print("🔄 Loading language model...")
try:
    from app.llm import load_tinyllama_model, generate_response
    model, tokenizer = load_tinyllama_model()
    print("✅ Using TinyLlama model")
except Exception as e:
    print(f"⚠️  TinyLlama failed to load: {e}")
    print("🔄 Trying lightweight model...")
    try:
        from app.llm_light import load_lightweight_model, generate_lightweight_response
        model, tokenizer = load_lightweight_model()
        generate_response = generate_lightweight_response
        print("✅ Using lightweight model")
    except Exception as e2:
        print(f"⚠️  Lightweight model also failed: {e2}")
        print("🔄 Using simple response mode (no AI model)")
        model, tokenizer = None, None
        from app.llm_light import generate_simple_response
        generate_response = generate_simple_response

print("✅ All components initialized successfully!")


def get_answer(question: str):
    user = get_current_user()
    
    # Check if retriever is available
    if retriever is None:
        print("⚠️  No document retriever available, using web search only")
        # Use web search for all questions when no local documents are available
        print(f"Searching web for: {question}")
        web = web_search(question)
        
        if web:
            snippet_str = "\n".join(
                [f"{i+1}. {t} – {u}" for i, (t, u, _) in enumerate(web)]
            )
            fallback_prompt = (
                f"Use these web results to answer the question. Web results:\n{snippet_str}\n\nQuestion: {question}\n\nPlease provide a comprehensive answer based on the web search results."
            )
            
            if model and tokenizer:
                response = generate_response(model, tokenizer, fallback_prompt, max_length=512, temperature=0.7)
            else:
                response = generate_response(fallback_prompt)
                
            sources = [u for _, u, _ in web]
            log_interaction(user, question, response, sources)
            return response, sources
        else:
            if model and tokenizer:
                response = generate_response(
                    model, tokenizer, 
                    f"I don't have access to local documents and couldn't find web results for '{question}'. "
                    f"Please try asking a different question or check your internet connection.",
                    max_length=512, temperature=0.7
                )
            else:
                response = generate_response(f"I don't have access to local documents and couldn't find web results for '{question}'. Please try asking a different question.")
                
            log_interaction(user, question, response, [])
            return response, []
    
    # Normal flow with retriever available
    docs = retriever.get_relevant_documents(question)
    context = "\n".join([doc.page_content for doc in docs])
    source = docs[0].metadata.get("source") if docs else None
    score = 1.0 if docs else 0.0
    
    if docs and score >= getattr(config, "RAG_CONFIDENCE_THRESHOLD", 0.7):
        response = f"{docs[0].page_content}\n\n(From {source})"
        log_interaction(user, question, response, source)
        return response, [source]
    else:
        # For questions outside local docs, use web search
        print(f"Searching web for: {question}")
        web = web_search(question)
        
        if web:
            snippet_str = "\n".join(
                [f"{i+1}. {t} – {u}" for i, (t, u, _) in enumerate(web)]
            )
            fallback_prompt = (
                f"Use these web results to answer the question. Web results:\n{snippet_str}\n\nQuestion: {question}\n\nPlease provide a comprehensive answer based on the web search results."
            )
            
            # Generate response using available model
            if model and tokenizer:
                response = generate_response(model, tokenizer, fallback_prompt, max_length=512, temperature=0.7)
            else:
                response = generate_response(fallback_prompt)
                
            sources = [u for _, u, _ in web]
            log_interaction(user, question, response, sources)
            return response, sources
        else:
            # If web search fails, provide a helpful response
            if model and tokenizer:
                response = generate_response(
                    model, tokenizer, 
                    f"I don't have specific information about '{question}' in my local documents. "
                    f"Please ask questions related to the documents in my knowledge base, or try rephrasing your question.",
                    max_length=512, temperature=0.7
                )
            else:
                response = generate_response(f"I don't have specific information about '{question}' in my local documents. Please ask questions related to the documents in my knowledge base.")
                
            log_interaction(user, question, response, [])
            return response, []


if __name__ == "__main__":
    print("🚀 RAG Chatbot Backend is running...")
    print("📝 Ask questions about your local documents or general topics")
    print("🌐 Web search is available for Wikipedia and StackOverflow content")
    print("⏹️  Press Ctrl+C to stop the backend")
    
    try:
        # Keep the backend running
        while True:
            # This keeps the process alive for the UI to connect
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Backend stopped by user")
