# RAG Support Bot
### Customer Support Assistant using RAG + LangGraph + HITL

A complete AI-powered customer support assistant that uses **Retrieval-Augmented Generation (RAG)** to answer questions from a PDF manual, with **LangGraph** for workflow orchestration and **Human-in-the-Loop (HITL)** escalation for sensitive queries.

---

# 📌 Project Overview

Traditional chatbots often provide generic or hallucinated answers.

This project solves that by:

*   ✅ Reading a PDF support manual
*   ✅ Splitting text into chunks
*   ✅ Creating embeddings
*   ✅ Storing them in ChromaDB
*   ✅ Retrieving relevant content
*   ✅ Generating contextual answers using an LLM
*   ✅ Escalating urgent issues to human support

---

# 🚀 Features

*   📄 PDF Knowledge Base Support
*   🔍 Vector Search using ChromaDB
*   🧠 Retrieval-Augmented Generation
*   🔁 LangGraph State Workflow
*   🚨 Human Escalation Logic
*   💬 CLI Interface
*   🤖 Supports OpenAI / Groq / Ollama

---

# 📁 Project Structure

```bash
rag_support_bot/
├── app.py
├── generate_sample_pdf.py
├── requirements.txt
├── .env.example
├── .gitignore
│
├── data/
│   └── support_manual.pdf
│
├── modules/
│   ├── ingest.py
│   ├── retriever.py
│   ├── graph.py
│   └── hitl.py
│
└── docs/
    ├── HLD.md
    ├── LLD.md
    └── Technical_Documentation.md
```

---

# ⚙️ Installation

1.  **Clone Repository**

    ```bash
    git clone <your-repo-link>
    cd rag_support_bot
    ```

2.  **Create Virtual Environment**

    *   **Windows**
        ```bash
        python -m venv venv
        venv\Scriptsctivate
        ```
    *   **Mac/Linux**
        ```bash
        python3 -m venv venv
        source venv/bin/activate
        ```

3.  **Install Dependencies**

    ```bash
    pip install -r requirements.txt
    ```

---

# 🔐 Environment Setup

Create a `.env` file in the root directory.

*   **OpenAI Example**
    ```text
    LLM_PROVIDER=openai
    OPENAI_API_KEY=your_key_here
    ```

*   **Groq Example**
    ```text
    LLM_PROVIDER=groq
    GROQ_API_KEY=your_key_here
    ```

*   **Ollama Example**
    ```text
    LLM_PROVIDER=ollama
    ```

---

# ▶️ Run Project

```bash
python app.py
```

---

# 🧠 How It Works

1.  **Step 1: Load PDF**
    The system loads: `data/support_manual.pdf`
2.  **Step 2: Split into Chunks**
    Text is divided into smaller sections.
3.  **Step 3: Create Embeddings**
    Chunks are converted into vectors.
4.  **Step 4: Store in ChromaDB**
    Embeddings are saved locally.
5.  **Step 5: Ask Questions**
    User enters question in terminal.
6.  **Step 6: Retrieve + Answer**
    Relevant chunks are retrieved and sent to LLM.

---

# 🔄 LangGraph Workflow

```mermaid
graph TD
    START --> process_query
    process_query --> route_decision
    route_decision -- RAG --> rag_answer
    route_decision -- HITL --> hitl_escalation
    rag_answer --> END
    hitl_escalation --> END
```

Alternatively, a simpler representation:

```text
START
  ↓
process_query
  ↓
route_decision
  ↓
  ├── rag_answer
  └── hitl_escalation
  ↓
END
```

---

# 🚨 Escalation Logic (HITL)

If the query contains words like:

*   `urgent`
*   `complaint`
*   `unresolved`
*   `angry`
*   `manager`
*   `escalate`

Then the system routes to human support.

---

# 💬 Example Queries

*   **Normal Queries**
    *   How do I reset my password?
    *   What is refund policy?
    *   How can I track my order?
    *   What are support timings?
*   **Escalation Queries**
    *   My issue is unresolved
    *   I need manager support
    *   This is urgent
    *   I am angry with service

---

# 📦 Module Breakdown

*   **`app.py`**
    *   Main CLI application.
    *   **Responsibilities:**
        *   Load environment variables
        *   Build vector database
        *   Start LangGraph
        *   Accept user queries
*   **`generate_sample_pdf.py`**
    *   Creates sample support manual PDF for testing.
*   **`modules/ingest.py`**
    *   **Handles:**
        *   PDF loading
        *   Chunking
        *   Embeddings
        *   ChromaDB storage
*   **`modules/retriever.py`**
    *   **Handles:**
        *   Similarity search
        *   Prompt creation
        *   LLM answer generation
*   **`modules/graph.py`**
    *   **Handles:**
        *   LangGraph nodes
        *   State transitions
        *   Routing logic
*   **`modules/hitl.py`**
    *   **Handles:**
        *   Escalation detection
        *   Human response flow

---

# 📚 Supported LLM Providers

| Provider | Type       |
| :------- | :--------- |
| OpenAI   | Cloud      |
| Groq     | Fast Cloud |
| Ollama   | Local Free |

---

# 📊 Why This Project Matters

This project demonstrates:

*   ✅ RAG Architecture
*   ✅ Vector Databases
*   ✅ Prompt Engineering
*   ✅ Workflow Automation
*   ✅ Human Oversight in AI
*   ✅ Real-world Customer Support Use Case

---

# 🧪 Testing

*   **Functional Tests**
    *   Reset password
    *   Refund policy
    *   Shipping time
*   **Escalation Tests**
    *   Need manager
    *   Urgent unresolved complaint
    *   Very angry customer

---

# 🛠 Troubleshooting

*   **API Key Error**
    *   Check `.env`
*   **PDF Missing**
    *   Ensure file exists: `data/support_manual.pdf`
*   **ChromaDB Issue**
    *   Delete DB and rerun:
        ```bash
        rm -rf chroma_db
        python app.py
        ```
*   **Ollama Not Running**
    *   ```bash
        ollama serve
        ```

---

# 📈 Future Improvements

*   Streamlit Web UI
*   Multi-document support
*   Chat memory
*   Ticketing system integration
*   Slack alerts
*   Analytics dashboard
*   Multilingual support

---

# 🏗 Architecture Summary

```mermaid
graph TD
    User --> CLI_App
    CLI_App --> LangGraph_Workflow
    LangGraph_Workflow --> Retriever_Escalation_Router
    Retriever_Escalation_Router --> LLM_Response
```

Alternatively, a simpler representation:

```text
User
  ↓
CLI App
  ↓
LangGraph Workflow
  ↓
Retriever / Escalation Router
  ↓
LLM Response
```

---

# 👨‍💻 Internship Evaluation Coverage

| Criteria              | Status |
| :-------------------- | :----- |
| HLD                   | ✅     |
| LLD                   | ✅     |
| Documentation         | ✅     |
| RAG Concepts          | ✅     |
| LangGraph             | ✅     |
| HITL                  | ✅     |

---

# 🏁 Conclusion

This project combines modern AI techniques with structured workflows to create a scalable support assistant that is smarter than traditional chatbots. It retrieves answers from real documents and knows when a human should step in.

Author: k sameer