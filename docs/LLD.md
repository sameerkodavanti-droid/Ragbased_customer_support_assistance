# Low-Level Design (LLD)
## RAG-Based Customer Support Assistant with LangGraph + HITL

---

## 1. Module Structure

```
rag_support_bot/
│
├── app.py                  ← Entry point, CLI loop, orchestration
├── generate_sample_pdf.py  ← Helper: generates sample PDF for testing
├── requirements.txt        ← Python dependencies
├── .env.example            ← Template for environment variables
│
├── data/
│   └── support_manual.pdf  ← Knowledge base (replace with your own PDF)
│
├── modules/
│   ├── __init__.py         ← Makes 'modules' a Python package
│   ├── ingest.py           ← PDF loading, chunking, embedding, ChromaDB
│   ├── retriever.py        ← Similarity search + LLM answer generation
│   ├── graph.py            ← LangGraph nodes, edges, state machine
│   └── hitl.py             ← Human-in-the-loop escalation logic
│
└── docs/
    ├── HLD.md              ← High-level architecture overview
    ├── LLD.md              ← This file: detailed module/function design
    └── Technical_Documentation.md ← Concept explanations
```

---

## 2. State Schema

The LangGraph pipeline uses a shared `TypedDict` state:

```python
class SupportState(TypedDict):
    query: str        # User's raw input — NEVER modified after init
    response: str     # Final answer — set by rag_answer or hitl_escalation node
    escalated: bool   # Routing flag — set by route_decision node
```

**State lifecycle:**
```
Initial:  {"query": "...", "response": "", "escalated": False}
After route_decision: {"query": "...", "response": "", "escalated": True/False}
After rag/hitl node:  {"query": "...", "response": "Full answer...", "escalated": True/False}
```

---

## 3. Module: `ingest.py`

### Functions

#### `get_embeddings() → Embeddings`
- Reads `LLM_PROVIDER` from environment
- Returns appropriate embedding model:
  - `openai` / `groq` → `OpenAIEmbeddings(model="text-embedding-3-small")`
  - `ollama` → `OllamaEmbeddings(model=OLLAMA_EMBED_MODEL)`
- **Note:** Groq does not offer an embedding API, so OpenAI embeddings are used

#### `ingest_pdf(pdf_path, persist_dir) → Chroma`
- **Input:** path to PDF file, path for ChromaDB storage
- **Output:** Ready-to-use `Chroma` vectorstore
- **Steps:**
  1. Check if ChromaDB already exists → load and return (skip re-embedding)
  2. `PyPDFLoader(pdf_path).load()` → list of `Document` objects
  3. `RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)` → chunks
  4. `Chroma.from_documents(chunks, embeddings, persist_directory=...)` → save
  5. Return the `Chroma` object

**Chunking parameters:**
```
chunk_size    = 500   characters per chunk
chunk_overlap = 100   characters shared between adjacent chunks
separators    = ["\n\n", "\n", ".", " ", ""]  (tries these in order)
```

---

## 4. Module: `retriever.py`

### Functions

#### `get_llm() → BaseChatModel`
- Reads `LLM_PROVIDER` from environment
- Returns:
  - `openai` → `ChatOpenAI(model="gpt-4o-mini", temperature=0)`
  - `groq`   → `ChatGroq(model="llama-3.1-8b-instant", temperature=0)`
  - `ollama` → `ChatOllama(model="llama3.2", temperature=0)`
- `temperature=0` ensures deterministic, factual responses

#### `retrieve_relevant_chunks(query, vectorstore, k=3) → list[Document]`
- Calls `vectorstore.similarity_search(query, k=k)`
- ChromaDB embeds the query and finds the k nearest chunks by cosine similarity
- Returns a list of `Document` objects with `.page_content` and `.metadata`

#### `generate_answer(query, vectorstore) → str`
- Calls `retrieve_relevant_chunks(query, vectorstore, k=3)`
- Builds a prompt with injected context chunks
- Calls `get_llm().invoke(prompt)`
- Returns the `.content` string from the LLM response

**Prompt template:**
```
You are a helpful customer support assistant.
Use ONLY the information provided in the context below...

--- CONTEXT START ---
[Chunk 1 | Page N]: ...chunk text...
[Chunk 2 | Page N]: ...chunk text...
[Chunk 3 | Page N]: ...chunk text...
--- CONTEXT END ---

User Question: {query}
```

---

## 5. Module: `graph.py`

### State: `SupportState` (TypedDict)
See Section 2 above.

### Nodes

| Node Name | Function | Returns |
|-----------|----------|---------|
| `process_query` | `process_query_node(state)` | `{}` (no changes) |
| `route_decision` | `route_decision_node(state)` | `{"escalated": bool}` |
| `rag_answer` | `rag_answer_node(state, vectorstore)` | `{"response": str}` |
| `hitl_escalation` | `hitl_escalation_node(state)` | `{"response": str}` |

### Edges

```
process_query → route_decision (always)
route_decision → (conditional) → rag_answer OR hitl_escalation
rag_answer → END
hitl_escalation → END
```

### Conditional Router: `route_to_next(state) → str`
- Returns `"hitl_escalation"` if `state["escalated"] == True`
- Returns `"rag_answer"` if `state["escalated"] == False`

### `build_graph(vectorstore) → CompiledGraph`
- Creates `StateGraph(SupportState)`
- Adds all 4 nodes
- Injects `vectorstore` into `rag_answer_node` via lambda closure
- Adds edges
- Calls `.compile()` and returns the compiled graph

---

## 6. Module: `hitl.py`

### Constants

```python
ESCALATION_KEYWORDS = [
    "urgent", "complaint", "unresolved", "manager", "supervisor",
    "angry", "frustrated", "escalate", "terrible", "awful",
    "unacceptable", "ridiculous", "lawsuit", "legal", "demand",
    "refund now", "never resolved", "still waiting", "fed up", "furious"
]
```

### Functions

#### `should_escalate(query: str) → bool`
- Converts query to lowercase
- Checks if any `ESCALATION_KEYWORDS` appears in the query string
- Returns `True` on first match, `False` if no match

#### `handle_escalation(query: str) → str`
- Prints escalation banner to terminal
- Collects human operator response via `input()`
- If no input given, uses a default professional response
- Generates a fake ticket ID: `abs(hash(query)) % 100000`
- Returns formatted response string

---

## 7. Configuration: Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_PROVIDER` | `openai` | Which LLM backend to use |
| `OPENAI_API_KEY` | — | OpenAI API key |
| `OPENAI_MODEL` | `gpt-4o-mini` | OpenAI model name |
| `GROQ_API_KEY` | — | Groq API key |
| `GROQ_MODEL` | `llama-3.1-8b-instant` | Groq model name |
| `OLLAMA_MODEL` | `llama3.2` | Ollama chat model |
| `OLLAMA_EMBED_MODEL` | `nomic-embed-text` | Ollama embedding model |

---

## 8. Error Handling Strategy

| Scenario | Handling |
|----------|----------|
| Missing API key | `check_env()` exits with clear error message |
| PDF not found | `main()` exits with path hint |
| ChromaDB exists | `ingest_pdf()` skips re-ingestion, loads existing |
| No relevant chunks | `generate_answer()` returns "I don't have that info" |
| HITL empty input | Default professional escalation response used |
| LLM API error | Try/except in `main()` prints error + troubleshooting tip |
| KeyboardInterrupt | Graceful exit with "Goodbye!" message |
