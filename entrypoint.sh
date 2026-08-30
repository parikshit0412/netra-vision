#!/bin/bash
set -e

# Port configuration (Render assigns $PORT, default to 8501 if not set)
FRONTEND_PORT=${PORT:-8501}
BACKEND_PORT=8000

echo "Starting FastAPI backend internally on port ${BACKEND_PORT}..."
python -m uvicorn app.main:app --host 127.0.0.1 --port ${BACKEND_PORT} &

echo "Starting Streamlit frontend on public port ${FRONTEND_PORT}..."
exec streamlit run streamlit_app.py \
    --server.port ${FRONTEND_PORT} \
    --server.address 0.0.0.0 \
    --server.enableCORS false \
    --server.enableXsrfProtection false \
    --browser.gatherUsageStats false
