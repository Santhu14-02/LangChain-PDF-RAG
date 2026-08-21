\# 📚 LangChain PDF RAG



A local Retrieval-Augmented Generation (RAG) application that allows users to upload PDF documents and ask questions about their content.



The application uses \*\*LangChain\*\* for the RAG pipeline, \*\*Qdrant\*\* for vector similarity search, \*\*Ollama\*\* for local embeddings and LLM inference, and \*\*Streamlit\*\* for the interactive chat interface.



\---



\## 🚀 Features



\- 📄 Upload and process PDF documents

\- ✂️ Split documents into searchable chunks

\- 🧠 Generate semantic embeddings using Ollama

\- 🔎 Retrieve the top 5 relevant chunks for each query

\- 🗄️ Store and search embeddings using Qdrant

\- 🦙 Generate answers using Llama 3.2 through Ollama

\- 💬 ChatGPT-style conversational interface

\- 🕘 Persistent chat history using SQLite

\- 📚 Maintain multiple PDF conversations

\- 🗑️ Delete individual conversations

\- 🔍 View retrieved chunks used for answer generation

\- 🚫 Reduce hallucinations by answering from retrieved document context

\- 💻 Fully local LLM and embedding inference



\---



\## 🏗️ Architecture



```text

&#x20;                   ┌─────────────────┐

&#x20;                   │    PDF Upload   │

&#x20;                   └────────┬────────┘

&#x20;                            │

&#x20;                            ▼

&#x20;                   ┌─────────────────┐

&#x20;                   │ Document Loader │

&#x20;                   └────────┬────────┘

&#x20;                            │

&#x20;                            ▼

&#x20;                   ┌─────────────────┐

&#x20;                   │ Text Chunking   │

&#x20;                   └────────┬────────┘

&#x20;                            │

&#x20;                            ▼

&#x20;                   ┌─────────────────┐

&#x20;                   │    Embeddings   │

&#x20;                   │ nomic-embed-text│

&#x20;                   └────────┬────────┘

&#x20;                            │

&#x20;                            ▼

&#x20;                   ┌─────────────────┐

&#x20;                   │ Qdrant Vector DB│

&#x20;                   └────────┬────────┘

&#x20;                            │

&#x20;             User Question │

&#x20;                            ▼

&#x20;                   ┌─────────────────┐

&#x20;                   │ Semantic Search │

&#x20;                   │   Top 5 Chunks  │

&#x20;                   └────────┬────────┘

&#x20;                            │

&#x20;                            ▼

&#x20;                   ┌─────────────────┐

&#x20;                   │   Llama 3.2     │

&#x20;                   │     Ollama      │

&#x20;                   └────────┬────────┘

&#x20;                            │

&#x20;                            ▼

&#x20;                   ┌─────────────────┐

&#x20;                   │ Generated Answer│

&#x20;                   └─────────────────┘

