#!/bin/bash
set -e

# Start API in background
uvicorn src.api:app --host 0.0.0.0 --port 8000 &

# Wait for API to be ready
echo "Waiting for API to start..."
until curl -s http://localhost:8000/health > /dev/null 2>&1; do
    sleep 2
done
echo "API is ready!"

# Start frontend in foreground
export API_URL="http://localhost:8000"
export FLASK_APP="src.frontend:app"
python -m flask run --host=0.0.0.0 --port=9000
