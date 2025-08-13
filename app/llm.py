import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from accelerate import load_checkpoint_and_dispatch
import os


def load_tinyllama_model():
    """
    Load TinyLlama model with memory optimization for Windows
    """
    model_name = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
    
    print("Loading TinyLlama model...")
    
    try:
        # Load tokenizer
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        
        # Set pad token if not present
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
            
        # Load model with memory optimizations
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float32,  # Use float32 instead of float16 for better compatibility
            low_cpu_mem_usage=True,
            device_map="auto" if torch.cuda.is_available() else None,
        )
        
        # If CUDA is available, move to GPU, otherwise keep on CPU
        if torch.cuda.is_available():
            model = model.cuda()
        else:
            model = model.cpu()
            
        print("✅ TinyLlama model loaded successfully!")
        return model, tokenizer
        
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        print("Trying alternative loading method...")
        
        # Alternative loading method with more aggressive memory management
        try:
            # Force CPU loading to avoid memory issues
            model = AutoModelForCausalLM.from_pretrained(
                model_name,
                torch_dtype=torch.float32,
                low_cpu_mem_usage=True,
                device_map=None,  # Force CPU
            )
            
            tokenizer = AutoTokenizer.from_pretrained(model_name)
            if tokenizer.pad_token is None:
                tokenizer.pad_token = tokenizer.eos_token
                
            model = model.cpu()  # Ensure it's on CPU
            print("✅ TinyLlama model loaded successfully (CPU mode)!")
            return model, tokenizer
            
        except Exception as e2:
            print(f"❌ Alternative loading also failed: {e2}")
            raise e2


def generate_response(model, tokenizer, prompt, max_length=512, temperature=0.7, do_sample=True, top_p=0.9, repetition_penalty=1.1):
    """
    Generate response using TinyLlama model
    """
    try:
        # Prepare input
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        
        # Move to same device as model
        device = next(model.parameters()).device
        inputs = {k: v.to(device) for k, v in inputs.items()}
        
        # Generate response
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_length=max_length,
                temperature=temperature,
                do_sample=do_sample,
                top_p=top_p,
                repetition_penalty=repetition_penalty,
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
