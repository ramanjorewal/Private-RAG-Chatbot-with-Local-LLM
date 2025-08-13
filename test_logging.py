#!/usr/bin/env python3
"""
Test script to verify DynamoDB logging functionality
"""

import os
import sys
import requests
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Verify AWS credentials are set
aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
aws_region = os.getenv("AWS_REGION")
dynamodb_table = os.getenv("DYNAMODB_TABLE")

print("AWS Configuration Check:")
print(f"AWS_ACCESS_KEY_ID: {'✅ Set' if aws_access_key else '❌ Not set'}")
print(f"AWS_SECRET_ACCESS_KEY: {'✅ Set' if aws_secret_key else '❌ Not set'}")
print(f"AWS_REGION: {aws_region if aws_region else '❌ Not set'}")
print(f"DYNAMODB_TABLE: {dynamodb_table if dynamodb_table else '❌ Not set'}")
print("\n")

# Check if backend is running
print("Checking if backend is running...")
try:
    response = requests.get("http://localhost:5000/health", timeout=5)
    if response.status_code == 200:
        print("✅ Backend is running")
        backend_status = response.json()
        print(f"Model loaded: {backend_status.get('model_loaded', False)}")
        print(f"Retriever loaded: {backend_status.get('retriever_loaded', False)}")
    else:
        print(f"❌ Backend returned status code {response.status_code}")
        sys.exit(1)
except requests.exceptions.ConnectionError:
    print("❌ Cannot connect to backend. Please start the backend server first.")
    print("   Run: python backend_server.py")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error checking backend: {e}")
    sys.exit(1)

print("\n")

# Send a test question to the backend
print("Sending test question to backend...")
try:
    test_question = "What is a black hole?"
    print(f"Question: {test_question}")
    
    response = requests.post(
        "http://localhost:5000/ask",
        json={"question": test_question},
        timeout=30
    )
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Received response from backend")
        print(f"Answer: {data.get('answer', '')[:100]}..." if len(data.get('answer', '')) > 100 else f"Answer: {data.get('answer', '')}")
        print(f"Sources: {data.get('sources', [])}")
        print("\nThe question and answer should now be logged to DynamoDB.")
        print("Check your AWS DynamoDB console to verify the entry was created.")
    else:
        print(f"❌ Backend returned status code {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ Error sending test question: {e}")

print("\n")
print("Test complete. If you don't see the new entry in DynamoDB, check:")
print("1. AWS credentials are correct")
print("2. DynamoDB table exists and is accessible")
print("3. Backend logs for any errors")