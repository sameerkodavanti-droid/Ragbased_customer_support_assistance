# High-Level Design (HLD)
## RAG-Based Customer Support Assistant with LangGraph + HITL

---

## 1. System Overview

This system is an intelligent customer support assistant that combines:
- **RAG** (Retrieval-Augmented Generation) for grounded, accurate answers
- **LangGraph** for structured, maintainable AI workflow orchestration
- **HITL** (Human-in-the-Loop) for escalation of sensitive queries

---

## 2. Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER (CLI)                               │
│                  "How do I reset my password?"                  │
└────────────────────────────┬────────────────────────────────────┘
                             │ User Query
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                     app.py (CLI Runner)                         │
│           Validates env → Loads PDF → Starts Graph              │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   LangGraph Workflow (graph.py)                  │
│                                                                 │
│   START                                                         │
│     │                                                           │
│     ▼                                                           │
│  ┌──────────────────┐                                           │
│  │  process_query   │  ← Logs / preprocesses the query         │
│  └────────┬─────────┘                                           │
│           │                                                     │
│           ▼                                                     │
│  ┌──────────────────┐                                           │
│  │  route_decision  │  ← Checks for escalation keywords        │
│  └────────┬─────────┘                                           │
│           │                                                     │
│     ┌─────┴──────┐                                              │
│     │ Escalated? │                                              │
│     └─────┬──────┘                                              │
│       NO  │  YES                                                │
│       │   │                                                     │
│       ▼   ▼                                                     │
│  ┌────────┐ ┌─────────────────┐                                 │
│  │  RAG   │ │ HITL Escalation │                                 │
│  │ Answer │ │    (human.py)   │                                 │
│  └────┬───┘ └────────┬────────┘                                 │
│       │              │                                          │
│       └──────┬───────┘                                          │
│              ▼                                                  │
│           END (response returned to CLI)                        │
└─────────────────────────────────────────────────────────────────┘
                             │
              ┌──────────────┴─────────────┐
              │                            │
              ▼                            ▼
 ┌────────────────────┐      ┌─────────────────────────┐
 │    RAG Pipeline    │      │   HITL Escalation       │
 │                    │      │                         │
 │  1. Embed Query    │      │  1. Notify user         │
 │  2. Search Chroma  │      │  2. Request operator    │
 │  3. Build Prompt   │      │     input via terminal  │
 │  4. Call LLM       │      │  3. Return response     │
 │  5. Return Answer  │      │  4. Log ticket ID       │
 └────────────────────┘      └─────────────────────────┘
              │
              ▼
 ┌────────────────────┐
 │     ChromaDB       │
 │  (Vector Store)    │
 │                    │
 │  PDF → Chunks →    │
 │  Embeddings →      │
 │  Similarity Search │
 └────────────────────┘
```

---

## 3. Component Summary

| Component | Technology | Purpose |
|-----------|-----------|---------|
| CLI Interface | Python (app.py) | User interaction, orchestration |
| PDF Ingestion | PyPDFLoader + RecursiveCharacterTextSplitter | Load and chunk knowledge base |
| Vector Store | ChromaDB | Store and retrieve embeddings |
| Embeddings | OpenAI / Ollama | Convert text to vectors |
| LLM | OpenAI / Groq / Ollama | Generate natural language answers |
| Workflow Engine | LangGraph | Define and execute the AI pipeline |
| HITL Module | Python (hitl.py) | Human escalation simulation |

---

## 4. Data Flow

```
PDF File → PyPDFLoader → Text Chunks → Embedding Model → ChromaDB
                                                              ↑
User Query → Embedding Model → Similarity Search ────────────┘
                                     ↓
                              Relevant Chunks
                                     ↓
                              LLM Prompt Builder
                                     ↓
                               LLM API Call
                                     ↓
                            Final Answer → CLI
```

---

## 5. Key Design Decisions

**Why ChromaDB?**
- Runs entirely locally — no cloud account needed
- Persists to disk — no re-embedding on every run
- Simple Python API — beginner-friendly
- Fast enough for small-to-medium knowledge bases

**Why LangGraph?**
- Makes workflow logic explicit and visual
- Conditional routing is a first-class feature
- Easy to extend with more nodes (logging, analytics, etc.)
- Industry standard for agentic AI systems

**Why HITL?**
- AI systems should not handle angry/urgent customer cases autonomously
- Prevents brand damage from poorly handled sensitive situations
- Required for enterprise compliance in many industries
- Keeps humans accountable for high-stakes decisions
