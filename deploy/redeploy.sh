#!/usr/bin/env bash
# ============================================================
# Talk 2 Doc — Re-deploy Script
# Run this to pull latest code and restart services.
# Usage:  chmod +x redeploy.sh && ./redeploy.sh
# ============================================================
set -euo pipefail

DEPLOY_DIR="/home/ubuntu/talk2doc"

echo "=== Pulling latest code ==="
cd "$DEPLOY_DIR"
git pull

echo "=== Updating backend dependencies ==="
cd "$DEPLOY_DIR/backend"
source venv/bin/activate
pip install -q --upgrade pip
pip install -q fastapi uvicorn python-dotenv python-multipart \
  langchain langchain-core langchain-community langchain-aws \
  langchain-pinecone pinecone-client \
  PyMuPDF pdfplumber python-docx boto3

echo "=== Rebuilding frontend ==="
cd "$DEPLOY_DIR/frontend"
npm ci
npm run build

echo "=== Restarting backend service ==="
sudo systemctl restart talk2doc

echo "=== Done! ==="
sudo systemctl status talk2doc --no-pager
