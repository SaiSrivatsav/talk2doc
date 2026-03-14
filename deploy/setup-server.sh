#!/usr/bin/env bash
# ============================================================
# Talk 2 Doc — EC2 Server Setup Script
# Run this ONCE on a fresh Ubuntu 22.04/24.04 EC2 instance.
# Usage:  chmod +x setup-server.sh && sudo ./setup-server.sh
# ============================================================
set -euo pipefail

echo "========================================"
echo " Talk 2 Doc — Server Setup"
echo "========================================"

# --- System packages ---
echo "[1/6] Updating system packages..."
apt-get update -y && apt-get upgrade -y

echo "[2/6] Installing Python 3.12, Nginx, Git, Node.js..."
apt-get install -y \
  python3.12 python3.12-venv python3.12-dev \
  nginx git curl unzip

# Install Node.js 20 LTS (for building frontend)
if ! command -v node &> /dev/null; then
  curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
  apt-get install -y nodejs
fi

echo "  Python: $(python3.12 --version)"
echo "  Node:   $(node --version)"
echo "  Nginx:  $(nginx -v 2>&1)"

# --- Clone repo ---
echo "[3/6] Cloning Talk 2 Doc repository..."
DEPLOY_DIR="/home/ubuntu/talk2doc"
if [ -d "$DEPLOY_DIR" ]; then
  echo "  Directory exists — pulling latest..."
  cd "$DEPLOY_DIR" && sudo -u ubuntu git pull
else
  sudo -u ubuntu git clone https://github.com/SaiSrivatsav/talk2doc.git "$DEPLOY_DIR"
fi

# --- Backend setup ---
echo "[4/6] Setting up Python backend..."
cd "$DEPLOY_DIR/backend"
if [ ! -d "venv" ]; then
  sudo -u ubuntu python3.12 -m venv venv
fi
sudo -u ubuntu bash -c "
  source venv/bin/activate
  pip install --upgrade pip
  pip install fastapi uvicorn python-dotenv python-multipart \
    langchain langchain-core langchain-community langchain-aws \
    langchain-pinecone pinecone-client \
    PyMuPDF pdfplumber python-docx boto3
"

# --- Frontend build ---
echo "[5/6] Building React frontend..."
cd "$DEPLOY_DIR/frontend"
sudo -u ubuntu npm ci
sudo -u ubuntu npm run build
echo "  Frontend built → $DEPLOY_DIR/frontend/dist/"

# --- Nginx + Systemd ---
echo "[6/6] Configuring Nginx & systemd service..."

# Nginx site
cp "$DEPLOY_DIR/deploy/nginx-talk2doc.conf" /etc/nginx/sites-available/talk2doc
ln -sf /etc/nginx/sites-available/talk2doc /etc/nginx/sites-enabled/talk2doc
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl restart nginx
systemctl enable nginx

# Systemd service
cp "$DEPLOY_DIR/deploy/talk2doc.service" /etc/systemd/system/talk2doc.service
systemctl daemon-reload
systemctl enable talk2doc

echo ""
echo "========================================"
echo " Setup complete!"
echo "========================================"
echo ""
echo " NEXT STEPS:"
echo "  1. Create your .env file:"
echo "     sudo -u ubuntu cp $DEPLOY_DIR/.env.example $DEPLOY_DIR/.env"
echo "     sudo -u ubuntu nano $DEPLOY_DIR/.env"
echo ""
echo "  2. Add your Pinecone API key (and AWS keys if not using IAM role)"
echo ""
echo "  3. Start the backend:"
echo "     sudo systemctl start talk2doc"
echo "     sudo systemctl status talk2doc"
echo ""
echo "  4. Open http://<your-ec2-public-ip> in your browser"
echo ""
echo "  To view logs:  journalctl -u talk2doc -f"
echo "========================================"
