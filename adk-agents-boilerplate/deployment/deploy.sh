#!/bin/bash
set -e

# ADK Agents Deployment Script
# This script handles deployment to various environments

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
ENVIRONMENT="${1:-development}"
ACTION="${2:-deploy}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed"
        exit 1
    fi
    
    # Check docker-compose
    if ! command -v docker-compose &> /dev/null; then
        log_error "docker-compose is not installed"
        exit 1
    fi
    
    # Check environment file
    if [ ! -f "$PROJECT_ROOT/.env" ]; then
        log_warning ".env file not found. Creating from template..."
        if [ -f "$PROJECT_ROOT/.env.example" ]; then
            cp "$PROJECT_ROOT/.env.example" "$PROJECT_ROOT/.env"
            log_info "Created .env file. Please update it with your configuration."
            exit 1
        else
            log_error "No .env.example file found"
            exit 1
        fi
    fi
    
    log_info "Prerequisites check passed"
}

# Build Docker images
build_images() {
    log_info "Building Docker images..."
    cd "$PROJECT_ROOT"
    
    if [ "$ENVIRONMENT" == "production" ]; then
        # Production build with optimizations
        docker build \
            --target production \
            --build-arg BUILD_DATE=$(date -u +'%Y-%m-%dT%H:%M:%SZ') \
            --build-arg VERSION=${VERSION:-latest} \
            -t adk-agents:latest \
            -t adk-agents:${VERSION:-latest} \
            .
        
        # Tag for GCR if in GCP
        if [ ! -z "$GCP_PROJECT_ID" ]; then
            docker tag adk-agents:latest gcr.io/$GCP_PROJECT_ID/adk-agents:latest
            docker tag adk-agents:latest gcr.io/$GCP_PROJECT_ID/adk-agents:${VERSION:-latest}
        fi
    else
        # Development build
        docker-compose build
    fi
    
    log_info "Docker images built successfully"
}

# Deploy to local environment
deploy_local() {
    log_info "Deploying to local environment..."
    cd "$PROJECT_ROOT"
    
    # Start services
    docker-compose up -d
    
    # Wait for services to be healthy
    log_info "Waiting for services to be healthy..."
    sleep 10
    
    # Check health
    docker-compose ps
    
    log_info "Local deployment completed"
    log_info "Services available at:"
    log_info "  - ADK API Server: http://localhost:8000"
    log_info "  - Streamlit UI: http://localhost:8501"
    log_info "  - Multi-Agent UI: http://localhost:8502"
}

# Deploy to development environment
deploy_development() {
    log_info "Deploying to development environment..."
    cd "$PROJECT_ROOT"
    
    # Use development compose file
    docker-compose -f docker-compose.yml up -d
    
    log_info "Development deployment completed"
}

# Deploy to production environment
deploy_production() {
    log_info "Deploying to production environment..."
    cd "$PROJECT_ROOT"
    
    # Check production prerequisites
    if [ -z "$GCP_PROJECT_ID" ]; then
        log_error "GCP_PROJECT_ID not set"
        exit 1
    fi
    
    # Push images to registry
    log_info "Pushing images to registry..."
    docker push gcr.io/$GCP_PROJECT_ID/adk-agents:latest
    docker push gcr.io/$GCP_PROJECT_ID/adk-agents:${VERSION:-latest}
    
    # Deploy with production compose
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
    
    log_info "Production deployment completed"
}

# Deploy to Google Cloud Run
deploy_cloud_run() {
    log_info "Deploying to Google Cloud Run..."
    
    # Check gcloud
    if ! command -v gcloud &> /dev/null; then
        log_error "gcloud CLI is not installed"
        exit 1
    fi
    
    # Build and push image
    gcloud builds submit --tag gcr.io/$GCP_PROJECT_ID/adk-agents:latest
    
    # Deploy services
    services=("adk-server" "calculator" "weather" "translator" "coordinator" "master-architect")
    
    for service in "${services[@]}"; do
        log_info "Deploying $service..."
        gcloud run deploy $service \
            --image gcr.io/$GCP_PROJECT_ID/adk-agents:latest \
            --platform managed \
            --region ${GCP_REGION:-us-central1} \
            --allow-unauthenticated \
            --set-env-vars "GOOGLE_API_KEY=$GOOGLE_API_KEY" \
            --set-env-vars "STATE_BACKEND=redis" \
            --set-env-vars "REDIS_URL=$REDIS_URL" \
            --command "python" \
            --args "scripts/run_agent.py" \
            --args "$service"
    done
    
    log_info "Cloud Run deployment completed"
}

# Deploy to Kubernetes
deploy_kubernetes() {
    log_info "Deploying to Kubernetes..."
    
    # Check kubectl
    if ! command -v kubectl &> /dev/null; then
        log_error "kubectl is not installed"
        exit 1
    fi
    
    # Apply Kubernetes manifests
    kubectl apply -f "$PROJECT_ROOT/k8s/"
    
    log_info "Kubernetes deployment completed"
}

# Stop services
stop_services() {
    log_info "Stopping services..."
    cd "$PROJECT_ROOT"
    
    if [ "$ENVIRONMENT" == "production" ]; then
        docker-compose -f docker-compose.yml -f docker-compose.prod.yml down
    else
        docker-compose down
    fi
    
    log_info "Services stopped"
}

# Clean up
cleanup() {
    log_info "Cleaning up..."
    cd "$PROJECT_ROOT"
    
    # Stop services
    docker-compose down -v
    
    # Remove images
    docker rmi adk-agents:latest || true
    
    # Clean build cache
    docker system prune -f
    
    log_info "Cleanup completed"
}

# Show logs
show_logs() {
    cd "$PROJECT_ROOT"
    
    if [ -z "$3" ]; then
        docker-compose logs -f
    else
        docker-compose logs -f "$3"
    fi
}

# Main deployment logic
main() {
    log_info "ADK Agents Deployment Script"
    log_info "Environment: $ENVIRONMENT"
    log_info "Action: $ACTION"
    
    check_prerequisites
    
    case "$ACTION" in
        build)
            build_images
            ;;
        deploy)
            build_images
            case "$ENVIRONMENT" in
                local)
                    deploy_local
                    ;;
                development)
                    deploy_development
                    ;;
                production)
                    deploy_production
                    ;;
                cloud-run)
                    deploy_cloud_run
                    ;;
                kubernetes|k8s)
                    deploy_kubernetes
                    ;;
                *)
                    log_error "Unknown environment: $ENVIRONMENT"
                    exit 1
                    ;;
            esac
            ;;
        stop)
            stop_services
            ;;
        cleanup)
            cleanup
            ;;
        logs)
            show_logs "$@"
            ;;
        *)
            log_error "Unknown action: $ACTION"
            echo "Usage: $0 [environment] [action]"
            echo "Environments: local, development, production, cloud-run, kubernetes"
            echo "Actions: build, deploy, stop, cleanup, logs"
            exit 1
            ;;
    esac
}

# Run main function
main "$@"