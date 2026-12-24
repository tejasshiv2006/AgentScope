# AgentScope — Evidence-Driven AI Agent Reliability

> **See what the agent claimed. Verify what actually happened. Find the step that caused the failure.**

AgentScope is an AI agent observability and evaluation platform for customer-support operations. It turns conversations, execution traces, tool activity, and recorded business outcomes into evidence that teams can use to understand agent reliability and decide what to improve.

**Problem statement:** PS-01 — Understanding AI Agent Reliability  
**Project status:** Hackathon prototype in development

---

## The Problem

Traditional application monitoring reports service health, latency, exceptions, and API status codes. These signals do not prove that an AI agent made the right decision or solved the customer's problem.

An agent may select the wrong tool, use stale information, perform an incorrect action, or tell a customer that a task is complete when the recorded business state shows otherwise. Teams need to understand not only whether a request ran, but whether the agent's behaviour and outcome were correct.

## Our Solution

AgentScope analyses interaction records and connects the agent's claims with execution evidence and actual outcomes. It helps support and AI operations teams identify failures, trace them to the responsible step, review uncertainty, and assess whether changes improve reliability.

### Core Capabilities

1. **Claim-versus-state verification** — Compare the agent's final response with recorded tool actions and business outcomes to identify apparent success that is not supported by system state.
2. **Trace-to-root-cause analysis** — Reconstruct the sequence of model calls, retrieval steps, tool calls, and responses so reviewers can locate where a failure occurred.
3. **Multi-dimensional evaluation** — Assess outcome success, answer quality, tool execution, role consistency, communication quality, latency, and cost as separate dimensions rather than hiding them in one score.
4. **Uncertainty handling** — Classify findings as **Confirmed**, **Likely**, or **Unverifiable**, explain the evidence used, and identify missing or conflicting records.
5. **Version comparison and regression testing** — Replay comparable interactions across agent versions, compare results, and turn reviewed incidents into repeatable regression cases.

## How It Works

1. Import conversations, trace events, tool records, agent metadata, and outcome records supplied by the organisation.
2. Validate and normalise the records while preserving source evidence.
3. Reconstruct each interaction's execution timeline.
4. Run deterministic checks for verifiable events and optional AI-assisted checks for semantic qualities.
5. Compare the agent's claims with recorded actions and business outcomes.
6. Display findings, evidence, uncertainty, and suggested investigations.
7. Allow reviewers to correct evaluations and compare later agent versions.

```text
Interaction Records
        ↓
Data Ingestion & Validation
        ↓
Trace Reconstruction
        ↓
Evaluation & Claim-versus-State Checks
        ↓
Failure Detection and Outcome Verification
        ↓
Evidence, Review, and Improvement Insights
        ↓
Version Comparison & Regression Tests
```

## Target Users

| User | Main needs |
|---|---|
| **Support / AI Operations Lead** (primary) | Monitor customer outcomes, prioritise incidents, and decide what to fix next. |
| **AI/ML Engineer** (secondary) | Inspect traces, diagnose tool or model failures, and implement fixes. |
| **QA / Evaluator** | Review conversations, validate findings, and provide corrections. |
| **Startup Management** | Understand reliability trends, operating cost, and business impact. |

Customers who chat with the original support agent are the subjects of the analysed interactions; they are not necessarily AgentScope platform users.

## Website Modules

- **Overview Dashboard:** Interaction volume, verified outcomes, unresolved cases, failure trends, latency, and recorded cost.
- **Interaction Explorer:** Search and filter conversations by date, status, agent version, and failure category.
- **Trace Explorer:** Inspect the chronological execution path, including model, retrieval, and tool steps.
- **Evaluation Studio:** View each evaluation dimension, its verdict, explanation, and supporting evidence.
- **Failure Inbox:** Review incidents, severity, ownership, investigation notes, and resolution status.
- **Version Comparison:** Compare agent versions on comparable interactions and evaluation criteria.
- **Reports and Settings:** Export summaries and manage users, roles, and evaluation configuration.

## Evaluation Principles

AgentScope should distinguish evidence from inference. Use deterministic checks where records provide verifiable facts (for example, a failed tool call or an outcome-state mismatch). Use an optional LLM evaluator only for qualities that require semantic judgement, such as relevance, tone, or role consistency. Human reviewers should be able to inspect and correct uncertain findings.

Possible finding labels:

