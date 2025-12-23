#!/bin/bash
# CloudFormationスタックデプロイスクリプト

set -e

# 色付き出力
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== YOLOX CloudFormation Deployment ===${NC}"

# デフォルト値
STACK_NAME="yolox-inference-stack"
REGION="ap-northeast-1"
KEY_NAME=""
INSTANCE_TYPE="t3.large"
MODEL_TYPE="yolox-s"
GIT_REPO_URL=""

# パラメータ解析
while [[ $# -gt 0 ]]; do
  case $1 in
    --stack-name)
      STACK_NAME="$2"
      shift 2
      ;;
    --region)
      REGION="$2"
      shift 2
      ;;
    --key-name)
      KEY_NAME="$2"
      shift 2
      ;;
    --instance-type)
      INSTANCE_TYPE="$2"
      shift 2
      ;;
    --model-type)
      MODEL_TYPE="$2"
      shift 2
      ;;
    --git-repo)
      GIT_REPO_URL="$2"
      shift 2
      ;;
    --help)
      echo "Usage: $0 [options]"
      echo ""
      echo "Options:"
      echo "  --stack-name NAME        CloudFormation stack name (default: yolox-inference-stack)"
      echo "  --region REGION          AWS region (default: ap-northeast-1)"
      echo "  --key-name NAME          EC2 key pair name (required)"
      echo "  --instance-type TYPE     EC2 instance type (default: t3.large)"
      echo "  --model-type TYPE        YOLOX model type: yolox-nano|yolox-s|yolox-m (default: yolox-s)"
      echo "  --git-repo URL           Git repository URL (optional)"
      echo "  --help                   Show this help message"
      exit 0
      ;;
    *)
      echo -e "${RED}Unknown option: $1${NC}"
      exit 1
      ;;
  esac
done

# 必須パラメータチェック
if [ -z "$KEY_NAME" ]; then
  echo -e "${RED}Error: --key-name is required${NC}"
  echo "Run with --help for usage information"
  exit 1
fi

# AWS CLIインストール確認
if ! command -v aws &> /dev/null; then
  echo -e "${RED}Error: AWS CLI is not installed${NC}"
  echo "Install: https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html"
  exit 1
fi

# AWS認証確認
if ! aws sts get-caller-identity &> /dev/null; then
  echo -e "${RED}Error: AWS credentials not configured${NC}"
  echo "Run: aws configure"
  exit 1
fi

echo -e "${YELLOW}Configuration:${NC}"
echo "  Stack Name: $STACK_NAME"
echo "  Region: $REGION"
echo "  Key Name: $KEY_NAME"
echo "  Instance Type: $INSTANCE_TYPE"
echo "  Model Type: $MODEL_TYPE"
echo "  Git Repo: ${GIT_REPO_URL:-Not specified (manual deployment required)}"
echo ""

read -p "Continue deployment? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
  echo "Deployment cancelled"
  exit 0
fi

# CloudFormationテンプレートパス
TEMPLATE_FILE="$(dirname "$0")/infrastructure.yaml"

if [ ! -f "$TEMPLATE_FILE" ]; then
  echo -e "${RED}Error: Template file not found: $TEMPLATE_FILE${NC}"
  exit 1
fi

echo -e "${GREEN}Deploying CloudFormation stack...${NC}"

# パラメータ構築
PARAMETERS=(
  "ParameterKey=KeyName,ParameterValue=$KEY_NAME"
  "ParameterKey=InstanceType,ParameterValue=$INSTANCE_TYPE"
  "ParameterKey=ModelType,ParameterValue=$MODEL_TYPE"
)

if [ ! -z "$GIT_REPO_URL" ]; then
  PARAMETERS+=("ParameterKey=GitRepositoryUrl,ParameterValue=$GIT_REPO_URL")
fi

# スタック作成/更新
if aws cloudformation describe-stacks --stack-name "$STACK_NAME" --region "$REGION" &> /dev/null; then
  echo "Stack exists, updating..."
  aws cloudformation update-stack \
    --stack-name "$STACK_NAME" \
    --region "$REGION" \
    --template-body "file://$TEMPLATE_FILE" \
    --parameters "${PARAMETERS[@]}" \
    --capabilities CAPABILITY_IAM

  echo "Waiting for stack update to complete..."
  aws cloudformation wait stack-update-complete \
    --stack-name "$STACK_NAME" \
    --region "$REGION"
else
  echo "Creating new stack..."
  aws cloudformation create-stack \
    --stack-name "$STACK_NAME" \
    --region "$REGION" \
    --template-body "file://$TEMPLATE_FILE" \
    --parameters "${PARAMETERS[@]}" \
    --capabilities CAPABILITY_IAM

  echo "Waiting for stack creation to complete (this may take 5-10 minutes)..."
  aws cloudformation wait stack-create-complete \
    --stack-name "$STACK_NAME" \
    --region "$REGION"
fi

# 出力取得
echo ""
echo -e "${GREEN}=== Deployment Complete ===${NC}"
echo ""

PUBLIC_IP=$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --region "$REGION" \
  --query 'Stacks[0].Outputs[?OutputKey==`PublicIP`].OutputValue' \
  --output text)

SERVER_URL=$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --region "$REGION" \
  --query 'Stacks[0].Outputs[?OutputKey==`ServerURL`].OutputValue' \
  --output text)

SSH_CMD=$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --region "$REGION" \
  --query 'Stacks[0].Outputs[?OutputKey==`SSHCommand`].OutputValue' \
  --output text)

echo "Public IP: $PUBLIC_IP"
echo "Server URL: $SERVER_URL"
echo "SSH Command: $SSH_CMD"
echo ""
echo -e "${YELLOW}Note: It may take a few minutes for the application to fully start.${NC}"
echo "Check status: ssh -i $KEY_NAME.pem ubuntu@$PUBLIC_IP 'sudo systemctl status yolox-inference'"
echo ""
echo "Access the application at: $SERVER_URL"
