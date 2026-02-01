#!/bin/bash

# Color codes for prettier output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== Marketing Feed Tool Cloud Deployer ===${NC}"

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}Error: Google Cloud SDK (gcloud) is not installed.${NC}"
    echo "Please install it from: https://cloud.google.com/sdk/docs/install"
    echo "After installing, run 'gcloud auth login' and then run this script again."
    exit 1
fi

# Check for authentication
echo "Checking authentication..."
gcloud auth print-access-token &> /dev/null
if [ $? -ne 0 ]; then
    echo -e "${YELLOW}You need to login first.${NC}"
    gcloud auth login
fi

# Project Setup
echo -e "\n${YELLOW}Setup Configuration${NC}"
read -p "Enter your Google Cloud Project ID: " PROJECT_ID
read -p "Enter a name for your Storage Bucket (e.g., my-feed-images-123): " BUCKET_NAME

# Set Project
echo "Setting project to $PROJECT_ID..."
gcloud config set project $PROJECT_ID

# Enable APIs
echo "Enabling necessary Google Cloud APIs (this may take a minute)..."
gcloud services enable cloudbuild.googleapis.com run.googleapis.com containerregistry.googleapis.com

# Create Bucket if it doesn't exist
if ! gsutil ls -b gs://$BUCKET_NAME >/dev/null 2>&1; then
    echo "Creating bucket $BUCKET_NAME..."
    gsutil mb -l us-central1 gs://$BUCKET_NAME
    # Make bucket public for viewing images (optional, depends on privacy needs)
    # gsutil iam ch allUsers:objectViewer gs://$BUCKET_NAME
else
    echo "Bucket $BUCKET_NAME already exists."
fi

# Deploy
echo -e "\n${GREEN}Deploying to Cloud Run...${NC}"
gcloud run deploy marketing-feed-service \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars BUCKET_NAME=$BUCKET_NAME

echo -e "\n${GREEN}Deployment Complete!${NC}"
