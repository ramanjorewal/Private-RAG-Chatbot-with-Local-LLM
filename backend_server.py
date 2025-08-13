from flask import Flask, request, jsonify
import threading
import time

app = Flask(__name__)

# Global variables to store the initialized components
model = None
tokenizer = None
retriever = None
index = None
generate_response = None  # Add this global variable

def initialize_components():
    """Initialize the model and retriever"""
    global model, tokenizer, retriever, index, generate_response  # Add generate_response to global
    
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
        from app.llm import load_tinyllama_model, generate_response as tinyllama_response
        model, tokenizer = load_tinyllama_model()
        generate_response = tinyllama_response  # Assign to global
        print("✅ Using TinyLlama model")
    except Exception as e:
        print(f"⚠️  TinyLlama failed to load: {e}")
        print("🔄 Trying lightweight model...")
        try:
            from app.llm_light import load_lightweight_model, generate_lightweight_response
            model, tokenizer = load_lightweight_model()
            generate_response = generate_lightweight_response  # Assign to global
            print("✅ Using lightweight model")
        except Exception as e2:
            print(f"⚠️  Lightweight model also failed: {e2}")
            print("🔄 Using simple response mode (no AI model)")
            model, tokenizer = None, None
            from app.llm_light import generate_simple_response
            generate_response = generate_simple_response  # Assign to global

    print("✅ All components initialized successfully!")

def get_answer(question: str):
    """Get answer using the loaded components"""
    from app.web_search import web_search
    from app.cloud import log_interaction
    from app.user import get_current_user
    import config
    
    user = get_current_user()
    
    # Check if retriever is available
    if retriever is None:
        print("⚠️  No document retriever available, using web search only")
        # Use web search for all questions when no local documents are available
        print(f"Searching web for: {question}")
        web = web_search(question)
        
        if web:
            # Format web results for better response generation
            snippet_str = "\n".join(
                [f"{i+1}. {t} - {s}" for i, (t, u, s) in enumerate(web)]
            )
            fallback_prompt = (
                f"Based on these web search results, provide a direct and accurate answer to the question.\n\n"
                f"Web search results:\n{snippet_str}\n\n"
                f"Question: {question}\n\n"
                f"Answer:"
            )
            
            if model and tokenizer:
                response = generate_response(model, tokenizer, fallback_prompt, max_length=512, temperature=0.7)
            else:
                # Simple fallback response using web results
                if web:
                    response = f"Based on web search results:\n\n{web[0][2]}\n\nSource: {web[0][1]}"
                else:
                    response = f"I couldn't find specific information about '{question}' in my knowledge base or through web search."
                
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
                response = f"I don't have access to local documents and couldn't find web results for '{question}'. Please try asking a different question."
                
            log_interaction(user, question, response, [])
            return response, []
    
    # Normal flow with retriever available
    docs = retriever.get_relevant_documents(question)
    
    # Check if we have relevant local documents
    if docs:
        # Get the best matching document
        best_doc = docs[0]
        source = best_doc.metadata.get("source") if best_doc else None
        
        # Check if the document content is actually relevant to the question
        # This is a simple heuristic - we'll use web search if the question seems to be about
        # something that wouldn't be in our local docs (like current events, specific people, etc.)
        
        # Keywords that suggest the question is about current events or specific entities
        current_event_keywords = [
            'ceo', 'president', 'who is', 'current', 'latest', 'recent', 'today', 'now',
            'google', 'microsoft', 'apple', 'amazon', 'facebook', 'meta', 'twitter',
            'python', 'javascript', 'java', 'programming', 'language'
        ]
        
        # Check if question contains current event keywords
        question_lower = question.lower()
        has_current_keywords = any(keyword in question_lower for keyword in current_event_keywords)
        
        # If question seems to be about current events or specific entities, prefer web search
        if has_current_keywords:
            print(f"Question seems to be about current events/specific entities, using web search: {question}")
            web = web_search(question)
            
            if web:
                # Format web results for better response generation
                snippet_str = "\n".join(
                    [f"{i+1}. {t} - {s}" for i, (t, u, s) in enumerate(web)]
                )
                fallback_prompt = (
                    f"Based on these web search results, provide a direct and accurate answer to the question.\n\n"
                    f"Web search results:\n{snippet_str}\n\n"
                    f"Question: {question}\n\n"
                    f"Answer:"
                )
                
                if model and tokenizer:
                    response = generate_response(model, tokenizer, fallback_prompt, max_length=512, temperature=0.7)
                else:
                    response = f"Based on web search results:\n\n{web[0][2]}\n\nSource: {web[0][1]}"
                
                sources = [u for _, u, _ in web]
                log_interaction(user, question, response, sources)
                return response, sources
        
        # If no current event keywords, use local document if it seems relevant
        doc_content = best_doc.page_content.lower()
        question_words = set(question_lower.split())
        doc_words = set(doc_content.split())
        
        # Simple relevance check - if question words appear in document
        common_words = question_words.intersection(doc_words)
        relevance_score = len(common_words) / max(len(question_words), 1)
        
        if relevance_score >= 0.3:  # At least 30% of question words should match
            response = f"{best_doc.page_content}\n\n(From {source})"
            log_interaction(user, question, response, source)
            return response, [source]
        else:
            print(f"Local document relevance too low ({relevance_score:.2f}), using web search")
    
    # Use web search for questions outside local docs or with low relevance
    print(f"Searching web for: {question}")
    web = web_search(question)
    
    if web:
        # Format web results for better response generation
        snippet_str = "\n".join(
            [f"{i+1}. {t} - {s}" for i, (t, u, s) in enumerate(web)]
        )
        fallback_prompt = (
            f"Based on these web search results, provide a direct and accurate answer to the question.\n\n"
            f"Web search results:\n{snippet_str}\n\n"
            f"Question: {question}\n\n"
            f"Answer:"
        )
        
        # Generate response using available model
        if model and tokenizer:
            response = generate_response(model, tokenizer, fallback_prompt, max_length=512, temperature=0.7)
        else:
            # Simple fallback response using web results
            if web:
                response = f"Based on web search results:\n\n{web[0][2]}\n\nSource: {web[0][1]}"
            else:
                response = f"I couldn't find specific information about '{question}' in my knowledge base."
            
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
            response = f"I don't have specific information about '{question}' in my local documents. Please ask questions related to the documents in my knowledge base."
            
        log_interaction(user, question, response, [])
        return response, []

