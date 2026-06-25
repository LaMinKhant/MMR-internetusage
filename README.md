# 🌐 Myanmar Internet Usage – Data Pipeline

A production-style **ETL data pipeline** that extracts Myanmar internet usage data from the **World Bank API**, transforms it through a three-layer architecture, and loads it into **PostgreSQL** — orchestrated by **Apache Airflow** and containerized with **Docker**.

---

## 📐 Architecture

```
World Bank API
      │
      ▼
┌─────────────────────────────────────────┐
│           Apache Airflow                │
│                                         │
│  worldbank_extract.py                   │
│  worldbank_transform.py                 │
│  worldbank_mart.py                      │
└─────────────┬───────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│         PostgreSQL (Data Warehouse)     │
│                                         │
│  schema: raw    → landed as-is          │
│  schema: clean  → validated & typed     │
│  schema: mart   → dashboard-ready       │
└─────────────────────────────────────────┘
```

---

## 🗂️ Three-Layer Data Model

| Layer | Schema | Description |
|-------|--------|-------------|
| **Raw** | `raw.*` | API response landed as-is (TEXT columns) |
| **Clean** | `clean.*` | Validated, typed, and enriched data |
| **Mart** | `mart.*` | Aggregated and pivot-ready for dashboards |

---

## ⚙️ Tech Stack

| Tool | Version | Purpose |
|------|---------|---------|
| Apache Airflow | 2.9.1 | Pipeline orchestration |
| PostgreSQL | 15 | Data warehouse |
| pgAdmin | 4 | Database management UI |
| Docker | latest | Containerization |
| Python | 3.12 | DAG logic |

---

## 📊 Data Source

**World Bank Open Data API** — No API key required

| Indicator | Code | Description |
|-----------|------|-------------|
| Internet Users | `IT.NET.USER.ZS` | % of population |
| Mobile Broadband | `IT.MOB.BNDW.P2` | Per 100 people |
| Fixed Broadband | `IT.NET.BBND.P2` | Per 100 people |

---

## 🚀 Quick Start

### Prerequisites
- Docker Desktop
- Docker Compose v2

### 1 · Clone the repository

```bash
git clone https://github.com/LaMinKhant/MMR-internetusage.git
cd MMR-internetusage
```

### 2 · Create environment file

```bash
cp .env.example .env
```

### 3 · Start all services

```bash
docker compose up -d
```

| Service | URL | Credentials |
|---------|-----|-------------|
| Airflow UI | http://localhost:8080 | admin / admin |
| pgAdmin | http://localhost:5050 | admin@local.com / admin |
| PostgreSQL | localhost:5433 | dw_user / dw_pass |

### 4 · Trigger the pipeline

Open Airflow UI → Run DAGs in order:

```
1. worldbank_extract    → loads raw data
2. worldbank_transform  → cleans and validates
3. worldbank_mart       → builds dashboard-ready tables
```

---

## 🗃️ Project Structure

```
MMR-internetusage/
│
├── docker-compose.yml              ← All services
├── .env                            ← Environment variables (not committed)
│
├── airflow/
│   └── dags/
│       ├── worldbank_extract.py    ← Extract → raw layer
│       ├── worldbank_transform.py  ← raw → clean layer
│       └── worldbank_mart.py       ← clean → mart layer
│
└── postgres/
    └── init/
        └── 01_schemas.sql          ← DDL: schemas, tables, indexes, views
```

---

## 📈 Mart Layer – SQL Views

Pre-built analytical views available in `mart` schema:

| View | Description |
|------|-------------|
| `mart.v_internet_trend` | Year-over-year internet usage trend |
| `mart.v_fastest_internet_usage` | Year with highest YoY growth |
| `mart.v_MMR_Internet_users_exceeded` | Milestone years (10%, 30%) |
| `mart.v_10_year_avg_growth_rate` | 10-year CAGR (2008–2019) |

---

## 🏗️ Infrastructure – Self-hosted vs Cloud

This project runs **fully self-hosted** on local machine using Docker Desktop.

| Component | This Project (Self-hosted) | Cloud Equivalent |
|-----------|---------------------------|------------------|
| Airflow | Docker container (local) | AWS MWAA / Cloud Composer |
| PostgreSQL | Docker container (local) | AWS RDS / Cloud SQL / Neon |
| pgAdmin | Docker container (local) | DBeaver Cloud / TablePlus |
| Orchestration | Docker Compose | Kubernetes / ECS |
| Cost | **Free** | $50–$300/month |

> **Why self-hosted?**
> This project is built for learning and portfolio purposes. Docker Desktop provides a production-equivalent environment on a local machine — same tools, same patterns, zero cloud cost.

---

## 🗺️ Full Project Tree

```
MMR-internetusage/
│
├── 📄 docker-compose.yml           ← All services (Airflow + PostgreSQL + pgAdmin)
├── 📄 .env                         ← Credentials (not committed to git)
├── 📄 .gitignore                   ← Excludes .env, logs, cache
├── 📄 README.md                    ← This file
│
├── 📁 airflow/
│   ├── 📁 dags/                    ← Pipeline DAG files
│   │   ├── 🐍 worldbank_extract.py    → Stage 1: API → raw layer
│   │   ├── 🐍 worldbank_transform.py  → Stage 2: raw → clean layer
│   │   └── 🐍 worldbank_mart.py       → Stage 3: clean → mart layer
│   │
│   └── 📁 logs/                    ← Airflow task logs (git ignored)
│
└── 📁 postgres/
    └── 📁 init/
        └── 📄 01_schemas.sql       ← DDL: schemas, tables, indexes, views
                                       Auto-runs on first container start
```

---

## 🔄 Pipeline Flow

```
┌─────────────────────────────────────────────────────────┐
│                    Docker Network                        │
│                                                         │
│  ┌─────────────────┐      ┌──────────────────────────┐  │
│  │  Airflow        │      │  PostgreSQL (myanmar_dw) │  │
│  │  ─────────      │      │  ──────────────────────  │  │
│  │  Scheduler  ────┼─────▶│  raw.wb_indicators       │  │
│  │  Webserver  ────┼─────▶│  clean.wb_indicators     │  │
│  │  :8080          │      │  mart.myanmar_internet_  │  │
│  └─────────────────┘      │       trends             │  │
│                           │  mart.v_internet_trend   │  │
│  ┌─────────────────┐      │  mart.v_yoy_max    …     │  │
│  │  pgAdmin :5050  │─────▶│                          │  │
│  └─────────────────┘      └──────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

---

**Why three schemas?**
Each layer serves a different purpose and audience. Raw data is never lost — if transform logic changes, we reprocess from raw without re-calling the API.

**Why separate DAGs?**
Each pipeline stage fails independently. If transform fails, extract data is safe. Each stage can also run on its own schedule.

**Why TEXT in raw layer?**
The raw layer must never fail to load. Type errors are handled in the transform stage where bad rows are logged and skipped.