- **Confirmed:** Direct evidence supports the finding.
- **Likely:** Available evidence suggests the finding, but does not fully prove it.
- **Unverifiable:** Required evidence is missing or too incomplete to reach a conclusion.

Do not treat missing evidence as proof of success or failure. Preserve source references for every important conclusion.

## Technology Stack

| Layer | Proposed technology |
|---|---|
| Frontend | React, Vite, Tailwind CSS, Recharts |
| Backend | Python, FastAPI, Pydantic, SQLAlchemy |
| AI / analysis | Python, Pandas, NumPy, rule-based checks; optional LLM evaluation |
| Database | Supabase PostgreSQL |
| Testing | Pytest, API tests, and frontend tests |
| Collaboration | Git and GitHub |

## Repository Structure

```text
AgentScope/
├── frontend/       # React user interface
├── backend/        # FastAPI routes, services, and validation
├── ai/             # Ingestion, evaluation, detection, and verification logic
├── database/       # SQL schema, seed data, and migrations
├── docs/           # Architecture, API, and database documentation
├── .gitignore
└── README.md
```

## Proposed Data Entities

The initial relational model may include `sessions`, `interactions`, `agent_versions`, `trace_steps`, `tool_calls`, `retrieval_records`, `outcomes`, `evaluations`, `review_feedback`, and `incidents`. Final fields and relationships should be mapped to the organiser-provided data before implementation. Store original evidence or references to it so that findings can be audited.

## Local Development Setup

### Prerequisites

- Python 3.10 or newer (use a version supported by the selected dependencies)
- Node.js and npm
- Git
- A Supabase project

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd AgentScope
```

### 2. Configure Supabase

Create a Supabase project, apply the SQL in `database/` when available, and configure the required database permissions and Row Level Security policies. Use a server-side PostgreSQL connection for backend operations.

### 3. Set up the backend

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r backend/requirements.txt
```

Create `backend/.env` based on `backend/.env.example` and configure the database connection and any optional evaluation provider credentials. Never commit `.env` files, database passwords, or privileged keys.

Start the backend using the entry point documented by the implementation. For example, if the application is exposed as `app.main:app` from the `backend` directory:

```bash
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

API documentation should be available at `http://127.0.0.1:8000/docs` when the server is running.

### 4. Set up the frontend

Open a second terminal:

```bash
cd frontend
npm install
```

Create `frontend/.env` based on `frontend/.env.example` and set the backend API base URL, for example:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api
```

Start the development server:

```bash
npm run dev
```

The Vite development server commonly runs at `http://localhost:5173` unless configured otherwise.

> **Setup note:** These commands assume the corresponding files, scripts, dependencies, and application entry points have been created. Follow the actual repository configuration if it differs.

## Security and Privacy

- Keep database credentials and LLM keys on the server, never in frontend code.
- Apply least-privilege database access and appropriate Row Level Security policies.
- Validate uploaded files and API inputs.
- Restrict access by user role and organisation where applicable.
- Redact or minimise personal and sensitive customer information.
- Define retention rules for conversations, traces, and evidence.

## MVP Acceptance Goals

The prototype should demonstrate that it can:

- Import and validate the organiser's sample records and fresh records.
- Reconstruct an interaction's trace from available events.
- Detect a claim-versus-outcome mismatch when evidence exists.
- Identify the execution step associated with a failure where trace data supports it.
- Show separate evaluation dimensions and evidence references.
- Mark incomplete or conflicting findings as likely or unverifiable rather than inventing certainty.
- Compare agent versions using comparable interactions and criteria.
- Convert reviewed incidents into regression cases.

## Research References

The following sources informed the problem framing. Research findings are context for the project, not performance claims made about AgentScope:

- [Lightweight, domain-specific agent failure detection (arXiv:2606.09863)](https://arxiv.org/html/2606.09863)
- [Step-level evaluation and the production quality gap (Prefactor)](https://prefactor.tech/blog/step-level-evaluation-gap-agent-production-quality-gap)
- [Human-detected failures in production agent use (arXiv:2606.14589)](https://arxiv.org/html/2606.14589)

## Project Status and Contributions

AgentScope is a hackathon prototype in development. The final ingestion mappings, evaluation rules, and acceptance tests must be aligned with the business scenario, documentation, expected agent behaviour, and sample records supplied by the organisers.

For team collaboration, work in feature branches, keep changes within the appropriate module, coordinate API and database contracts, test before opening pull requests, and document schema changes.

---

**AgentScope — Making AI Agent Reliability Observable.**
