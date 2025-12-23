# CloudFormation Deployment

AWS CloudFormationを使用してYOLOX Browser Camera Inference システムを自動的にデプロイします。

## 概要

このCloudFormationテンプレートは、以下のリソースを自動的にプロビジョニングします：

- **VPC**: 独立したネットワーク環境
- **パブリックサブネット**: EC2インスタンス用
- **インターネットゲートウェイ**: 外部アクセス用
- **セキュリティグループ**: HTTP(80)、HTTPS(443)、SSH(22)
- **EC2インスタンス**: アプリケーションサーバー
- **Elastic IP**: 固定IPアドレス
- **IAMロール**: CloudWatch監視用

## 前提条件

### 1. AWS CLIのセットアップ

```bash
# AWS CLIのインストール確認
aws --version

# 認証情報設定
aws configure
# AWS Access Key ID: your-access-key
# AWS Secret Access Key: your-secret-key
# Default region name: ap-northeast-1
# Default output format: json
```

### 2. EC2キーペアの作成

```bash
# 新しいキーペアを作成
aws ec2 create-key-pair \
  --key-name yolox-key \
  --query 'KeyMaterial' \
  --output text > yolox-key.pem

# パーミッション設定
chmod 400 yolox-key.pem

# 既存のキーペアを確認
aws ec2 describe-key-pairs --region ap-northeast-1
```

### 3. GitHubリポジトリの準備

```bash
# Gitリポジトリ初期化
git init
git add .
git commit -m "Initial commit"

# GitHubにプッシュ
git remote add origin https://github.com/your-username/browser-camera-inference.git
git push -u origin main
```

**注意**: プライベートリポジトリの場合は、EC2インスタンスにSSHキーを設定するか、パーソナルアクセストークンを使用する必要があります。

## デプロイ手順

### クイックスタート

```bash
cd deployment/cloudformation

./deploy.sh \
  --key-name yolox-key \
  --git-repo https://github.com/your-username/browser-camera-inference.git
```

### カスタマイズデプロイ

```bash
./deploy.sh \
  --stack-name my-yolox-stack \
  --region us-east-1 \
  --key-name yolox-key \
  --instance-type t3.xlarge \
  --model-type yolox-m \
  --git-repo https://github.com/your-username/browser-camera-inference.git
```

### パラメータ

| パラメータ | 説明 | デフォルト | 必須 |
|----------|------|---------|------|
| `--stack-name` | CloudFormationスタック名 | yolox-inference-stack | いいえ |
| `--region` | AWSリージョン | ap-northeast-1 | いいえ |
| `--key-name` | EC2キーペア名 | - | **はい** |
| `--instance-type` | EC2インスタンスタイプ | t3.large | いいえ |
| `--model-type` | YOLOXモデルタイプ | yolox-s | いいえ |
| `--git-repo` | GitリポジトリURL | - | 推奨 |

### インスタンスタイプの選択

| インスタンスタイプ | vCPU | メモリ | 用途 | 月額コスト（参考） |
|------------------|------|--------|------|------------------|
| t3.medium | 2 | 4GB | 開発・テスト | ~$30 |
| t3.large | 2 | 8GB | 推奨（CPU推論） | ~$60 |
| t3.xlarge | 4 | 16GB | 高トラフィック | ~$120 |
| c5.large | 2 | 4GB | 高性能CPU | ~$60 |
| c5.xlarge | 4 | 8GB | 高性能CPU | ~$120 |
| c5.2xlarge | 8 | 16GB | 大規模 | ~$240 |

### モデルタイプの選択

| モデル | パラメータ数 | 精度 | 推論速度 | 推奨用途 |
|-------|------------|------|---------|---------|
| yolox-nano | 0.91M | 低 | 最速 | 低コスト、軽量 |
| yolox-s | 9.0M | 中 | 速い | **推奨（バランス）** |
| yolox-m | 25.3M | 高 | 中速 | 高精度が必要 |

## デプロイ後の確認

### 1. スタック状態の確認

```bash
# スタック詳細確認
aws cloudformation describe-stacks \
  --stack-name yolox-inference-stack \
  --region ap-northeast-1

# 出力値取得
aws cloudformation describe-stacks \
  --stack-name yolox-inference-stack \
  --region ap-northeast-1 \
  --query 'Stacks[0].Outputs'
```

### 2. EC2インスタンスへの接続

```bash
# パブリックIP取得
PUBLIC_IP=$(aws cloudformation describe-stacks \
  --stack-name yolox-inference-stack \
  --region ap-northeast-1 \
  --query 'Stacks[0].Outputs[?OutputKey==`PublicIP`].OutputValue' \
  --output text)

# SSH接続
ssh -i yolox-key.pem ubuntu@$PUBLIC_IP
```

### 3. サービス状態確認

