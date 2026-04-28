#!/bin/bash
set -e

echo "================================================"
echo "  AI Fitness Platform - Starting Up"
echo "================================================"

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "Docker not found. Install from: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check .env
if [ ! -f ".env" ]; then
    echo "Creating .env from template..."
    cp .env.example .env
    echo ""
    echo "IMPORTANT: Open .env and add your API keys, then run ./start.sh again."
    echo "  - OPENAI_API_KEY  (from platform.openai.com)"
    echo "  - OR GROQ_API_KEY (free at console.groq.com)"
    exit 1
fi

# Create placeholder video files
mkdir -p videos
for v in workout diet motivation; do
    [ ! -f "videos/${v}.mp4" ] && touch "videos/${v}.mp4"
done

mkdir -p models

echo "Starting Docker services..."
docker-compose up -d --build

echo "Waiting for services to be healthy (60s)..."
sleep 20

# Wait for FastAPI
echo -n "Waiting for FastAPI"
for i in {1..30}; do
    if curl -sf http://localhost:8000/health > /dev/null 2>&1; then
        echo " OK"
        break
    fi
    sleep 2
    echo -n "."
done

# Run RAG ingestion
echo "Running RAG ingestion..."
docker-compose exec -T fastapi python -m backend.rag.ingest || echo "(Ingestion skipped - may need API keys)"

echo ""
echo "================================================"
echo "  All services running!"
echo "================================================"
echo ""
echo "  Streamlit UI  :  http://localhost:8501"
echo "  FastAPI Docs  :  http://localhost:8000/docs"
echo "  Qdrant UI     :  http://localhost:6333/dashboard"
echo "  n8n           :  http://localhost:5678  (admin/admin123)"
echo ""
echo "  Stop:  docker-compose down"
echo "  Logs:  docker-compose logs -f fastapi"
echo "================================================"
