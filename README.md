# HR / IT Helpdesk Agent

An AI helpdesk agent that answers HR and IT policy questions using RAG, checks employee leave balance using a tool, creates IT tickets, blocks sensitive queries with guardrails, and supports voice input and voice output.

## Features
- RAG over HR and IT policy documents using TF-IDF retrieval
- Answers with source citation for every policy response
- Leave balance tool for employee IDs like E101, E102, E103
- IT ticket creation tool
- Guardrails for salary, password, OTP and personal information queries
- Voice interface using browser Speech Recognition and Speech Synthesis
- Streamlit chat interface with conversation history

## Architecture
User Question -> Guardrails -> Agent Router
- Leave balance question -> Employee Database Tool
- Ticket / laptop issue -> IT Ticket Tool
- Policy question -> RAG Retriever -> Policy Document -> Answer with Source

In production, the employee database tool can be connected to PostgreSQL through an MCP server, and TF-IDF can be replaced with embeddings and a vector database.

## Tech Stack
Python, Streamlit, Scikit-learn, TF-IDF, Cosine Similarity

## How to Run
```bash
pip install -r requirements.txt
streamlit run app.py
