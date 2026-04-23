# Technical Documentation
## RAG-Based Customer Support Assistant with LangGraph + HITL

---

## Table of Contents
1. What is RAG?
2. Why LangGraph?
3. Routing Logic
4. Human-in-the-Loop (HITL)
5. ChromaDB & Vector Search
6. LLM Provider Options
7. Setup & Installation
8. Running the Project
9. Example Queries
10. Troubleshooting
11. Future Improvements

---

## 1. What is RAG?

**RAG** stands for **Retrieval-Augmented Generation**.

It solves a fundamental problem with LLMs: they can only know what was in their training data. Your company's internal policies, product manuals, and FAQs were never part of any LLM's training.

### The Problem RAG Solves

WITHOUT RAG:
  User: "What is ACME Corp's refund policy?"
  LLM:  "I don't have information about ACME Corp." (or hallucinates)

WITH RAG:
  User: "What is ACME Corp's refund policy?"
  System: [retrieves relevant chunk from support_manual.pdf]
  LLM:  "ACME Corp offers a 30-day money-back guarantee on all products."

### How RAG Works

INGESTION PHASE (runs once):
  PDF → Load → Split into Chunks → Generate Embeddings → Store in ChromaDB

QUERY PHASE (runs on every question):
  User Query → Embed Query → Search ChromaDB → Get Top-K Chunks
  → Build Prompt with chunks as context → LLM generates answer → Response

### What are Embeddings?

Embeddings are numerical vectors representing text meaning. Similar text produces similar vectors:

  "How to reset password"  → [0.23, -0.14, 0.89, ...]
  "Forgot my login"        → [0.21, -0.12, 0.91, ...]  (very similar!)
  "Refund policy"          → [0.67,  0.34, -0.22, ...] (different)

---

## 2. Why LangGraph?

LangGraph is a framework for building stateful, multi-step AI workflows as explicit graphs.

**Key Benefits:**
- Explicit State Management via TypedDict — no hidden globals
- Conditional Routing built-in (if X → node A, else → node B)
- Extensibility — add new nodes without refactoring
- Production-Ready — used by LinkedIn, Elastic, Replit

---

## 3. Routing Logic

Our routing checks the query against ESCALATION_KEYWORDS:

  User Query → lowercase → check keywords → match? → HITL | no match? → RAG

Escalation Keywords:
  urgent, complaint, unresolved, manager, supervisor, angry, frustrated,
  escalate, terrible, awful, unacceptable, ridiculous, lawsuit, legal,
  demand, refund now, never resolved, still waiting, fed up, furious

Routing Examples:
  "How do I reset my password?" → RAG (no keywords)
  "My issue is urgent!"         → HITL ("urgent" detected)
  "I want to speak to a manager" → HITL ("manager" detected)

To add keywords, edit ESCALATION_KEYWORDS in modules/hitl.py.

For more advanced routing, replace keyword matching with:
- A sentiment analysis model
- An LLM intent classifier
- A fine-tuned classifier on historical tickets

---

## 4. Human-in-the-Loop (HITL)

### What is HITL?

Human-in-the-Loop means the AI pauses and hands control to a human for certain decisions.

### Why HITL Matters

Without HITL: AI gives a generic response to an angry customer.
With HITL: A human agent can apologize sincerely, offer compensation,
           and build customer trust — preserving the relationship.

### In This Project (Simulation)

We simulate HITL with input() in the terminal:
  1. Escalation detected → banner shown to user
  2. Operator sees the customer query
  3. Operator types a response
  4. Response returned with a ticket reference number

### Production HITL Implementation

Replace input() with:
  - Slack webhook alert to on-call agent
  - Zendesk / Freshdesk ticket creation
  - Twilio SMS to support team
  - Poll CRM API for agent response

---

## 5. ChromaDB & Vector Search

ChromaDB is a free, local vector database that:
- Stores text chunks + embeddings on disk
- Enables fast cosine similarity search
- Persists between runs (no re-embedding needed)

