#!/bin/bash

# Text2SQL Deployment Script for AWS
set -e

# Configuration
AWS_REGION=${AWS_REGION:-"us-east-1"}
STACK_NAME=${STACK_NAME:-"text2sql-stack"}
ECR_REPO_NAME="text2sql-repo"
IMAGE_TAG=${IMAGE_TAG:-"latest"}

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

echo_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

echo_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if required environment variables are set
check_environment() {
    echo_info "Checking environment variables..."
    
    if [ -z "$GOOGLE_API_KEY" ]; then
        echo_error "GOOGLE_API_KEY environment variable is required"
        exit 1
    fi
    
    if [ -z "$VPC_ID" ]; then
        echo_error "VPC_ID environment variable is required"
        exit 1
    fi
    
    if [ -z "$SUBNET_IDS" ]; then
        echo_error "SUBNET_IDS environment variable is required (comma-separated)"
        exit 1
    fi
    
    echo_info "Environment variables check passed"
}

# Check if AWS CLI is installed and configured
check_aws_cli() {
    echo_info "Checking AWS CLI..."
    
    if ! command -v aws &> /dev/null; then
        echo_error "AWS CLI is not installed"
        exit 1
    fi
    
    if ! aws sts get-caller-identity &> /dev/null; then
        echo_error "AWS CLI is not configured or credentials are invalid"
        exit 1
    fi
    
    echo_info "AWS CLI check passed"
}

# Get AWS account ID
get_account_id() {
    AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
    echo_info "AWS Account ID: $AWS_ACCOUNT_ID"
}

# Create ECR repository if it doesn't exist
create_ecr_repo() {
    echo_info "Creating ECR repository if it doesn't exist..."
    
    if ! aws ecr describe-repositories --repository-names $ECR_REPO_NAME --region $AWS_REGION &> /dev/null; then
        aws ecr create-repository --repository-name $ECR_REPO_NAME --region $AWS_REGION
        echo_info "ECR repository created: $ECR_REPO_NAME"
    else
        echo_info "ECR repository already exists: $ECR_REPO_NAME"
    fi
}

# Build and push Docker image
build_and_push_image() {
    echo_info "Building and pushing Docker image..."
    
    # Get ECR login token
    aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com
    
    # Build image
    docker build -t $ECR_REPO_NAME .
    
    # Tag image
    docker tag $ECR_REPO_NAME:latest $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO_NAME:$IMAGE_TAG
    
    # Push image
    docker push $AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com/$ECR_REPO_NAME:$IMAGE_TAG
    
    echo_info "Docker image pushed successfully"
}

# Deploy CloudFormation stack
deploy_stack() {
    echo_info "Deploying CloudFormation stack..."
    
    # Convert comma-separated subnet IDs to CloudFormation parameter format
    SUBNET_PARAMS=$(echo $SUBNET_IDS | sed 's/,/\\,/g')
    
    # Deploy stack
    aws cloudformation deploy \
        --template-file cloudformation-template.yaml \
        --stack-name $STACK_NAME \
        --region $AWS_REGION \
        --capabilities CAPABILITY_NAMED_IAM \
        --parameter-overrides \
            GoogleApiKey=$GOOGLE_API_KEY \
            VpcId=$VPC_ID \
            SubnetIds=$SUBNET_PARAMS \
            CertificateArn=${CERTIFICATE_ARN:-""}
    
    echo_info "CloudFormation stack deployed successfully"
}

# Get stack outputs
get_stack_outputs() {
    echo_info "Getting stack outputs..."
    
    SERVICE_URL=$(aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --region $AWS_REGION \
        --query 'Stacks[0].Outputs[?OutputKey==`ServiceURL`].OutputValue' \
        --output text)
    
    ECR_URI=$(aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --region $AWS_REGION \
        --query 'Stacks[0].Outputs[?OutputKey==`ECRRepositoryURI`].OutputValue' \
        --output text)
    
    echo_info "Service URL: $SERVICE_URL"
    echo_info "ECR Repository URI: $ECR_URI"
    
    # Test the service
    echo_info "Testing the service..."
    sleep 60  # Wait for service to be ready
    
    if curl -f "$SERVICE_URL/health" &> /dev/null; then
        echo_info "Service is healthy and responding"
    else
        echo_warn "Service might not be ready yet. Check the ECS service status."
    fi
}

# Main deployment function
main() {
    echo_info "Starting Text2SQL deployment to AWS..."
    
    check_environment
    check_aws_cli
    get_account_id
    create_ecr_repo
    build_and_push_image
    deploy_stack
    get_stack_outputs
    
    echo_info "Deployment completed successfully!"
    echo_info "Service URL: $SERVICE_URL"
    echo_info "API Documentation: $SERVICE_URL/docs"
}

# Run main function
main "$@"
