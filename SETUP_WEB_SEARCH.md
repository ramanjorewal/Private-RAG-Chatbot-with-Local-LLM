# Web Search Setup Guide

To enable web search functionality in your RAG chatbot, follow these steps:

## 🚀 Quick Start (No API Keys Required)

**Good news!** Your chatbot now has a Wikipedia API fallback that works without any API keys. It will automatically use Wikipedia for questions outside your local documents.

## 🔧 Advanced Setup (Optional)

For better search results including StackOverflow, you can optionally configure Google Custom Search API:

### 1. Get Google Custom Search API Key

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the "Custom Search API" service
4. Go to "Credentials" and create an API key
5. Copy the API key

### 2. Create Google Custom Search Engine

1. Go to [Google Programmable Search Engine](https://programmablesearchengine.google.com/)
2. Click "Create a search engine"
3. Enter any website (e.g., `https://www.google.com`)
4. Give your search engine a name
5. Click "Create"
6. Go to "Setup" and copy your Search Engine ID (cx)

### 3. Configure Environment Variables

Create a `.env` file in your project root with:

```
GOOGLE_API_KEY=your_actual_api_key_here
GOOGLE_CSE_ID=your_actual_search_engine_id_here
```

## 🔍 How It Works

1. **Local Documents First**: Questions about your local documents get answered from your knowledge base
2. **Wikipedia Fallback**: Questions not in your docs automatically search Wikipedia
3. **Google Search (Optional)**: If configured, also searches StackOverflow for technical questions

## ✅ Current Status

- ✅ Local RAG with documents works perfectly
- ✅ Wikipedia API fallback (no API key required)
- ⚠️ Google Custom Search (optional, requires API setup)
- ✅ Accurate answers for questions outside local docs

## 🧪 Test Web Search

After configuration, test with:

```bash
python -c "from app.web_search import web_search; results = web_search('What is Python programming?'); print(results)"
```

## 🎯 What You Can Ask

**Local Documents**: Questions about content in your `docs/` folder
**Wikipedia**: General knowledge questions like:
- "Who is the CEO of Google?"
- "What is Python programming?"
- "What are black holes?"
- "What is Wikipedia?"

## 🔧 Troubleshooting

- If you get "API key not configured" messages, that's normal - it will use Wikipedia instead
- If web search returns irrelevant results, your Custom Search Engine might be too restrictive
- For broader search, you can modify the search engine settings to search the entire web