```bash
# アプリケーションサービス状態
sudo systemctl status yolox-inference

# Nginx状態
sudo systemctl status nginx

# ログ確認（リアルタイム）
sudo journalctl -u yolox-inference -f

# セットアップログ確認
sudo cat /var/log/user-data.log
```

### 4. アプリケーションアクセス

```bash
# ブラウザでアクセス
echo "http://$PUBLIC_IP"
```

## トラブルシューティング

### サービスが起動しない

```bash
# セットアップログ確認
ssh -i yolox-key.pem ubuntu@$PUBLIC_IP
sudo cat /var/log/user-data.log

# サービスエラー確認
sudo journalctl -u yolox-inference --no-pager

# 手動でサービス再起動
sudo systemctl restart yolox-inference
```

### モデルダウンロードエラー

```bash
# EC2インスタンスに接続
ssh -i yolox-key.pem ubuntu@$PUBLIC_IP

# 手動でモデルダウンロード
cd /home/ubuntu/browser-camera-inference/models
sudo -u ubuntu bash download_model.sh
```

### Nginxエラー

```bash
# Nginx設定テスト
sudo nginx -t

# Nginxログ確認
sudo tail -f /var/log/nginx/error.log

# Nginx再起動
sudo systemctl restart nginx
```

### セキュリティグループ設定

```bash
# セキュリティグループID取得
SG_ID=$(aws cloudformation describe-stack-resources \
  --stack-name yolox-inference-stack \
  --region ap-northeast-1 \
  --query 'StackResources[?ResourceType==`AWS::EC2::SecurityGroup`].PhysicalResourceId' \
  --output text)

# セキュリティグループルール確認
aws ec2 describe-security-groups \
  --group-ids $SG_ID \
  --region ap-northeast-1
```

## スタックの更新

```bash
# 設定変更後、再度デプロイスクリプト実行
./deploy.sh \
  --key-name yolox-key \
  --instance-type t3.xlarge \
  --model-type yolox-m \
  --git-repo https://github.com/your-username/browser-camera-inference.git

# CloudFormationが自動的に差分を検出して更新
```

## スタックの削除

```bash
# 削除スクリプト実行
./delete.sh --stack-name yolox-inference-stack --region ap-northeast-1

# または手動削除
aws cloudformation delete-stack \
  --stack-name yolox-inference-stack \
  --region ap-northeast-1

# 削除完了待機
aws cloudformation wait stack-delete-complete \
  --stack-name yolox-inference-stack \
  --region ap-northeast-1
```

## コスト最適化

### 1. インスタンススケジューリング

開発環境では、使用しない時間帯にインスタンスを停止：

```bash
# インスタンス停止
aws ec2 stop-instances --instance-ids <instance-id>

# インスタンス起動
aws ec2 start-instances --instance-ids <instance-id>
```

### 2. Spot Instancesの使用

本番環境以外では、Spot Instancesを検討：
- 最大70%のコスト削減
- CloudFormationテンプレートを修正して`SpotOptions`を追加

### 3. リザーブドインスタンス

長期運用の場合：
- 1年または3年契約で最大72%削減
- 使用状況を確認してから購入

## セキュリティのベストプラクティス

### 1. SSH接続制限

```yaml
# infrastructure.yamlのSSHLocationパラメータを自分のIPに制限
SSHLocation: 203.0.113.0/32  # 自分のパブリックIP
```

### 2. HTTPS設定

Let's Encryptで無料SSL証明書を取得：

```bash
# Certbot インストール
sudo apt install certbot python3-certbot-nginx

# SSL証明書取得
sudo certbot --nginx -d your-domain.com
```

### 3. ファイアウォール設定

```bash
# UFW有効化
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

## 監視とアラート

### CloudWatch Logs

```bash
# ログストリーム確認
aws logs describe-log-streams \
  --log-group-name /aws/ec2/yolox-inference

# ログイベント取得
aws logs tail /aws/ec2/yolox-inference --follow
```

### CloudWatch Alarms

CPU使用率やメモリ使用率のアラームを設定：

```bash
aws cloudwatch put-metric-alarm \
  --alarm-name yolox-high-cpu \
  --alarm-description "Alert when CPU exceeds 80%" \
  --metric-name CPUUtilization \
  --namespace AWS/EC2 \
  --statistic Average \
  --period 300 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold
```

## サポート

問題が発生した場合：
1. `/var/log/user-data.log`を確認
2. `sudo journalctl -u yolox-inference`でサービスログを確認
3. GitHubのIssuesで報告

## 参考リンク

- [AWS CloudFormation ユーザーガイド](https://docs.aws.amazon.com/cloudformation/)
- [EC2 インスタンスタイプ](https://aws.amazon.com/ec2/instance-types/)
- [AWS CLI リファレンス](https://docs.aws.amazon.com/cli/)
