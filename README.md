# AI Fitness Orchestrator 🏋️

Multi-agent fitness platform with RAG, Egyptian Arabic fine-tuning, video generation, and automated weekly plans.

## Architecture

```
User (Streamlit)  ──►  FastAPI  ──►  LangGraph Agent Graph
                                          │
                          ┌───────────────┼───────────────┐
                          │               │               │
                    Supervisor       RAG Retrieval    (routes to)
                          │               │               │
                    ┌─────┴─────┐         │          ┌────┴────┐
                 Fitness     Nutrition  Qdrant     Motivation  RAG
                 Agent        Agent    (BGE-M3)    Agent      Answer
                (GPT-4o)   (GPT-3.5)           (Llama 3B)
                          │
                    PostgreSQL + Redis + Celery
```

## Quick Start

### Step 1 — Prerequisites
- Docker Desktop: https://www.docker.com/products/docker-desktop
- Git: https://git-scm.com

### Step 2 — Clone & Configure
```bash
git clone <your-repo-url>
cd ai-fitness-platform
cp .env.example .env
```

Open `.env` and set at minimum ONE of:
- `OPENAI_API_KEY` from https://platform.openai.com
- `GROQ_API_KEY` (FREE) from https://console.groq.com

### Step 3 — Launch
```bash
chmod +x start.sh
./start.sh
```

### Step 4 — Open
- **Streamlit UI**: http://localhost:8501
- **API Docs**: http://localhost:8000/docs
- **Qdrant**: http://localhost:6333/dashboard
- **n8n**: http://localhost:5678 (admin/admin123)

## Import n8n Workflow
1. Open http://localhost:5678
2. Settings → Import from File → select `n8n/workflow.json`
3. Activate the workflow

## Fine-Tune on Google Colab
1. Run: `python finetuning/prepare_dataset.py`
2. Upload `finetuning/fitness_arabic_dataset.jsonl` to Colab
3. Copy the `COLAB_CODE` from `prepare_dataset.py` into Colab cells
4. Runtime → Change runtime type → T4 GPU → Run All
5. Download `motivation_ar.gguf` → place in `models/`

## Services
| Service    | Port | Purpose              |
|------------|------|----------------------|
| Streamlit  | 8501 | User interface       |
| FastAPI    | 8000 | API backend          |
| PostgreSQL | 5432 | Main database        |
| Qdrant     | 6333 | Vector search (RAG)  |
| Redis      | 6379 | Celery task queue    |
| n8n        | 5678 | Weekly automation    |

## Stop
```bash
docker-compose down
```

## Wipe all data
```bash
docker-compose down -v
```
