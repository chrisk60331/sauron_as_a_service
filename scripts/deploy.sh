#!/bin/bash
set -e

export AWS_PROFILE=personal
AWS_REGION="us-west-2"
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

echo "🔥 Deploying Sauron as a Service to AWS..."

aws ecr create-repository --repository-name sauron-as-a-service --region $AWS_REGION||true
ECR_URL="$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/sauron-as-a-service"


# Login to ECR
echo "🔑 Logging into ECR..."
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com

# Build and push
echo "👁️ Building Sauron image..."
docker build --platform linux/amd64 -t sauron .
docker tag sauron:latest $ECR_URL:latest
docker push $ECR_URL:latest

pushd terraform/live/dev
terraform init
terraform plan -out out.plan
terraform apply out.plan
popd

echo "✅ Deployment complete! The Eye of Sauron watches from the cloud."
