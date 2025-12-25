# AI-Enabled Delivery Platform for Recruitment

An enterprise-grade, production-ready AI platform designed to automate the full recruitment lifecycle—from multi-channel sourcing and semantic candidate matching to hyper-personalized outreach and predictive client reporting.

---

##  Overview

This platform is a modular, high-scale agentic system that transforms recruitment from a manual process into an intelligence-driven delivery engine. It is built across four specialized architectural phases to ensure security, precision, and operational transparency.

### Core Value Pillars
1.  **Compliance-First:** Built-in PII anonymization and GDPR/SOC2 readiness.
2.  **Precision Matching:** Multi-stage ranking (Vector Search + Neural Re-ranking).
3.  **Human-in-the-Loop:** Agentic outreach with mandatory human approval gates.
4.  **Decision Intelligence:** Predictive analytics that forecast placement likelihood and role risk.

---

##  Platform Architecture

The platform is divided into four distinct modules, each responsible for a specific stage of the hiring lifecycle.

### [Phase 1] The Foundation & Compliance Layer
*Module: `ai_recruitment_foundation`*
*   **Purpose:** Ensures data integrity and legal safety.
*   **Key Features:** 
    *   Document Parsing (Unstructured.io)
    *   PII Anonymization (Microsoft Presidio)
    *   Enterprise Encryption (AES-256)
    *   Asynchronous Persistence (PostgreSQL + Asyncpg)

### [Phase 2] The Sourcing & Ranking Engine
*Module: `ai_recruitment_sourcing`*
*   **Purpose:** Finds the top 1% of talent instantly.
*   **Key Features:** 
    *   Hybrid Search (Semantic Vector + Metadata Filter)
    *   Neural Re-ranking (Cross-Encoders)
    *   Diversity-Aware Ranking (Maximal Marginal Relevance)
    *   Agentic Query Expansion

### [Phase 3] Outreach & Engagement Automation
*Module: `ai_recruitment_outreach`*
*   **Purpose:** Scales engagement without sacrificing brand reputation.
*   **Key Features:** 
    *   Stateful Orchestration (LangGraph)
    *   Multi-Agent Personalization (Draft & Critique Loop)
    *   Multi-Channel Waterfall (Email, LinkedIn, SMS)
    *   Autonomous Reply Classification (Interested/Later/No)

### [Phase 4] Client Reporting & Visibility
*Module: `ai_recruitment_reporting`*
*   **Purpose:** Provides transparency and strategic insights to clients.
*   **Key Features:** 
    *   AI Narrative Generator (Executive Summaries)
    *   Decision Intelligence (Risk Detection & Forecasting)
    *   Client Dashboards (Next.js Ready API)
    *   Automated Scheduling (Cronofy/Calendly Integration)

---

##  Tech Stack

| Component | Technology |
| :--- | :--- |
| **Language** | Python 3.10+ |
| **Framework** | FastAPI (Async) |
| **AI Orchestration** | LangGraph, LangChain |
| **LLMs** | OpenAI GPT-4o, GPT-4o-mini |
| **Vector Database** | Pinecone |
| **Primary Database** | PostgreSQL (Relational metadata & Audit logs) |
| **Cache** | Redis (Embedding & Rerank caching) |
| **Monitoring** | Structlog, Prometheus, LangSmith |

---

##  Project Setup

### 1. Prerequisites
* Python 3.10 or higher
* Docker & Docker-Compose
* API Keys for: OpenAI, Pinecone, SendGrid (Optional)

### 2. Scaffolding the Modules
Each phase provides a scaffolding script to generate the directory structure. To initialize the full platform:
```bash
# Clone the repository and run the scaffolding scripts
python scripts/generate_foundation.py
python scripts/generate_sourcing.py
python scripts/generate_outreach.py
python scripts/generate_reporting.py
```

### 3. Installation
```bash
pip install -r requirements.txt
cp .env.example .env
```

### 4. Running the Platform (Dev)
```bash
# Start the API gateway
uvicorn src.api.main:app --reload
```

---

##  Usage Flow

1.  **Ingest:** Upload resumes via `/v1/candidates/ingest`. Data is anonymized and stored.
2.  **Match:** Submit a Job Description via `/v1/sourcing/generate-shortlist`. The engine returns a ranked, diverse shortlist.
3.  **Engage:** Trigger an outreach journey. Review AI drafts via the `/v1/outreach/pending` endpoint.
4.  **Report:** The Monday-morning scheduler runs, generating client narratives and risk alerts accessible via `/v1/portal/dashboard/{job_id}`.

---

##  Security & Compliance

*   **Anonymization:** No candidate PII is sent to LLMs without explicit authorization.
*   **Data Sovereignty:** Original resumes are stored in encrypted buckets; only "Safe Profiles" are used for search.
*   **Auditability:** Every AI decision and human approval is logged in the `audit_logs` table for SOC2 compliance.
*   **Right to be Forgotten:** Integrated `DELETE` endpoints trigger cascading purges across Vector and Relational stores.

---

##  Performance & Scaling

*   **Asynchronous:** All IO-bound operations (API calls, DB writes) use `asyncio`.
*   **Caching:** Redis stores high-cost neural reranking scores to ensure sub-second response times for repeat searches.
*   **Background Tasks:** CPU-heavy tasks (Parsing/Enrichment) are offloaded to background workers to keep the API responsive.

