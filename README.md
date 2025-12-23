# YOLOX Browser Camera Inference

リアルタイムブラウザカメラ物体検出システム - Chromeブラウザからカメラストリーミングデータを取得し、YOLOXでリアルタイム物体検出を実行します。

## 特徴

- **リアルタイム推論**: WebSocketによる低レイテンシー通信
- **ブラウザベース**: インストール不要、Chromeブラウザで動作
- **YOLOX**: 高精度な物体検出（COCO 80クラス対応）
- **カスタマイズ可能**: FPS制限、信頼度閾値、モデル選択
- **AWS対応**: EC2、SageMakerへの簡単デプロイ

## デモ

![Demo](docs/demo.gif)

## アーキテクチャ

```
Browser (Chrome) ─── WebSocket ─── Flask-SocketIO Server ─── YOLOX Model
     ↓                                                              ↓
  Camera Stream                                              Object Detection
     ↓                                                              ↓
  Canvas Capture                                           Bounding Boxes
     ↓                                                              ↓
  Base64 Encode  ←─────── WebSocket Response ───────  Detection Results
```

## 必要環境

- Python 3.8+
- Google Chrome / Chromium
- Webカメラ
- (オプション) CUDA対応GPU

## セットアップ

### 1. クイックスタート

```bash
# セットアップスクリプト実行
bash setup.sh

# 仮想環境有効化
source venv/bin/activate

# サーバー起動
python backend/app.py
```

ブラウザで `http://localhost:5000` にアクセス

### 2. 手動セットアップ

```bash
# 仮想環境作成
python3 -m venv venv
source venv/bin/activate

# 依存関係インストール
pip install -r requirements.txt

# YOLOXモデルダウンロード
cd models
bash download_model.sh
cd ..

# 環境変数設定
cp .env.example .env
# .envファイルを編集

# サーバー起動
python backend/app.py
```

## 使い方

1. **カメラ選択**: ドロップダウンから使用するカメラを選択
2. **設定調整**:
   - FPS制限: 送信フレームレート（1-30fps）
   - 信頼度閾値: 検出の最小信頼度（0.1-1.0）
3. **カメラ開始**: ボタンをクリックしてストリーミング開始
4. **リアルタイム検出**: バウンディングボックスとラベルが表示されます

## 設定

`.env` ファイルで設定をカスタマイズ:

```bash
# サーバー設定
PORT=5000
DEBUG=True
SECRET_KEY=your-secret-key

# モデル設定
MODEL_TYPE=yolox-s          # yolox-nano, yolox-s, yolox-m, yolox-l, yolox-x
MODEL_PATH=models/yolox_s.pth
DEVICE=cpu                  # cpu or cuda
CONFIDENCE_THRESHOLD=0.5
NMS_THRESHOLD=0.45

# SageMaker設定（Phase 3）
USE_SAGEMAKER=False
SAGEMAKER_ENDPOINT=
```

## モデル選択

| モデル | パラメータ数 | 精度 (mAP) | 速度 | 推奨用途 |
|--------|------------|-----------|------|---------|
| yolox-nano | 0.91M | 25.8 | 最速 | CPU環境、エッジデバイス |
| yolox-s | 9.0M | 40.5 | 速い | **デフォルト推奨** |
| yolox-m | 25.3M | 46.9 | 中速 | 高精度が必要な場合 |
| yolox-l | 54.2M | 49.7 | 遅い | GPU推奨 |
| yolox-x | 99.1M | 51.1 | 最遅 | 最高精度 |

モデル変更:
```bash
# .envファイルを編集
MODEL_TYPE=yolox-nano
MODEL_PATH=models/yolox_nano.pth

# または
MODEL_TYPE=yolox-m
MODEL_PATH=models/yolox_m.pth
```

## パフォーマンス最適化

### CPU環境
```bash
MODEL_TYPE=yolox-nano
DEVICE=cpu
```
- 推論時間: 200-500ms/フレーム
- 推奨FPS: 5-10fps

