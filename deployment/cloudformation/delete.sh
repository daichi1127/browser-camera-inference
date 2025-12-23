#!/bin/bash
# CloudFormationスタック削除スクリプト

set -e

# 色付き出力
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}=== YOLOX CloudFormation Stack Deletion ===${NC}"

# デフォルト値
STACK_NAME="yolox-inference-stack"
REGION="ap-northeast-1"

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
    --help)
      echo "Usage: $0 [options]"
      echo ""
      echo "Options:"
      echo "  --stack-name NAME    CloudFormation stack name (default: yolox-inference-stack)"
      echo "  --region REGION      AWS region (default: ap-northeast-1)"
      echo "  --help               Show this help message"
      exit 0
      ;;
    *)
      echo -e "${RED}Unknown option: $1${NC}"
      exit 1
      ;;
  esac
done

# スタック存在確認
if ! aws cloudformation describe-stacks --stack-name "$STACK_NAME" --region "$REGION" &> /dev/null; then
  echo -e "${RED}Error: Stack '$STACK_NAME' not found in region '$REGION'${NC}"
  exit 1
fi

echo "Stack Name: $STACK_NAME"
echo "Region: $REGION"
echo ""
echo -e "${RED}WARNING: This will permanently delete all resources in the stack!${NC}"
read -p "Are you sure you want to delete this stack? (yes/no) " -r
echo

if [[ ! $REPLY == "yes" ]]; then
  echo "Deletion cancelled"
  exit 0
fi

echo -e "${YELLOW}Deleting CloudFormation stack...${NC}"

aws cloudformation delete-stack \
  --stack-name "$STACK_NAME" \
  --region "$REGION"

echo "Waiting for stack deletion to complete..."
aws cloudformation wait stack-delete-complete \
  --stack-name "$STACK_NAME" \
  --region "$REGION"

echo -e "${GREEN}Stack deleted successfully!${NC}"
