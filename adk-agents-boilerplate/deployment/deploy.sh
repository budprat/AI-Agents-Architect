#!/bin/bash
# Deployment script for ADK agents

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default values
PROJECT_ID=${GOOGLE_CLOUD_PROJECT:-""}
LOCATION=${VERTEX_AI_LOCATION:-"us-central1"}
DEPLOYMENT_MODE=${1:-"development"}
AGENT_NAME=${2:-"all"}

echo -e "${GREEN}ADK Agents Deployment Script${NC}"
echo "================================"

# Check prerequisites
check_prerequisites() {
    echo -e "${YELLOW}Checking prerequisites...${NC}"
    
    # Check if gcloud is installed
    if ! command -v gcloud &> /dev/null; then
        echo -e "${RED}Error: gcloud CLI is not installed${NC}"
        exit 1
    fi
    
    # Check if docker is installed
    if ! command -v docker &> /dev/null; then
        echo -e "${RED}Error: Docker is not installed${NC}"
        exit 1
    fi
    
    # Check if project ID is set
    if [ -z "$PROJECT_ID" ]; then
        echo -e "${RED}Error: GOOGLE_CLOUD_PROJECT is not set${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}Prerequisites check passed${NC}"
}

# Setup Artifact Registry
setup_artifact_registry() {
    echo -e "${YELLOW}Setting up Artifact Registry...${NC}"
    
    # Enable required APIs
    gcloud services enable artifactregistry.googleapis.com \
        cloudbuild.googleapis.com \
        run.googleapis.com \
        aiplatform.googleapis.com \
        --project=$PROJECT_ID
    
    # Create Artifact Registry repository if it doesn't exist
    if ! gcloud artifacts repositories describe agents \
        --location=$LOCATION \
        --project=$PROJECT_ID &> /dev/null; then
        
        gcloud artifacts repositories create agents \
            --repository-format=docker \
            --location=$LOCATION \
            --description="Repository for ADK agent images" \
            --project=$PROJECT_ID
        
        echo -e "${GREEN}Created Artifact Registry repository${NC}"
    else
        echo -e "${GREEN}Artifact Registry repository already exists${NC}"
    fi
}

# Build and push agent image
build_agent_image() {
    local agent_name=$1
    local image_tag="${LOCATION}-docker.pkg.dev/${PROJECT_ID}/agents/${agent_name}:latest"
    
    echo -e "${YELLOW}Building image for ${agent_name}...${NC}"
    
    # Create Dockerfile if it doesn't exist
    if [ ! -f "deployment/Dockerfile.${agent_name}" ]; then
        python deployment/vertex_ai_deploy.py --agent $agent_name --project $PROJECT_ID
    fi
    
    # Build image
    docker build -f deployment/Dockerfile.${agent_name} -t $image_tag .
    
    # Configure docker for Artifact Registry
    gcloud auth configure-docker ${LOCATION}-docker.pkg.dev --quiet
    
    # Push image
    docker push $image_tag
    
    echo -e "${GREEN}Successfully built and pushed ${agent_name} image${NC}"
}

# Deploy to Cloud Run
deploy_to_cloud_run() {
    local agent_name=$1
    local service_name="${agent_name}-agent"
    local image_tag="${LOCATION}-docker.pkg.dev/${PROJECT_ID}/agents/${agent_name}:latest"
    
    echo -e "${YELLOW}Deploying ${agent_name} to Cloud Run...${NC}"
    
    # Set different resource allocations based on agent type
    local memory="2Gi"
    local cpu="2"
    local min_instances="0"
    local max_instances="5"
    
    if [ "$agent_name" == "router" ]; then
        min_instances="1"
        max_instances="10"
    elif [ "$agent_name" == "data_analysis" ]; then
        memory="4Gi"
    fi
    
    # Deploy to Cloud Run
    gcloud run deploy $service_name \
        --image=$image_tag \
        --region=$LOCATION \
        --platform=managed \
        --allow-unauthenticated \
        --port=8080 \
        --memory=$memory \
        --cpu=$cpu \
        --min-instances=$min_instances \
        --max-instances=$max_instances \
        --set-env-vars="DEPLOYMENT_MODE=${DEPLOYMENT_MODE},AGENT_NAME=${agent_name}" \
        --project=$PROJECT_ID
    
    # Get service URL
    SERVICE_URL=$(gcloud run services describe $service_name \
        --region=$LOCATION \
        --format='value(status.url)' \
        --project=$PROJECT_ID)
    
    echo -e "${GREEN}Deployed ${agent_name} to: ${SERVICE_URL}${NC}"
}

# Deploy to Vertex AI
deploy_to_vertex_ai() {
    local agent_name=$1
    
    echo -e "${YELLOW}Deploying ${agent_name} to Vertex AI Agent Engine...${NC}"
    
    poetry run python deployment/vertex_ai_deploy.py \
        --agent $agent_name \
        --project $PROJECT_ID \
        --location $LOCATION
}

# Main deployment function
deploy_agent() {
    local agent_name=$1
    
    echo -e "${YELLOW}Deploying ${agent_name} agent...${NC}"
    
    # Build and push image
    build_agent_image $agent_name
    
    # Deploy based on mode
    if [ "$DEPLOYMENT_MODE" == "production" ]; then
        deploy_to_cloud_run $agent_name
        deploy_to_vertex_ai $agent_name
    else
        deploy_to_cloud_run $agent_name
    fi
    
    echo -e "${GREEN}Successfully deployed ${agent_name}${NC}"
}

# Run deployment
main() {
    check_prerequisites
    setup_artifact_registry
    
    if [ "$AGENT_NAME" == "all" ]; then
        # Deploy all agents
        agents=("router" "web_research" "data_analysis" "calculator" "weather" "translator")
        for agent in "${agents[@]}"; do
            deploy_agent $agent
        done
    else
        # Deploy specific agent
        deploy_agent $AGENT_NAME
    fi
    
    echo -e "${GREEN}Deployment completed successfully!${NC}"
    
    # Print summary
    echo ""
    echo "Deployment Summary:"
    echo "==================="
    echo "Project: $PROJECT_ID"
    echo "Location: $LOCATION"
    echo "Mode: $DEPLOYMENT_MODE"
    echo "Agents: $AGENT_NAME"
}

# Run main function
main