### GPU環境 (CUDA)
```bash
MODEL_TYPE=yolox-s
DEVICE=cuda
```
- 推論時間: 20-50ms/フレーム
- 推奨FPS: 15-30fps

### フロントエンド最適化
- 解像度: 640x480推奨（高解像度は転送量増加）
- JPEG品質: 70-85%（camera.js内で調整可）
- FPS制限: ネットワーク帯域に応じて調整

## AWSデプロイ

### CloudFormationによる自動デプロイ（推奨）

AWS CloudFormationを使用して、インフラストラクチャを自動的にプロビジョニングしてデプロイします。

#### 前提条件

1. AWS CLIのインストールと設定
```bash
# AWS CLIインストール確認
aws --version

# 認証情報設定
aws configure
```

2. EC2キーペアの作成
```bash
# AWSコンソールでキーペアを作成、または
aws ec2 create-key-pair --key-name yolox-key --query 'KeyMaterial' --output text > yolox-key.pem
chmod 400 yolox-key.pem
```

3. GitHubリポジトリの作成（パブリックまたはプライベート）
```bash
# リポジトリにコードをプッシュ
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/your-username/browser-camera-inference.git
git push -u origin main
```

#### デプロイ手順

```bash
# デプロイスクリプト実行
cd deployment/cloudformation

# 基本的なデプロイ
./deploy.sh \
  --key-name yolox-key \
  --region ap-northeast-1 \
  --git-repo https://github.com/your-username/browser-camera-inference.git

# カスタマイズしたデプロイ
./deploy.sh \
  --key-name yolox-key \
  --region us-east-1 \
  --instance-type t3.xlarge \
  --model-type yolox-m \
  --stack-name my-yolox-stack \
  --git-repo https://github.com/your-username/browser-camera-inference.git
```

#### デプロイオプション

| オプション | 説明 | デフォルト値 |
|-----------|------|------------|
| `--stack-name` | CloudFormationスタック名 | yolox-inference-stack |
| `--region` | AWSリージョン | ap-northeast-1 |
| `--key-name` | EC2キーペア名 | **必須** |
| `--instance-type` | EC2インスタンスタイプ | t3.large |
| `--model-type` | YOLOXモデル (nano/s/m) | yolox-s |
| `--git-repo` | GitリポジトリURL | オプション |

#### デプロイ後の確認

```bash
# スタック状態確認
aws cloudformation describe-stacks --stack-name yolox-inference-stack --region ap-northeast-1

# EC2インスタンスにSSH接続
ssh -i yolox-key.pem ubuntu@<public-ip>

# サービス状態確認
sudo systemctl status yolox-inference

# ログ確認
sudo journalctl -u yolox-inference -f
```

ブラウザで `http://<public-ip>` にアクセス

#### スタック削除

```bash
# 削除スクリプト実行
cd deployment/cloudformation
./delete.sh --stack-name yolox-inference-stack --region ap-northeast-1
```

### 手動EC2デプロイ

CloudFormationを使わずに手動でデプロイする場合：

```bash
# EC2インスタンス起動（AWSコンソールまたはCLI）
# - Ubuntu 22.04 LTS
# - t3.large (CPU推奨)
# - セキュリティグループ: SSH(22), HTTP(80)

# SSH接続
ssh -i your-key.pem ubuntu@<ec2-ip>

# リポジトリクローン
git clone https://github.com/your-username/browser-camera-inference.git
cd browser-camera-inference

# セットアップ
bash setup.sh

# Nginxリバースプロキシ設定（オプション）
sudo apt install nginx
# Nginx設定ファイルを作成（ポート80 → 5000転送）

# サーバー起動
source venv/bin/activate
python backend/app.py
```

### SageMakerデプロイ（Phase 3 - 高度な機能）

将来的にSageMakerエンドポイントを使用する場合：

