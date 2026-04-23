"""
modules/hitl.py - Human-in-the-Loop (HITL) Escalation
=======================================================
This module handles escalation of sensitive or complex queries to a human operator.

What is HITL?
  Human-in-the-Loop means pausing the automated AI pipeline and asking a
  real human to review and respond. This is critical for:
    - Angry or urgent customer complaints
    - Situations where AI errors could cause serious problems
    - Legal/compliance-sensitive queries
    - Requests specifically for human assistance

In a real system, this would:
  - Send an alert to a Slack channel / CRM / ticketing system
  - Wait for an agent to respond via a dashboard
  - Log the interaction for quality assurance

In this project, we simulate it via terminal input.
"""

# ── ANSI color codes ──
YELLOW = "\033[93m"
RED    = "\033[91m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

# ── Keywords that trigger HITL escalation ──
# If ANY of these words appear in the user's query, we escalate to human support
ESCALATION_KEYWORDS = [
    "urgent",
    "complaint",
    "unresolved",
    "manager",
    "supervisor",
    "angry",
    "frustrated",
    "escalate",
    "terrible",
    "awful",
    "unacceptable",
    "ridiculous",
    "lawsuit",
    "legal",
    "demand",
    "refund now",
    "never resolved",
    "still waiting",
    "fed up",
    "furious",
]


def should_escalate(query: str) -> bool:
    """
    Checks whether the user query should be escalated to a human.

    Logic:
      - Convert query to lowercase for case-insensitive matching
      - Check if any ESCALATION_KEYWORD appears in the query
      - Return True if escalation is needed, False otherwise

    Args:
        query : The user's raw input string

    Returns:
        bool — True means "send to human", False means "use RAG"
    """
    query_lower = query.lower()
    for keyword in ESCALATION_KEYWORDS:
        if keyword in query_lower:
            print(f"  {YELLOW}[!] Escalation keyword detected: '{keyword}'{RESET}")
            return True
    return False


def handle_escalation(query: str) -> str:
    """
    Handles the HITL escalation flow.

    Steps:
      1. Notify the user their issue is being escalated
      2. Simulate alerting a human operator (in real life: API call, Slack, etc.)
      3. Collect the human operator's response from terminal input
      4. Return the human's response as the final answer

    Args:
        query : The original user query

    Returns:
        str — The human operator's response
    """

    # ── Step 1: Notify user ───────────────────────────────────────────────────
    print(f"""
{RED}{BOLD}╔══════════════════════════════════════════════════════╗
║           ⚠  ESCALATION TRIGGERED  ⚠                ║
╚══════════════════════════════════════════════════════╝{RESET}

{YELLOW}This issue has been flagged for human support.{RESET}

{BOLD}Customer query:{RESET} {query}

{CYAN}Notifying human support team...{RESET}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{YELLOW}[SYSTEM] In a production system, this would:
  → Send alert to Slack / PagerDuty / Zendesk
  → Create a support ticket in your CRM
  → Notify the on-call agent via email/SMS
  
[SIMULATION] Waiting for operator input below...{RESET}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

    # ── Step 2: Collect human operator response ───────────────────────────────
    try:
        human_response = input(f"{BOLD}{RED}[Human Operator] Enter your response:{RESET} ").strip()
    except (KeyboardInterrupt, EOFError):
        human_response = ""

    # ── Step 3: Handle empty input gracefully ─────────────────────────────────
    if not human_response:
        human_response = (
            "Thank you for contacting us. A support specialist will reach out to you "
            "within 24 hours via your registered email. We apologize for any inconvenience."
        )
        print(f"  {YELLOW}[!] No input received — using default escalation response.{RESET}")

    # ── Step 4: Format and return the final response ──────────────────────────
    final_response = (
        f"[Human Support Response]\n{human_response}\n\n"
        f"Your case has been logged. Reference: TICKET-{abs(hash(query)) % 100000:05d}"
    )

    return final_response
