# 🎓 Educational AI Agent

> A backend-only AI agent built with **FastAPI, LangGraph, PostgreSQL, Redis, and Gemini to provide focused, educational responses through a controlled agent workflow.

The **Educational AI Agent** is a learning-focused backend project designed to explore how modern AI applications can combine **LLMs, agent workflows, memory, authentication, vector search, and asynchronous processing** into a production-style architecture.

The system first determines whether a user's request is educational. Educational requests are then routed through an AI workflow, while unrelated requests are rejected instead of being processed by the agent.

---

## ✨ Key Features

- 🤖 **AI-powered educational assistant**
- 🧠 **LangGraph-based agent workflow**
- 🔍 **Educational intent classification**
- 💬 **Conversational context handling**
- ⚡ **FastAPI backend**
- 🔐 **Google OAuth authentication**
- 🎫 **JWT-based authentication**
- 🗄️ **PostgreSQL for persistent data**
- 🔎 **pgvector for vector-based retrieval**
- ⚡ **Redis for fast temporary/cache data**
- 📡 **SSE-based streaming responses**
- 🔄 **Background task processing with ARQ + Redis**
- 🧩 **SQLAlchemy ORM**
- 🛠️ **Alembic database migrations**
- 📦 **Pydantic-based validation**
- 🌐 **Gemini API integration**

---

## 🧠 How It Works

The core idea is simple:

```text
                         USER
                           │
                           ▼
                  ┌─────────────────┐
                  │  FastAPI API    │
                  └────────┬────────┘
                           │
                           ▼
                  ┌─────────────────┐
                  │   Classifier    │
                  │                 │
                  │ Educational?    │
                  └────────┬────────┘
                           │
                  ┌────────┴─────────┐
                  │                  │
                 NO                 YES
                  │                  │
                  ▼                  ▼
              ┌───────┐       ┌────────────┐
              │Reject │       │ AI Agent   │
              └───────┘       └─────┬──────┘
                                    │
                              ┌─────┴─────┐
                              │           │
                              ▼           ▼
                           Context     Retrieval
                              │           │
                              └─────┬─────┘
                                    │
                                    ▼
                              Gemini Model
                                    │
                                    ▼
                              Validate/Return
                                    │
                                    ▼
                                  USER
```

The main principle is that **not every user message should directly reach the LLM**.

The classifier acts as a first layer that determines whether the request belongs to the educational domain.

---

## 🔄 LangGraph Workflow

The project uses **LangGraph** to represent the agent workflow as a stateful graph.

A simplified state looks like:

```python
{
    "user_message": "...",
    "history": [...],
    "is_educational": None,
    "intent": None,
    "response": None
}
```

The graph processes this state through different nodes.

### Example

```text
User Message
     │
     ▼
┌─────────────┐
│ Classifier  │
└──────┬──────┘
       │
       ├────────────── NO ──────────────► Reject
       │
       ▼
      YES
       │
       ▼
┌─────────────┐
│ AI Agent    │
└──────┬──────┘
       │
       ▼
Generate Response
       │
       ▼
    Response
```

### What is a Node?

A **node** is simply a function responsible for one task in the workflow.

For example:

```python
async def classify_node(state):
    ...

async def generate_answer_node(state):
    ...

async def reject_node(state):
    ...
```

### What is an Edge?

An **edge** determines where the workflow should go next.

For example:

```text
Classifier
   │
   ├── Educational ──► Agent
   │
   └── Non-educational ► Reject
```

This makes the agent workflow easier to understand, extend, and debug than putting everything inside one large function.

---

## 🧩 Architecture

The project follows a modular backend architecture:

```text
                    ┌───────────────┐
                    │    Client     │
                    └───────┬───────┘
                            │
                            ▼
                    ┌───────────────┐
                    │    FastAPI    │
                    │     Routes    │
                    └───────┬───────┘
                            │
                            ▼
                    ┌───────────────┐
                    │   AI / Agent  │
                    │   LangGraph   │
                    └───────┬───────┘
                            │
             ┌──────────────┼──────────────┐
             │              │              │
             ▼              ▼              ▼
        PostgreSQL        Redis         Gemini
        + pgvector
```

### Main responsibilities