```bash
# requirements.txtのコメントを解除
# boto3>=1.42.0
# sagemaker>=3.3.0

# モデルパッケージング
cd models
tar -czf yolox-model.tar.gz yolox_s.pth
aws s3 cp yolox-model.tar.gz s3://your-bucket/models/

# エンドポイントデプロイ
python deployment/sagemaker/deploy_endpoint.py

# .envファイル更新
USE_SAGEMAKER=True
SAGEMAKER_ENDPOINT=yolox-realtime-inference
```

## トラブルシューティング

### カメラアクセスエラー
- ブラウザのカメラ権限を確認
- HTTPSまたはlocalhostでアクセス（HTTP不可）

### WebSocket接続失敗
- サーバーが起動しているか確認: `python backend/app.py`
- ファイアウォール設定確認
- ブラウザコンソールでエラー確認

### 推論が遅い
```bash
# 軽量モデルに変更
MODEL_TYPE=yolox-nano

# FPS制限
# UIで5-10fpsに設定

# GPU使用（CUDA利用可能な場合）
DEVICE=cuda
```

### メモリ不足
```bash
# より小さいモデルを使用
MODEL_TYPE=yolox-nano

# または入力解像度を下げる（camera.js編集）
```

## 検出可能なオブジェクト（COCO 80クラス）

person, bicycle, car, motorcycle, airplane, bus, train, truck, boat, traffic light, fire hydrant, stop sign, parking meter, bench, bird, cat, dog, horse, sheep, cow, elephant, bear, zebra, giraffe, backpack, umbrella, handbag, tie, suitcase, frisbee, skis, snowboard, sports ball, kite, baseball bat, baseball glove, skateboard, surfboard, tennis racket, bottle, wine glass, cup, fork, knife, spoon, bowl, banana, apple, sandwich, orange, broccoli, carrot, hot dog, pizza, donut, cake, chair, couch, potted plant, bed, dining table, toilet, tv, laptop, mouse, remote, keyboard, cell phone, microwave, oven, toaster, sink, refrigerator, book, clock, vase, scissors, teddy bear, hair drier, toothbrush

## プロジェクト構造

```
browser-camera-inference/
├── backend/                    # Pythonバックエンド
│   ├── app.py                 # WebSocketサーバー
│   ├── config.py              # 設定管理
│   ├── models/                # 推論エンジン
│   │   ├── __init__.py
│   │   └── yolox_inference.py
│   └── utils/                 # ユーティリティ
│       ├── __init__.py
│       ├── image_processing.py
│       └── logger.py
├── frontend/                  # HTML/CSS/JS
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       ├── camera.js          # カメラキャプチャ
│       ├── websocket.js       # WebSocket通信
│       └── renderer.js        # 検出結果描画
├── models/                    # YOLOXモデル
│   ├── YOLOX/                # YOLOXリポジトリ（自動ダウンロード）
│   ├── download_model.sh     # モデルダウンロードスクリプト
│   ├── README.md
│   └── *.pth                 # 学習済みモデル
├── deployment/                # デプロイスクリプト
│   ├── cloudformation/       # CloudFormationデプロイ
│   │   ├── infrastructure.yaml
│   │   ├── deploy.sh
│   │   └── delete.sh
│   └── sagemaker/           # SageMaker（Phase 3）
│       ├── inference.py
│       └── deploy_endpoint.py
├── requirements.txt          # Python依存関係
├── setup.sh                  # ローカルセットアップスクリプト
├── .env.example             # 環境変数テンプレート
├── .gitignore
└── README.md
```

## 技術スタック

- **フロントエンド**: HTML5, JavaScript, WebSocket (Socket.IO)
- **バックエンド**: Python, Flask, Flask-SocketIO
- **ML**: PyTorch, YOLOX
- **AWS**: EC2, SageMaker (オプション)

## ライセンス

MIT License

## 参考文献

- [YOLOX GitHub](https://github.com/Megvii-BaseDetection/YOLOX)
- [YOLOX Paper](https://arxiv.org/abs/2107.08430)
- [COCO Dataset](https://cocodataset.org/)

## 貢献

プルリクエスト歓迎！

## サポート

問題が発生した場合は、GitHubのIssuesで報告してください。
