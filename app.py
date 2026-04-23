"""
app.py - Main CLI Runner for RAG-Based Customer Support Assistant
=================================================================
This is the entry point of the application.
It handles:
  1. Ingesting the PDF knowledge base (first run)
  2. Running the CLI chat loop
  3. Passing user queries through the LangGraph workflow
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ── Import our custom modules ──────────────────────────────────────────────────
from modules.ingest import ingest_pdf
from modules.graph import build_graph

# ── ANSI color codes for terminal styling ──────────────────────────────────────
GREEN  = "\033[92m"
CYAN   = "\033[96m"
YELLOW = "\033[93m"
RED    = "\033[91m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

BANNER = f"""
{CYAN}{BOLD}╔══════════════════════════════════════════════════════╗
║        RAG Customer Support Assistant               ║
║        Powered by LangGraph + ChromaDB + LLM        ║
╚══════════════════════════════════════════════════════╝{RESET}
"""

EXAMPLE_QUERIES = f"""
{YELLOW}Example queries you can try:{RESET}
  • How do I reset my password?
  • What is the refund policy?
  • How do I contact support?
  • My issue is urgent and unresolved   ← triggers HITL escalation
  • I want to speak to a manager        ← triggers HITL escalation
  • I am angry about this service       ← triggers HITL escalation
"""


def check_env():
    """Check that required environment variables are set."""
    provider = os.getenv("LLM_PROVIDER", "openai").lower()

    if provider == "openai":
        key = os.getenv("OPENAI_API_KEY", "")
        if not key or key == "your_openai_api_key_here":
            print(f"{RED}[ERROR] OPENAI_API_KEY is not set in your .env file.")
            print(f"  → Set LLM_PROVIDER=groq and GROQ_API_KEY for a free alternative.{RESET}")
            sys.exit(1)

    elif provider == "groq":
        key = os.getenv("GROQ_API_KEY", "")
        if not key or key == "your_groq_api_key_here":
            print(f"{RED}[ERROR] GROQ_API_KEY is not set in your .env file.{RESET}")
            sys.exit(1)

    elif provider == "ollama":
        print(f"{YELLOW}[INFO] Using Ollama (local). Make sure Ollama is running: `ollama serve`{RESET}")

    else:
        print(f"{RED}[ERROR] Unknown LLM_PROVIDER: '{provider}'. Use 'openai', 'groq', or 'ollama'.{RESET}")
        sys.exit(1)

    print(f"{GREEN}[✓] LLM Provider: {provider.upper()}{RESET}")


def main():
    """Main entry point — runs the CLI chat loop."""
    print(BANNER)

    # ── Step 1: Validate environment ───────────────────────────────────────────
    check_env()

    # ── Step 2: Ingest PDF (builds ChromaDB vector store) ─────────────────────
    pdf_path = os.path.join("data", "support_manual.pdf")
    if not os.path.exists(pdf_path):
        print(f"{RED}[ERROR] PDF not found at: {pdf_path}")
        print(f"  → Place your support_manual.pdf inside the /data folder.{RESET}")
        sys.exit(1)

    print(f"\n{CYAN}[→] Loading knowledge base from PDF...{RESET}")
    vectorstore = ingest_pdf(pdf_path)
    print(f"{GREEN}[✓] Knowledge base ready!{RESET}")

    # ── Step 3: Build the LangGraph workflow ───────────────────────────────────
    print(f"{CYAN}[→] Initializing LangGraph workflow...{RESET}")
    graph = build_graph(vectorstore)
    print(f"{GREEN}[✓] LangGraph workflow ready!{RESET}")

    # ── Step 4: CLI Chat Loop ──────────────────────────────────────────────────
    print(EXAMPLE_QUERIES)
    print(f"{BOLD}Type your question below. Type 'exit' or 'quit' to stop.{RESET}\n")
    print("─" * 60)

    while True:
        try:
            user_input = input(f"\n{BOLD}{GREEN}You:{RESET} ").strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n\n{CYAN}Goodbye! Have a great day.{RESET}")
            break

        # Allow user to exit
        if user_input.lower() in ("exit", "quit", "q", "bye"):
            print(f"\n{CYAN}Goodbye! Have a great day.{RESET}")
            break

        # Skip empty input
        if not user_input:
            print(f"{YELLOW}[!] Please enter a question.{RESET}")
            continue

        # ── Run the LangGraph pipeline ─────────────────────────────────────────
        print(f"\n{CYAN}[→] Processing your query...{RESET}")
        try:
            # Build the initial state dict
            initial_state = {"query": user_input, "response": "", "escalated": False}

            # Invoke the graph
            final_state = graph.invoke(initial_state)

            # Print the final answer
            print(f"\n{BOLD}{CYAN}Assistant:{RESET} {final_state['response']}")
            print("\n" + "─" * 60)

        except Exception as e:
            print(f"{RED}[ERROR] Something went wrong: {e}{RESET}")
            print(f"{YELLOW}  → Check your API key and internet connection.{RESET}")


if __name__ == "__main__":
    main()
