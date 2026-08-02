<div align="center">

# SocraticEngine

**An adaptive, AI-powered Socratic tutor for learning C programming and data structures.**

*Built on the pedagogical framework of the [Socratic-Zero paper](https://arxiv.org/abs/2509.24726) — reimagined for human students.*

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js 16](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white)](https://nextjs.org)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](https://docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-A9824A)](LICENSE)

---

*The system never gives the answer. It asks the next question.*

</div>

## The Problem

Traditional online judges tell students **what** went wrong (compilation error on line 14) but never **why** their thinking was wrong, or **what to try next**. Students get stuck in loops — submitting the same broken logic with minor syntax tweaks, never building real understanding.

## The Idea

SocraticEngine replaces the pass/fail verdict with a **dialogue**. When a student submits C code, the system:

1. **Compiles and executes** the code in a resource-limited sandbox
2. **Evaluates** the result using deterministic checks *before* consulting an LLM
3. **Generates Socratic feedback** — a guiding question, never the answer
4. **Calculates mastery** using a Gaussian utility function from the Socratic-Zero paper
5. **Routes the next problem** — harder if the student is ready, remedial if they're struggling

The student never sees a red ✗ or green ✓ in isolation. They see a question that makes them *think*.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (Next.js)                       │
│   Login ──→ Dashboard ──→ Practice Session (Monaco Editor)      │
│         Google OAuth          Topic List      4-Zone Layout     │
└──────────────────────────────────┬──────────────────────────────┘
                                   │ POST /api/v1/submit
                                   ▼
┌──────────────────────────────────────────────────────────────────┐
│                      SOCRATIC ORCHESTRATOR                       │
│                                                                  │
│  ┌──────────┐   ┌───────────┐   ┌──────────┐   ┌────────────┐  │
│  │ C Sandbox │──→│  Teacher  │──→│ Utility  │──→│ Generator  │  │
│  │ (gcc +    │   │  Agent    │   │  Router  │   │ + Verifier │  │
│  │ setrlimit)│   │ (det+LLM) │   │ (Gauss)  │   │ (3 retries)│  │
│  └──────────┘   └───────────┘   └──────────┘   └────────────┘  │
│         │              │              │               │          │
│         └──────────────┴──────────────┴───────────────┘          │
│                          SQLite / PostgreSQL                      │
└──────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
                          Ollama (Local LLM)
```

### The Pipeline

Every code submission triggers a single atomic pipeline inside the `SocraticOrchestrator`:

| Stage | Module | What it does |
|-------|--------|-------------|
| **Execute** | `CExecutionService` | Compiles with `gcc`, runs in `/tmp` with `setrlimit` (128 MB RAM, 2s CPU), pipes `stdin` for test cases |
| **Evaluate** | `TeacherAgent` | Deterministic pre-classification (timeout → Complexity, segfault → Memory, non-zero exit → Syntax) *before* asking the LLM for Socratic feedback |
| **Persist** | `AttemptRepository` | Records the attempt, links it to the authenticated user and topic tag |
| **Route** | `UtilityRouterService` | Queries the last 8 attempts, computes rolling success rate, classifies into **Mastered** / **Learning** / **Too Difficult** using an unnormalized Gaussian (μ=0.5, σ=0.2) |
| **Generate** | `VerifiedGeneratorService` | Asks the LLM to produce the next problem, then *compiles and runs* the LLM's own solution to verify it actually works — up to 3 self-correction retries |
| **Fallback** | `ProblemBank` | If the LLM fails all retries, or the student is in the Too Difficult zone, serves a hand-crafted remedial problem instantly |

### The Math

The utility function that drives adaptive difficulty, adapted from Socratic-Zero (Appendix C):

```
U(topic) = exp(−(success_rate − 0.5)² / (2 × 0.2²))
```

This peaks at a 50% success rate — the zone where the student is challenged but not overwhelmed. Problems in the **Learning zone** (0.3–0.7 success rate) get the highest utility score and the most pedagogically targeted generation.

---

## Design Language

The interface follows a strict design thesis: **a private study at dusk**.

| Token | Hex | Role |
|-------|-----|------|
| `--ink-950` | `#15130F` | Primary background — warm charcoal, no blue undertone |
| `--marble-100` | `#EDE8DD` | Text and elevated panels — unbleached paper, never pure white |
| `--bronze-500` | `#A9824A` | The single accent — buttons, links, the Socrates mark |
| `--verdigris-500` | `#5E7B6C` | Correct state only — muted oxidized green |
| `--terracotta-700` | `#7A4632` | Error state only — deep brick |
| `--slate-500` | `#6B6860` | Secondary text, borders, disabled states |

**Typography:** Fraunces (display/feedback) · IBM Plex Sans (body) · IBM Plex Mono (code/terminal)

The compiler output renders in **Plex Mono** (machine voice). The Socratic feedback renders in **Fraunces italic** (human voice). They sit side by side but are never merged — because they represent fundamentally different kinds of information.

**The Socrates Mark:** A continuous-stroke SVG portrait that replaces the loading spinner. While the Teacher Agent thinks, the portrait etches itself in (`stroke-dashoffset` animation, 900ms) then holds an ambient pulse until the response resolves.

---

## Quick Start

### Prerequisites

- **Python 3.11+** and `gcc` (for the C sandbox)
- **Node.js 20+** (for the frontend)
- **Ollama** running locally with a model pulled (e.g. `ollama pull llama3`)

### Local Development

```bash
# Clone the repository
git clone https://github.com/sankar-chaitanya2025/SocraticEngine.git
cd SocraticEngine

# Backend
python -m venv venv
source venv/bin/activate
pip install .

# Create your .env file
cp .env.example .env   # Then fill in your Google OAuth credentials

# Start the backend
uvicorn app.main:app --reload

# Frontend (in a second terminal)
cd frontend
npm install
npm run dev
```

The backend runs on `http://localhost:8000`, the frontend on `http://localhost:3000`.

### Docker (Recommended for deployment)

```bash
# One command. That's it.
docker compose up --build
```

This builds both containers, installs all dependencies (including `gcc` inside the backend container), and starts everything. The backend automatically bridges to Ollama on the host machine via `host.docker.internal`.

---

## Environment Variables

Create a `.env` file in the project root:

```env
# Google OAuth (get these from Google Cloud Console → Credentials)
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8000/api/v1/auth/google/callback

# JWT
JWT_SECRET_KEY=generate-a-strong-random-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRY_HOURS=24

# Access control
ALLOWED_EMAIL_DOMAIN=rguktn.ac.in

# Database
DATABASE_URL=sqlite+aiosqlite:///./socratic.db

# Ollama
OLLAMA_BASE_URL=http://host.docker.internal:11434
OLLAMA_DEFAULT_MODEL=llama3
OLLAMA_TIMEOUT=30
```

> **Note:** When running *without* Docker, change `OLLAMA_BASE_URL` to `http://127.0.0.1:11434`.

---

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `GET` | `/api/v1/auth/google` | — | Initiates Google OAuth flow |
| `GET` | `/api/v1/auth/google/callback` | — | OAuth callback, issues JWT |
| `POST` | `/api/v1/auth/dev-login` | — | Dev bypass, mints a local token |
| `GET` | `/api/v1/auth/me` | Bearer | Returns authenticated user profile |
| `POST` | `/api/v1/submit` | Bearer | Full Socratic pipeline: execute → evaluate → route → generate |
| `POST` | `/api/v1/execute` | — | Raw C compilation and execution |
| `POST` | `/api/v1/generate` | — | Direct LLM problem generation |
| `GET` | `/health` | — | Health check |

---

## Project Structure

```
SocraticEngine/
├── app/
│   ├── core/
│   │   ├── config.py              # Pydantic settings, .env loading
│   │   └── security.py            # JWT creation, token validation
│   ├── db/
│   │   ├── engine.py              # Async SQLAlchemy engine
│   │   ├── models.py              # User, ProblemTag, AttemptHistory
│   │   └── repository.py          # DB query layer
│   ├── models/
│   │   ├── execution.py           # ExecutionResult schema
│   │   └── ollama.py              # Ollama request/response schemas
│   ├── routers/
│   │   ├── auth.py                # Google OAuth + dev-login
│   │   ├── execute.py             # POST /execute
│   │   ├── submit.py              # POST /submit (protected)
│   │   └── ollama.py              # POST /generate
│   ├── schemas/
│   │   ├── auth.py                # TokenResponse, UserProfile
│   │   ├── generator.py           # GeneratedProblem, MCQOption
│   │   ├── orchestrator.py        # SubmitRequest, SubmissionResult
│   │   ├── routing.py             # TopicMastery, DifficultyZone
│   │   └── teacher.py             # TeacherEvaluation
│   ├── services/
│   │   ├── c_execution.py         # gcc sandbox with setrlimit
│   │   ├── generator_agent.py     # LLM problem generator
│   │   ├── generator_verification.py  # Self-correcting compilation loop
│   │   ├── ollama.py              # Ollama HTTP client + sanitization
│   │   ├── orchestrator.py        # Master pipeline
│   │   ├── problem_bank.py        # Static fallback problems
│   │   ├── teacher_agent.py       # Deterministic + LLM evaluator
│   │   └── utility_router.py      # Gaussian mastery routing
│   └── main.py                    # FastAPI app, CORS, lifespan
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── login/page.tsx     # Marble-on-ink login card
│   │   │   ├── dashboard/page.tsx # Topic list with mastery bars
│   │   │   ├── practice/[topic]/page.tsx  # 4-zone coding session
│   │   │   ├── layout.tsx         # Root layout, fonts
│   │   │   ├── globals.css        # Design tokens, primitives
│   │   │   └── page.tsx           # Auth redirect
│   │   └── components/
│   │       └── SocratesMark.tsx    # Animated SVG Socrates portrait
│   ├── tailwind.config.ts         # 6-token color system
│   ├── Dockerfile
│   └── package.json
├── tests/
│   ├── test_utility_router.py
│   └── test_generator_verification.py
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── .env
```

---

## Security

- **Domain-locked OAuth:** Only `@rguktn.ac.in` Google accounts can authenticate. All other domains are rejected at the callback with a `403 Forbidden`.
- **Stateless JWT:** Tokens are signed with `HS256`, expire after 24 hours, and are validated on every protected endpoint.
- **Sandbox isolation:** Student C code runs under `setrlimit` constraints (128 MB RAM, 2s CPU). For production deployment, wrap the execution service inside a Docker container or gVisor for full syscall-level isolation.
- **CORS:** Explicitly whitelisted to `http://localhost:3000` only.

---

## Acknowledgments

The adaptive routing mathematics and the Socratic pedagogical framework are adapted from:

> **Socratic-Zero: Reinforcement Learning of Socratic Dialogue via Zero-Shot LLM Rollouts**
> arXiv:2509.24726

The system translates the paper's token-level RL rollout mechanism into a per-topic mastery tracker designed for real human students learning C.

---

<div align="center">

*Built with patience, frustration, and a lot of late nights.*

**SocraticEngine** — because the best teacher never gives the answer.

</div>
