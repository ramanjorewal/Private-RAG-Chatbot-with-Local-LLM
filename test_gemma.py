from app.llm import load_tinyllama_model, generate_response
import traceback
import time
import os
from dotenv import load_dotenv

load_dotenv()

try:
    print("⏳ Loading TinyLlama model...")
    start = time.time()
    
    # Load the model and tokenizer
    model, tokenizer = load_tinyllama_model()
    
    print(f"✅ TinyLlama model loaded successfully! (Loaded in {time.time()-start:.1f}s)")

    # Example question
    prompt = "Explain black holes in simple terms."

    print("⏳ Running inference...")
    response = generate_response(model, tokenizer, prompt)
    print("✅ Inference complete!")
    print("Response:", response)
    
except Exception as e:
    print("❌ An error occurred:")
    traceback.print_exc()
