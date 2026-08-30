# 🚀 CodeGuard — Multi-Agent Code Review & Bug Detection Platform

<div align="center">
  <img src="https://img.shields.io/github/stars/your-username/multi-agent-code-review?style=for-the-badge" alt="GitHub Stars"/>
  <img src="https://img.shields.io/badge/Status-Production%20Ready-success?style=for-the-badge&logo=rocket" alt="Status Badge"/>
  <img src="https://img.shields.io/badge/Architecture-Multi--Agent-blue?style=for-the-badge&logo=git" alt="Architecture Badge"/>
  <img src="https://img.shields.io/badge/Analysis-Abstract%20Syntax%20Tree-purple?style=for-the-badge&logo=python" alt="AST Badge"/>
  <br/>
  <img src="https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=next.js&logoColor=white" alt="Next.js"/>
  <img src="https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL"/>
  <img src="https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white" alt="Redis"/>
  <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"/>
</div>
<br/>

A high-performance, containerized SaaS platform that empowers developers by analyzing code in real-time. It leverages a cluster of **independent AI-driven analysis agents** operating concurrently to evaluate code quality, logical correctness, cyclomatic complexity, and critical security vulnerabilities.

---

## 🎯 Why CodeGuard?

Modern software teams rely heavily on automated code analysis tools like SonarQube and Snyk.  
CodeGuard demonstrates how a **multi-agent architecture** can perform parallel static analysis while providing real-time developer feedback.

This project was built to explore:
- Distributed agent-based analysis
- Real-time WebSocket developer tooling
- Secure AST-based static inspection
- Scalable containerized SaaS architecture

---

## 📸 Application Preview

### Interactive Dashboard
![Dashboard](assets/dashboard.png)

### Real-time Code Analysis Report
![Report](assets/report.png)

### Agent Issue Tracking
![Analysis](assets/analysis.png)

---

## ⚡ Quick Start

Deploy the entire microservice architecture (Frontend, Backend, Redis, Postgres) locally in 30 seconds:

```bash
git clone https://github.com/your-username/multi-agent-code-review.git
cd multi-agent-code-review
docker-compose -f docker-compose.prod.yml up -d --build
```
Then open the dashboard at: `http://localhost:3000`

---

## ✨ Key Features & Performance
- ⚡ **True Parallel Execution**: `Syntax`, `Logic`, `Performance`, and `Security` agents calculate bounds asynchronously (`asyncio.gather`), meaning holistic evaluation takes exactly the time of the slowest single agent.
- 🛡️ **Zero-Execution Environment**: Code vulnerabilities (like raw `eval()` or leaked `.env` secrets) are parsed at the compiler level via Abstract Syntax Trees (AST). Malicious payloads cannot break out of the assessment sandbox.
- 🚀 **Redis Optimization Layer**: Duplicate code submissions are `SHA-256` hashed upon entry. Direct cache-hits bypass expensive processing entirely, saving ~95% of computational overhead for known snippets.
- 🌊 **Real-Time WebSocket Streaming**: Eliminates HTTP hanging and timeout restrictions by initiating `BackgroundTasks` traversing a Full-Duplex WebSockets channel straight back to the React UI.
- 📊 **Dynamic Dashboard**: Includes an integrated **Monaco Editor**, real-time Score Gauge (calc: 0-10), and paginated SQL analytics.

---

## 🏛 System Architecture

The ecosystem relies on an Arbiter (Coordinator) that receives the payload and disperses it synchronously to highly specialized algorithmic micro-agents.

```mermaid
graph TD
    UI[Frontend: Next.js + Monaco] <-->|WebSockets & HTTPS| API[FastAPI Backend]
    
    API --> |1. Check SHA256 Hash| Cache[(Redis Cache)]
    Cache -.-> |Cache Hit| UI
    
    API --> |2. Cache Miss: Dispatch| Arbiter[Arbiter / Coordinator Agent]
    
    Arbiter -->|asyncio.gather| Syntax[Syntax Agent]
    Arbiter -->|asyncio.gather| Logic[Logic Agent]
    Arbiter -->|asyncio.gather| Perf[Performance Agent]
    Arbiter -->|asyncio.gather| Sec[Security Agent]
    
    Syntax --> Arbiter
    Logic --> Arbiter
    Perf --> Arbiter
    Sec --> Arbiter
    
    Arbiter --> |3. Aggregate & Calculate Score| DB[(PostgreSQL Models)]
    DB --> |4. Persist Report & Agent Results| UI
```