| Component | Responsibility |
|---|---|
| **FastAPI** | HTTP API layer |
| **LangGraph** | Agent workflow orchestration |
| **Gemini** | LLM reasoning and response generation |
| **PostgreSQL** | Persistent application data |
| **pgvector** | Vector storage/retrieval |
| **Redis** | Fast temporary/cache data |
| **SQLAlchemy** | Database interaction |
| **Alembic** | Database migrations |
| **Pydantic** | Request/response validation |
| **JWT** | Authentication |
| **ARQ** | Background job processing |
| **SSE** | Streaming responses |

---

## 🛠️ Tech Stack

### Backend

- **Python 3.12+**
- **FastAPI**
- **Pydantic**
- **SQLAlchemy**
- **Alembic**

### AI

- **Gemini API**
- **LangChain**
- **LangGraph**

### Database & Storage

- **PostgreSQL**
- **pgvector**
- **Redis**

### Authentication

- **Google OAuth**
- **JWT**

### Async Processing

- **ARQ**
- **Redis**

### Communication

- **REST API**
- **Server-Sent Events (SSE)**

---

## 📁 Project Structure

```text
Educational-Ai-Agent/
│
├── app/
│   │
│   ├── ...
│   │
│   └── ...
│
├── migrations/
│   └── ...
│
├── .env.example
├── .gitignore
├── alembic.ini
├── pyproject.toml
└── README.md
```

The `app/` directory contains the application code, while `migrations/` contains database migration history.

The project configuration and dependencies are managed through `pyproject.toml`.

---

## 🔐 Authentication

The project uses **Google OAuth** for user authentication.

After authentication, the backend can issue JWT-based credentials that can be used to authenticate subsequent API requests.

```text
User
 │
 ▼
Google OAuth
 │
 ▼
Backend
 │
 ▼
Validate User
 │
 ▼
JWT
 │
 ▼
Authenticated API Requests
```

This keeps authentication separate from the AI workflow itself.

---

## 💬 Chat Flow

A typical educational request follows this flow:

```text
POST /chat
      │
      ▼
Authenticate User
      │
      ▼
Receive Message
      │
      ▼
Classify Intent
      │
      ├── Non-Educational
      │       │
      │       ▼
      │     Reject
      │
      └── Educational
              │
              ▼
          AI Workflow
              │
              ▼
       Generate Response
              │
              ▼
        Stream Response
              │
              ▼
             User
```

---

## 🧠 Why LangGraph?

A normal LLM call can look like:

```text
User → LLM → Response
```

But real AI applications often need multiple steps:

```text
User
 ↓
Classify
 ↓
Determine Intent
 ↓
Retrieve Context
 ↓
Generate
 ↓
Validate
 ↓
Respond
```

LangGraph makes these steps explicit as a graph.

This provides:

- Clear workflow control
- Conditional routing
- Shared state between nodes
- Easier debugging
- Extensible agent architecture
- Support for more complex workflows later

---

## 🗃️ Database & Vector Search

PostgreSQL is used as the primary persistent database.

The project also uses **pgvector** so that application data can be extended with vector representations for semantic retrieval.

Conceptually:

```text
User Query
    │
    ▼
Create Embedding
    │
    ▼
Vector Search
    │
    ▼
Relevant Context
    │
    ▼
Gemini
    │
    ▼
Answer
```

This provides a foundation for building retrieval-augmented educational experiences.

---

## ⚡ Redis

Redis is used for fast, temporary data operations.

Potential use cases within the architecture include:

- Caching
- Session-related data
- Temporary state
- Background job queues
- Fast lookups

Redis also works with **ARQ** for asynchronous background processing.

---

## 📡 Server-Sent Events

The chat system supports **SSE (Server-Sent Events)** for streaming responses.

Instead of waiting for the entire AI response:

```text
Request
   │
   ▼
AI processing
   │
   ▼
Complete response
   │
   ▼
Client
```

the response can be streamed progressively:

```text
Request
   │
   ▼
AI processing
   │
   ├──► token/chunk
   ├──► token/chunk
   ├──► token/chunk
   └──► final chunk
             │
             ▼
           Client
```

This makes the chat experience feel much more responsive.

---

## 🚀 Getting Started

### Prerequisites

Make sure you have:

- Python 3.12+
- PostgreSQL
- Redis
- Google OAuth credentials
- Gemini API key

---

### 1. Clone the repository

```bash
git clone https://github.com/AbhayBajpai10/Educational-Ai-Agent.git

cd Educational-Ai-Agent
```

---

### 2. Create a virtual environment

Using Python:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

On Linux/macOS:

```bash
source .venv/bin/activate
```

---

### 3. Install dependencies

```bash
pip install -e .
```

---

### 4. Configure environment variables

Create your `.env` file:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Then configure the required credentials.

Example:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/educational_ai

REDIS_URL=redis://localhost:6379

GEMINI_API_KEY=your_gemini_api_key

GOOGLE_CLIENT_ID=your_google_client_id

GOOGLE_CLIENT_SECRET=your_google_client_secret

JWT_SECRET_KEY=your_secret_key
```

> Never commit your `.env` file or API keys to GitHub.

---

## 🗄️ Database Migrations

Run the Alembic migrations:

```bash
alembic upgrade head
```

To create a new migration after changing database models:

```bash
alembic revision --autogenerate -m "your migration message"
```

Then apply it:

```bash
alembic upgrade head
```

---

## ▶️ Running the Backend

Start the FastAPI development server:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://localhost:8000
```

FastAPI documentation:

```text
http://localhost:8000/docs
```

---

## 🔌 API Endpoints

The project exposes authentication and AI-related endpoints.

### Health / Test

```text
GET /...
```

### Google Authentication

```text
GET /auth/google
```

### Chat

```text
POST /chat
```

### AI Test

```text
GET /test-ai
```

> Check the current route definitions inside `app/` for the exact paths and request/response schemas.

---

## 🧪 Example

### Educational Request

```text
User:
"Explain TCP and UDP in simple terms."
```

The classifier identifies the request as educational.

```text
Classifier
    ↓
Educational = True
    ↓
Agent
    ↓
Gemini
    ↓
Educational Explanation
```

### Non-Educational Request

```text
User:
"What's the best restaurant near me?"
```

The request does not belong to the intended educational domain.

```text
Classifier
    ↓
Educational = False
    ↓
Reject
```

This prevents the educational agent from unnecessarily processing unrelated queries.

---

## 🎯 Design Goals

The project is primarily designed as a **backend learning and experimentation project** for understanding modern AI application architecture.

The focus is on learning how individual technologies fit together:

```text
FastAPI
   +
Authentication
   +
PostgreSQL
   +
Redis
   +
LangChain
   +
LangGraph
   +
Gemini
   +
Vector Search
   +
SSE
   +
Background Jobs
```

Rather than treating an LLM as a simple API call, the project explores how to build a structured system around it.

---

## 🧠 Key Concepts Explored

This project helped explore several important AI/backend concepts:

### Backend

- REST API design
- Authentication
- JWT
- OAuth
- Database modeling
- SQLAlchemy
- Database migrations
- Async Python
- Background jobs
- SSE

### AI Engineering

- LLM integration
- Prompt design
- Intent classification
- Agent workflows
- LangGraph state
- Conditional routing
- Context management
- Vector search
- Retrieval
- AI response generation

### Infrastructure

- PostgreSQL
- pgvector
- Redis
- ARQ
- Environment-based configuration

---

## 🗺️ Roadmap

Planned improvements include:

- [ ] Better conversation history management
- [ ] Persistent user learning context
- [ ] More educational intents
- [ ] RAG-based educational knowledge retrieval
- [ ] Improved vector search
- [ ] More agent tools
- [ ] Background AI processing
- [ ] Better evaluation of AI responses
- [ ] Observability and logging
- [ ] Production deployment

---

## 📌 Project Status

🚧 **Active Learning Project**

This project is being developed incrementally to understand and implement production-style AI backend architecture.

The architecture is intentionally modular so that additional AI capabilities can be added without rewriting the entire application.

---

## 👨‍💻 Author

**Abhay Bajpai**

B.Tech CSE

GitHub: [@AbhayBajpai10](https://github.com/AbhayBajpai10)

---

## ⭐ If you find this project useful

Feel free to explore the code, open an issue, or suggest improvements.

Built with ❤️ while learning **AI Engineering + Backend Development**.