@app.route('/test', methods=['GET'])
def test_endpoint():
    """Simple test endpoint"""
    return jsonify({
        "status": "ok",
        "message": "Backend is running",
        "model_loaded": model is not None,
        "retriever_loaded": retriever is not None,
        "generate_response_loaded": generate_response is not None
    })

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "model_loaded": model is not None,
        "retriever_loaded": retriever is not None,
        "generate_response_loaded": generate_response is not None,
        "all_ready": model is not None and retriever is not None and generate_response is not None
    })

@app.route('/ask', methods=['POST'])
def ask_question():
    """Ask a question and get an answer"""
    # Check if components are still loading
    if model is None and retriever is None and generate_response is None:
        return jsonify({
            "error": "System is still initializing. Please wait a moment and try again."
        }), 503
    
    try:
        data = request.get_json()
        question = data.get('question', '')
        
        if not question:
            return jsonify({"error": "Question is required"}), 400
        
        # Get answer using the main function
        answer, sources = get_answer(question)
        
        return jsonify({
            "question": question,
            "answer": answer,
            "sources": sources
        })
        
    except Exception as e:
        return jsonify({
            "error": f"Error processing question: {str(e)}"
        }), 500

if __name__ == '__main__':
    # Start initialization in a separate thread
    init_thread = threading.Thread(target=initialize_components)
    init_thread.start()
    
    print("🚀 Starting RAG Chatbot Backend...")
    print("📡 API will be available at: http://localhost:5000")
    print("🔍 Health check: http://localhost:5000/health")
    print("❓ Ask questions: POST http://localhost:5000/ask")
    
    # Run the Flask app
    app.run(host='0.0.0.0', port=5000, debug=False)
