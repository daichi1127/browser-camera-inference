#!/bin/bash
# YOLOXリポジトリとモデルのダウンロード

set -e

echo "Downloading YOLOX repository..."
if [ ! -d "YOLOX" ]; then
    git clone https://github.com/Megvii-BaseDetection/YOLOX.git
    echo "YOLOX repository cloned successfully!"
else
    echo "YOLOX repository already exists, skipping clone..."
fi

echo "Downloading pre-trained models..."

# YOLOX-Nano (最軽量 - 0.91M params)
if [ ! -f "yolox_nano.pth" ]; then
    echo "Downloading YOLOX-Nano..."
    wget -nc https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_nano.pth
else
    echo "yolox_nano.pth already exists, skipping..."
fi

# YOLOX-S (バランス - 9.0M params) - デフォルト推奨
if [ ! -f "yolox_s.pth" ]; then
    echo "Downloading YOLOX-S..."
    wget -nc https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_s.pth
else
    echo "yolox_s.pth already exists, skipping..."
fi

# YOLOX-M (高精度 - 25.3M params) - オプション
# Uncomment if you need better accuracy
# if [ ! -f "yolox_m.pth" ]; then
#     echo "Downloading YOLOX-M..."
#     wget -nc https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_m.pth
# fi

echo ""
echo "Model download complete!"
echo "Available models:"
ls -lh *.pth 2>/dev/null || echo "No .pth files found yet"
