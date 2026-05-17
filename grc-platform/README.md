# GRC Agentic AI Platform

An autonomous AI-powered Governance, Risk, and Compliance (GRC) automation platform inspired by [CISO Assistant](https://github.com/intuitem/ciso-assistant-community).

## Overview

This platform automates compliance operations for:
- **ISO 27001:2022** - Information Security Management
- **ISR** - Information Security Regulations
- **GDPR** - General Data Protection Regulation
- **PCI DSS v4.0.1** - Payment Card Industry Data Security Standard
- **Business Continuity Management (BCM)**

## Key Features

### 1. Framework Storage & Update Management
- Secure database storing normalized control frameworks
- Automated detection of framework changes via semantic diff
- Version-controlled control library with traceability

### 2. Audit Management
- Internal/external audit gap analysis
- Corrective action recommendations (CAPA)
- Audit workflow engine with finding lifecycle management

### 3. Interactive Dashboard
- Real-time compliance posture visualization
- Gap backlog tracking with status buckets
- Audit timeline (30/60/90 days) and historical performance
- KPIs: % controls compliant, MTTR, overdue remediation, recurring findings

### 4. Environment Scanning & Gap Analysis
- Integration with SIEM, EDR, CSPM, IAM, vulnerability scanners
- Mapping of technical findings to ISO/NIST/ICS/PCI/GDPR controls
- Risk-based prioritization scoring

### 5. Proactive Action Recommendations
- ML-powered prediction of potential compliance issues
- Preventive task generation before deadlines
- Pre-audit readiness packs

### 6. User Interaction
- Conversational AI assistant for compliance queries
- Natural language report generation (PDF/Word/JSON)
- Role-based access with cited evidence

### 7. Compliance Timeline Management
- Automated reminders and notifications
- Calendar view of audits and compliance deadlines
- Dependency graph for control testing workflows

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (React + TS)                     │
│         Dashboard | Reports | Assistant | Timeline           │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                  API Gateway (FastAPI)                       │
│              Auth | RBAC | Rate Limiting                     │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Agent Orchestrator                         │
│   ┌─────────┬─────────┬─────────┬─────────┬─────────────┐   │
│   │Collector│Normalizer│ Mapper  │Assessor │ Predictor   │   │
│   └─────────┴─────────┴─────────┴─────────┴─────────────┘   │
│   ┌─────────┬─────────┬─────────┬─────────────────────────┐ │
│   │ Planner │Reporter │Assistant│ Scanner Ingestion       │ │
│   └─────────┴─────────┴─────────┴─────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│  PostgreSQL   │    │    Neo4j      │    │  OpenSearch   │
│  (Relational) │    │   (Graph)     │    │   (Search)    │
└───────────────┘    └───────────────┘    └───────────────┘
```

## Tech Stack

- **Frontend:** React + TypeScript + Tailwind CSS + ECharts
- **Backend:** FastAPI (Python) + pydantic
- **Agent Runtime:** Temporal/Celery + Redis
- **Databases:** PostgreSQL, Neo4j, OpenSearch
- **ML/AI:** LLM for reasoning, XGBoost for risk prediction
- **Security:** OIDC/SAML SSO, RBAC/ABAC, KMS encryption

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+
- Node.js 18+

### Installation

```bash
# Clone the repository
cd grc-platform

# Start all services with Docker Compose
docker-compose up -d

# Initialize the database
docker-compose exec backend python -m app.core.init_db

# Access the dashboard
open http://localhost:3000
```

## Project Structure

```
grc-platform/
├── backend/
│   ├── app/
│   │   ├── api/          # REST API endpoints
│   │   ├── core/         # Configuration, security, DB
│   │   ├── models/       # SQLAlchemy models
│   │   ├── services/     # Business logic
│   │   ├── agents/       # AI agent implementations
│   │   ├── integrations/ # External connectors
│   │   └── ml/           # ML models & predictors
│   └── tests/
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── pages/        # Dashboard pages
│   │   ├── hooks/        # Custom hooks
│   │   ├── services/     # API clients
│   │   └── utils/        # Utilities
│   └── public/
├── docs/                 # Documentation
├── scripts/              # Setup & utility scripts
└── docker/               # Docker configurations
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/frameworks/sync` | POST | Sync framework updates |
| `/frameworks/{id}/versions` | GET | Get framework versions |
| `/audits` | POST | Create new audit |
| `/audits/{id}/run-gap-analysis` | POST | Execute gap analysis |
| `/findings` | GET | List findings with filters |
| `/actions/recommend` | POST | Get corrective action recommendations |
| `/dashboard/compliance-overview` | GET | Get compliance dashboard data |
| `/assistant/query` | POST | Query AI assistant |

## Supported Integrations

- **Identity:** Active Directory, Entra ID, Okta
- **Cloud:** AWS, Azure, GCP
- **Security Tools:** Splunk, CrowdStrike, Qualys, Nessus
- **Ticketing:** Jira, ServiceNow
- **Documents:** SharePoint, Confluence

## License

MIT License - See LICENSE file for details.

## Contributing

We welcome contributions! Please read our contributing guidelines before submitting PRs.
