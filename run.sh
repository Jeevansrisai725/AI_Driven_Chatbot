#!/bin/bash

# Start the FastAPI backend
echo "Starting FastAPI backend..."
uvicorn backend.main:app --reload --port 8000 &

# Wait for backend to start
sleep 5

# Start the Streamlit frontend
echo "Starting Streamlit frontend..."
streamlit run frontend/app.py --server.port 8501

# Kill background processes when script is terminated
trap "trap - SIGTERM && kill -- -$$" SIGINT SIGTERM EXIT