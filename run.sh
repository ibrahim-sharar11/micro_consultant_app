#!/usr/bin/env bash
# Simple run script for the Micro-Consultant app.
# Accessible from other devices on your network.

# Load environment variables from .env if it exists
if [ -f ".env" ]; then
  export $(grep -v '^#' .env | xargs)
fi

# Use --host 0.0.0.0 to allow access from other devices
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