## 🧠 The Agent Cluster

| Agent Name | Engine Method | Detection Targets |
|------------|--------------|-------------------|
| 🔍 **Syntax** | `ast.NodeVisitor` | Unused imports, missing returns, deep control-flow nesting |
| 🔀 **Logic** | Control Flow Graph | Unreachable paths (`while False:`), constant branch evaluation |
| ⏱️ **Performance** | Algorithmic Heuristics | Deep $O(N^3)$ loops, massive iterables, duplicated functions |
| 🔒 **Security** | Payload Signatures | Dangerous execution (`eval`/`exec`), stringly-typed SQL Injection, JWT leak |
| ⚖️ **Arbiter** | Concurrent Router | Severity weighting, penalty accumulation, recommendation synthesis |

---

## 📁 Project Structure

```text
backend/
│
├── app/
│   ├── agents/          # Isolated analysis agent logic (Syntax, Security, etc)
│   ├── core/            # Config, Redis client, Rate Limiter
│   ├── db/              # Async SQLAlchemy sessions and base classes
│   ├── models/          # Relational PostgreSQL tables (Users, Reports)
│   ├── routes/          # FastAPI REST endpoints
│   ├── websocket/       # Duplex Streaming Manager
│   └── main.py          # App entrypoint
│
frontend/
│
├── src/
│   ├── app/             # Next.js 15 App Router pages
│   ├── components/      # React functional UI components (Monaco, Gauge)
│   ├── hooks/           # Custom React hooks (useReview WebSockets)
│   └── lib/             # API transport functions
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/review/` | Submits code to the Agent Cluster for parallel analysis |
| `POST` | `/auth/register` | Registers a new user with `bcrypt` password hashing |
| `POST` | `/auth/login` | Authenticates returning a JWT Bearer token |
| `GET`  | `/history/` | Retrieves paginated historical Agent Reports for the user |
| `WS`   | `/review/ws/{id}` | Real-time WebSocket channel for streaming analysis progress |

---

## 🔐 Security Design

Security is layered throughout the platform at both the code analysis and infrastructure level:
- AST parsing ensures submitted code is **never executed** on the host machine.
- `slowapi` rate limiting (IP-based) prevents API mapping and abuse.
- JWT authentication strictly isolates users and secures History endpoints.
- Redis hashing intercepts large-scale automated duplicate requests natively.
- Containerized Docker execution cleanly isolates the backend workers from the database.

## 📈 Scalability Design

The system represents high-availability patterns to scale horizontally out-of-the-box:
- **Stateless FastAPI services**: Backend nodes can be horizontally replicated with a Load Balancer.
- **Redis Caching Layer**: Removes bottlenecks from redundant `O(N)` parsing.
- **Relational Persistence**: PostgreSQL indexed tables (`created_at`, `user_id`) keep large paginated lookups milliseconds fast.
- **WebSocket Steaming**: Event-driven streaming drops timeout dependencies on standard HTTP cycles.
- **Docker Orchestration**: Ready for distributed agent clustering via Kubernetes.

---

## 💻 Tech Stack & Tooling
* **Backend Core**: Python 3.11, FastAPI, Uvicorn, SQLAlchemy (Async)
* **Frontend**: Next.js 15 (App Router), Tailwind CSS `v4`, ShadCN UI
* **State & Persistence**: PostgreSQL, Redis 
* **Authentication**: JWT (JSON Web Tokens)
* **Testing Pipeline**: `pytest`, `httpx` (100% Core API Coverage)

---

## 🐳 Production Deployment

This software was engineered with direct `Dockerfile` and network orchestration for instant EC2/Render deployment.

```bash
docker-compose -f docker-compose.prod.yml up -d --build
```
> The services will proxy traffic across: Frontend `[3000]`, API `[8000]`, Postgres Database `[5432]`, Redis `[6379]`.

---

## 🚀 Future Improvements

- Multi-language support (JavaScript, Go, Rust)
- GitHub Pull Request integration
- Automated code-fix suggestions
- Kubernetes deployment for distributed agent clusters
- AI-based remediation recommendations

---

## 📄 License
This project is licensed under the **MIT License**. See the `LICENSE` file for details.
