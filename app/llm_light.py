import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import gc
import os


def load_lightweight_model():
    """
    Load a very lightweight model that works on systems with limited memory
    """
    # Use a smaller model that's more Windows-friendly
    model_name = "microsoft/DialoGPT-small"  # Only 117M parameters
    
    print("Loading lightweight model (DialoGPT-small)...")
    
    try:
        # Clear memory first
        gc.collect()
        torch.cuda.empty_cache() if torch.cuda.is_available() else None
        
        # Load tokenizer
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
            
        # Load model with minimal memory usage
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float32,
            low_cpu_mem_usage=True,
            device_map=None,  # Force CPU
        )
        
        # Ensure model is on CPU
        model = model.cpu()
        
        print("✅ Lightweight model loaded successfully!")
        return model, tokenizer
        
    except Exception as e:
        print(f"❌ Error loading lightweight model: {e}")
        raise e


def generate_lightweight_response(model, tokenizer, prompt, max_length=256, temperature=0.7):
    """
    Generate response using lightweight model
    """
    try:
        # Prepare input
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=256)
        
        # Generate response
        with torch.no_grad():
            outputs = model.generate(
                inputs.input_ids,
                max_length=max_length,
                temperature=temperature,
                do_sample=True,
                top_p=0.9,
                repetition_penalty=1.1,
                pad_token_id=tokenizer.pad_token_id,
                eos_token_id=tokenizer.eos_token_id,
            )
        
        # Decode response
        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Remove the input prompt from the response
        response = response[len(prompt):].strip()
        
        return response
        
    except Exception as e:
        print(f"Error generating response: {e}")
        return f"Sorry, I encountered an error while generating a response: {str(e)}"


# Fallback function that doesn't use any model
def generate_simple_response(prompt):
    """
    Generate a simple response without using a model
    """
    prompt_lower = prompt.lower()
    
    # Simple keyword-based responses
    if "hello" in prompt_lower or "hi" in prompt_lower:
        return "Hello! I'm your RAG chatbot. I can help you with questions about your local documents and web search."
    
    elif "how are you" in prompt_lower:
        return "I'm doing well, thank you for asking! I'm ready to help you with your questions."
    
    elif "what can you do" in prompt_lower or "help" in prompt_lower:
        return "I can answer questions about your local documents and search the web for additional information. Just ask me anything!"
    
    elif "thank" in prompt_lower:
        return "You're welcome! I'm happy to help."
    
    else:
        return "I understand your question. Let me search for information about this topic."
