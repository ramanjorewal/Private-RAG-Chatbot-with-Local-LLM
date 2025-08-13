from app.rag import build_vector_store, get_retriever
from app.llm import load_tinyllama_model, generate_response
from app.web_search import web_search
from app.cloud import log_interaction
from app.user import get_current_user
import config

index = build_vector_store("./docs")
retriever = get_retriever(index)
model, tokenizer = load_tinyllama_model()


def get_answer(question: str):
    user = get_current_user()
    docs = retriever.get_relevant_documents(question)
    context = "\n".join([doc.page_content for doc in docs])
    source = docs[0].metadata.get("source") if docs else None
    score = 1.0 if docs else 0.0
    
    if docs and score >= getattr(config, "RAG_CONFIDENCE_THRESHOLD", 0.7):
        response = f"{docs[0].page_content}\n\n(From {source})"
        log_interaction(user, question, response, source)
        return response, [source]
    else:
        web = web_search(question)
        snippet_str = "\n".join(
            [f"{i+1}. {t} – {u}" for i, (t, u, _) in enumerate(web)]
        )
        fallback_prompt = (
            f"Use these web results to answer the question. Web results:\n{snippet_str}\n\nQuestion: {question}\n\nPlease provide a comprehensive answer based on the web search results."
        )
        
        # Generate response using TinyLlama
        response = generate_response(model, tokenizer, fallback_prompt, max_length=512, temperature=0.7)
        sources = [u for _, u, _ in web]
        log_interaction(user, question, response, sources)
        return response, sources
