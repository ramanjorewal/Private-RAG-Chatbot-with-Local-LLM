# Private RAG Chatbot

A private chatbot that answers questions by retrieving information from local documents and searching the live web. The application uses a lightweight TinyLlama model for local inference.

## Model Information

**Previous Model**: Gemma 3n (4B parameters) - Required significant RAM
**Current Model**: TinyLlama-1.1B-Chat-v1.0 (1.1B parameters) - Lightweight and efficient

### Why TinyLlama?

- **Smaller Size**: Only 1.1B parameters vs 4B for Gemma 3n
- **Lower Memory Usage**: Requires significantly less RAM
- **Faster Inference**: Quicker response times
- **Local Processing**: All data stays on your device

## Features

1. **Local Document RAG**: Ingests and queries local text documents
2. **Web Search Integration**: Searches the web when local documents don't have answers
3. **Private Operation**: All processing happens locally on your device
4. **Cloud Logging**: Conversation logs stored securely in AWS (optional)
5. **Modern UI**: PyQt6-based user interface
6. **System Notifications**: Desktop notifications when answers are ready

## Quick Start

### Simple Two-Step Process

```bash
# Step 1: Start the backend (in one terminal)
python main.py

# Step 2: Start the UI (in another terminal)
python ui.py
```

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up your `.env` file with required API keys (optional):
   ```
   GOOGLE_API_KEY=your_google_api_key
   GOOGLE_CSE_ID=your_google_cse_id
   HF_TOKEN=your_huggingface_token
   AWS_REGION=us-east-1
   DYNAMODB_TABLE=chat_logs
   ```

## Usage

### Testing the Model

Test if the model loads correctly:
```bash
python test_model.py
```

### Running the Application

#### Simple Method (Recommended)

```bash
# Terminal 1: Start backend
python run_backend.py
# or
python backend_server.py

# Terminal 2: Start frontend
python run_frontend.py
# or
python ui.py
```

#### Alternative: All-in-One Startup

```bash
# Start both backend and frontend
python start_app.py both

# Or just start backend
python start_app.py backend

# Or just start frontend
python start_app.py frontend

# Test the system

python start_app.py test
```

### Testing DynamoDB Logging

To test if DynamoDB logging is working correctly:

```bash
# Test DynamoDB connection
python test_dynamodb.py

# Test the complete logging flow
python test_logging.py
```

## Troubleshooting DynamoDB Logging

If your chat questions are not being logged to DynamoDB, follow these steps:

1. **Verify AWS Credentials**
   - Make sure your `.env` file contains valid AWS credentials:
     ```
     AWS_ACCESS_KEY_ID=your_access_key
     AWS_SECRET_ACCESS_KEY=your_secret_key
     AWS_REGION=your_region (e.g., us-east-1)
     DYNAMODB_TABLE=chat_logs
     ```

2. **Check DynamoDB Table**
   - Ensure the `chat_logs` table exists in your AWS account
   - Verify the table has the correct primary key structure:
     - Partition key: `user_id` (String)
     - Sort key: `session_id` (String)

3. **Check Backend Logs**
   - Look for logging messages in the backend console output
   - You should see messages like:
     ```
     Logging interaction to DynamoDB table 'chat_logs'
     Session ID: session_YYYYMMDD_anonymous
     Question: Your question text
     ```

4. **Verify Permissions**
   - Ensure your AWS user has permissions to write to DynamoDB
   - Required permissions: `dynamodb:PutItem`

5. **Common Issues**
   - **Session ID Generation**: The application now uses a consistent session ID format: `session_YYYYMMDD_username`
   - **Region Mismatch**: Make sure the AWS region in your `.env` file matches the region where your DynamoDB table is created
   - **Credentials Not Loaded**: If you update the `.env` file while the application is running, you'll need to restart both the backend and frontend
   - **Network Issues**: Ensure your network allows connections to AWS services

## File Structure

```
private_rag_chatbot/
├── app/                    # Core application modules
│   ├── llm.py             # TinyLlama model loading and generation
│   ├── rag.py             # RAG implementation for local documents
│   ├── web_search.py      # Web search functionality
│   ├── cloud.py           # AWS cloud logging
│   ├── user.py            # User management
│   └── notifications.py   # System notifications
├── docs/                  # Local documents for RAG
├── ui/                    # UI components and styles
├── main.py                # Core RAG functionality (backend)
├── ui.py                  # Simple PyQt6 UI (frontend)
├── run_backend.py         # Backend server startup (alternative)
├── run_frontend.py        # Frontend UI startup (alternative)
├── start_app.py           # All-in-one startup script (alternative)
├── test_model.py          # Model testing script
└── SETUP_WEB_SEARCH.md    # Web search configuration guide
```

## Configuration

### Web Search Setup

For questions outside your local documents, configure web search:

1. Follow the guide in `SETUP_WEB_SEARCH.md`
2. Set up Google Custom Search API
3. Add credentials to your `.env` file

### Local Documents

Add your documents to the `docs/` folder:
- Supported formats: `.txt` files
- Documents are automatically processed and indexed
- Vector embeddings are cached for faster retrieval

## Troubleshooting

### Common Issues

1. **Model Loading Slow**: First run downloads the model (~2GB)
2. **Memory Issues**: Ensure you have at least 4GB RAM available
3. **Backend Connection**: Make sure backend is running before starting frontend
4. **Web Search Errors**: Check your Google API configuration

### Performance Tips

- Documents are processed in chunks for efficiency
- Model is cached after first load
- Vector embeddings are stored locally
- Web search is used as fallback only

## Development

### Adding New Features

1. Backend: Modify `app/` modules
2. Frontend: Update `ui.py`
3. API: Add endpoints to `run_backend.py`

### Testing

```bash
# Test model functionality
python test_model.py

# Test RAG system
python main.py

# Test API endpoints
python start_app.py test
```

## License

This project is licensed under the MIT License.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

---

**Note**: This is a private RAG chatbot designed for local document processing with optional web search capabilities. All data processing happens on your device for maximum privacy.

