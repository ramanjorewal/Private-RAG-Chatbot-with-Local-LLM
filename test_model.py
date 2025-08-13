from app.llm import load_tinyllama_model, generate_response
import time


def test_model_loading():
    """Test if the TinyLlama model loads correctly"""
    print("Testing TinyLlama model loading...")
    
    try:
        start_time = time.time()
        model, tokenizer = load_tinyllama_model()
        load_time = time.time() - start_time
        
        print(f"✅ Model loaded successfully in {load_time:.2f} seconds")
        print(f"Model type: {type(model)}")
        print(f"Tokenizer type: {type(tokenizer)}")
        
        return model, tokenizer
    except Exception as e:
        print(f"❌ Model loading failed: {e}")
        return None, None


def test_generation(model, tokenizer):
    """Test text generation with the loaded model"""
    print("\nTesting text generation...")
    
    test_prompts = [
        "Hello, how are you?",
        "What is artificial intelligence?",
        "Explain machine learning in simple terms."
    ]
    
    for i, prompt in enumerate(test_prompts, 1):
        print(f"\nTest {i}: {prompt}")
        
        try:
            start_time = time.time()
            response = generate_response(
                model, tokenizer, prompt, 
                max_length=256, temperature=0.7
            )
            gen_time = time.time() - start_time
            
            print(f"✅ Generated response in {gen_time:.2f} seconds:")
            print(f"Response: {response}")
            
        except Exception as e:
            print(f"❌ Generation failed: {e}")


def test_memory_usage():
    """Test memory usage of the model"""
    print("\nTesting memory usage...")
    
    try:
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        print(f"Initial memory usage: {initial_memory:.2f} MB")
        
        model, tokenizer = load_tinyllama_model()
        
        after_load_memory = process.memory_info().rss / 1024 / 1024  # MB
        print(f"Memory after model load: {after_load_memory:.2f} MB")
        print(f"Memory increase: {after_load_memory - initial_memory:.2f} MB")
        
        return model, tokenizer
        
    except ImportError:
        print("psutil not available, skipping memory test")
        return load_tinyllama_model()


def main():
    """Run all tests"""
    print("🧪 Starting TinyLlama Model Tests\n")
    
    # Test 1: Model Loading
    model, tokenizer = test_model_loading()
    
    if model is None or tokenizer is None:
        print("❌ Model loading failed, stopping tests")
        return
    
    # Test 2: Memory Usage
    model, tokenizer = test_memory_usage()
    
    # Test 3: Text Generation
    test_generation(model, tokenizer)
    
    print("\n✅ All tests completed!")


if __name__ == "__main__":
    main()
