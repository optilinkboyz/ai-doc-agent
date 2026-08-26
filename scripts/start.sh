#!/bin/bash

pkill -f "uvicorn backend.app.main:app" 2>/dev/null

source venv/bin/activate

uvicorn backend.app.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --reload