On first run: PDF → Embed → Save to chroma_db/ (30 seconds)
Later runs:   Load from chroma_db/ (1 second)

To force re-ingestion after updating your PDF:
  rm -rf chroma_db/
  python app.py

---

## 6. LLM Provider Options

**Option 1: OpenAI (Default)**
  LLM_PROVIDER=openai
  OPENAI_API_KEY=sk-...
  Best quality. ~$0.15/1M tokens with gpt-4o-mini.

**Option 2: Groq (Recommended for Beginners — Free Tier)**
  LLM_PROVIDER=groq
  GROQ_API_KEY=gsk-...
  Sign up free at https://console.groq.com
  Uses llama-3.1-8b-instant by default.
  Note: Still uses OpenAI for embeddings (Groq has no embedding API).

**Option 3: Ollama (100% Free, Fully Local)**
  Install from https://ollama.com/download
  Run: ollama pull llama3.2 && ollama pull nomic-embed-text
  LLM_PROVIDER=ollama
  No API key needed. Works offline after model download.

---

## 7. Setup & Installation

Prerequisites: Python 3.10+, pip

Step 1: Enter the project folder
  cd rag_support_bot

Step 2: Create virtual environment (recommended)
  python -m venv venv
  source venv/bin/activate      # Mac/Linux
  venv\Scripts\activate         # Windows

Step 3: Install dependencies
  pip install -r requirements.txt

Step 4: Configure environment
  cp .env.example .env
  # Edit .env and add your API key

Step 5: Generate sample PDF (or bring your own)
  python generate_sample_pdf.py

---

## 8. Running the Project

  python app.py

First run: ~30 seconds to build ChromaDB
Later runs: ~2-3 seconds startup

---

## 9. Example Queries

RAG Path (automated):
  "How do I reset my password?"
  "What is the refund policy?"
  "What payment methods do you accept?"
  "How do I track my order?"
  "How long does shipping take?"

HITL Path (escalation):
  "My issue is urgent and still unresolved"
  "I want to speak to a manager"
  "I am very angry about this situation"
  "This is completely unacceptable"
  "I need to escalate this immediately"

---

## 10. Troubleshooting

**"OPENAI_API_KEY is not set"**
  → Open .env and add your actual API key
  → Or switch to Groq/Ollama (see Section 6)

**"PDF not found at data/support_manual.pdf"**
  → Run: python generate_sample_pdf.py
  → Or copy your PDF to the data/ folder

**"Connection error" / API timeout**
  → Check your internet connection
  → Verify your API key is valid and has credits

**ChromaDB embedding errors**
  → Delete chroma_db/ folder and re-run: rm -rf chroma_db/

**Ollama "connection refused"**
  → Start Ollama server: ollama serve
  → In a new terminal: python app.py

**Slow first run**
  → Normal! Embedding 7KB PDF takes ~30 seconds
  → Subsequent runs load from disk instantly

---

## 11. Future Improvements

**Short Term (1-2 weeks):**
- Multi-PDF support (load entire docs/ folder)
- Conversation history (multi-turn dialogue memory)
- Better HITL simulation with a simple web UI
- Query logging to SQLite for analytics

**Medium Term (1-2 months):**
- Real Slack/Discord integration for HITL alerts
- Ticket system integration (Zendesk, Freshdesk)
- Confidence scoring — escalate if retrieval score is low
- Intent classification node (billing vs technical vs account)
- Language detection + translation

**Long Term (3-6 months):**
- Web dashboard for operators
- Feedback collection and model fine-tuning
- A/B testing different prompts and models
- Multi-tenant support (different PDFs per client)
- Analytics: resolution rate, escalation rate, satisfaction scores
- Streaming responses for real-time output

**Architecture Upgrades:**
- Replace keyword routing with ML classifier
- Add re-ranking step for better retrieval quality
- Implement query rewriting for better search
- Add self-reflection node (LLM checks its own answer quality)
- GraphRAG for complex multi-document reasoning
