#!/bin/bash
# ローカル開発環境セットアップ

set -e

echo "=== YOLOX Browser Camera Inference Setup ==="

# Python仮想環境
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

# 依存関係インストール
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# YOLOXモデルダウンロード
echo "Setting up YOLOX models..."
cd models
bash download_model.sh
cd ..

# 環境変数設定
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cat > .env << EOF
PORT=5000
DEBUG=True
SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(16))")
MODEL_PATH=models/yolox_s.pth
MODEL_TYPE=yolox-s
DEVICE=cpu
CONFIDENCE_THRESHOLD=0.5
NMS_THRESHOLD=0.45
USE_SAGEMAKER=False
EOF
    echo "Created .env file"
else
    echo ".env file already exists, skipping..."
fi

echo ""
echo "=== Setup Complete ==="
echo "To start the server, run:"
echo "  source venv/bin/activate"
echo "  python backend/app.py"
echo ""
echo "Then open http://localhost:5000 in your browser"
