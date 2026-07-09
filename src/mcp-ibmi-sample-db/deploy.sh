#!/bin/bash
# Deploy IBM i Sample Database MCP Server to IBM Cloud Code Engine
# Uses Code Engine's build-from-source feature (no Docker daemon required)

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Load environment variables from .env file
load_env_file() {
    if [ ! -f ".env" ]; then
        print_error ".env file not found. Please create it from .env.example"
        print_info "Run: cp .env.example .env"
        print_info "Then edit .env with your configuration values"
        exit 1
    fi
    
    print_info "Loading configuration from .env file..."
    
    # Export variables from .env file
    export $(grep -v '^#' .env | xargs)
    
    # Validate required variables
    if [ -z "$IBM_CLOUD_API_KEY" ]; then
        print_error "IBM_CLOUD_API_KEY is not set in .env file"
        exit 1
    fi
    
    # Set defaults for optional variables
    RESOURCE_GROUP=${RESOURCE_GROUP:-Default}
    IBM_CLOUD_REGION=${IBM_CLOUD_REGION:-us-south}
    CE_PROJECT=${CE_PROJECT:-ibmi-sample-db-mcp}
    APP_NAME=${APP_NAME:-ibmi-sample-db-mcp-server}
    DB_SCHEMA=${DB_SCHEMA:-SAMPLE}
    MAPEPIRE_SECTION=${MAPEPIRE_SECTION:-mapepire}
    LOG_LEVEL=${LOG_LEVEL:-INFO}
    
    print_info "Configuration loaded successfully"
    print_info "  RESOURCE_GROUP: $RESOURCE_GROUP"
    print_info "  IBM_CLOUD_REGION: $IBM_CLOUD_REGION"
    print_info "  CE_PROJECT: $CE_PROJECT"
    print_info "  APP_NAME: $APP_NAME"
    print_info "  DB_SCHEMA: $DB_SCHEMA"
    print_info "  MAPEPIRE_SECTION: $MAPEPIRE_SECTION"
}

# Check if required commands are available
check_prerequisites() {
    print_info "Checking prerequisites..."
    
    if ! command -v ibmcloud &> /dev/null; then
        print_error "IBM Cloud CLI is not installed. Please install it first."
        exit 1
    fi
    
    # Check if Code Engine plugin is installed
    if ! ibmcloud plugin list | grep -q "code-engine"; then
        print_warning "Code Engine plugin not found. Installing..."
        ibmcloud plugin install code-engine
    fi
    
    # Check if mapepire.ini exists
    if [ ! -f "./mapepire.ini" ]; then
        print_error "mapepire.ini not found. Please create it from mapepire.ini.example"
        exit 1
    fi
    
    print_info "Prerequisites check passed!"
}

# Login to IBM Cloud
login_to_ibm_cloud() {
    print_info "Logging in to IBM Cloud..."
    ibmcloud login --apikey $IBM_CLOUD_API_KEY -r $IBM_CLOUD_REGION
    
    print_info "Targeting resource group: $RESOURCE_GROUP"
    ibmcloud target -g $RESOURCE_GROUP
}

# Create or select Code Engine project
setup_code_engine_project() {
    print_info "Setting up Code Engine project..."
    
    # Check if project exists
    if ibmcloud ce project get --name $CE_PROJECT &> /dev/null; then
        print_info "Project $CE_PROJECT already exists. Selecting it..."
        ibmcloud ce project select --name $CE_PROJECT
    else
        print_info "Creating new Code Engine project: $CE_PROJECT"
        ibmcloud ce project create --name $CE_PROJECT
        ibmcloud ce project select --name $CE_PROJECT
    fi
}

# Create Mapepire configuration secret
create_mapepire_secret() {
    print_info "Creating Mapepire configuration secret..."
    
    # Delete existing secret if it exists
    ibmcloud ce secret delete --name mapepire-config --force 2>/dev/null || true
    
    # Create secret from file
    ibmcloud ce secret create --name mapepire-config \
        --from-file mapepire.ini=./mapepire.ini
    
    print_info "Mapepire configuration secret created successfully"
}

# Create registry access secret
create_registry_secret() {
    print_info "Creating registry access secret..."
    
    # Create or update registry secret
    ibmcloud ce registry create --name icr-access \
        --server us.icr.io \
        --username iamapikey \
        --password $IBM_CLOUD_API_KEY 2>/dev/null || {
        print_warning "Registry secret already exists, skipping..."
    }
}

# Deploy the application
deploy_application() {
    print_info "Deploying application to Code Engine..."
    
    # Check if app exists and delete it
    if ibmcloud ce application get --name $APP_NAME &>/dev/null; then
        print_info "Application $APP_NAME already exists. Deleting..."
        ibmcloud ce application delete --name $APP_NAME --force --wait
    fi
    
    print_info "Creating application from source (this may take a few minutes)..."
    
    # Deploy from local source - Code Engine will build the container
    ibmcloud ce application create --name $APP_NAME \
        --build-source . \
        --build-dockerfile Dockerfile \
        --registry-secret icr-access \
        --env DB_SCHEMA=$DB_SCHEMA \
        --env MAPEPIRE_SECTION=$MAPEPIRE_SECTION \
        --env MAPEPIRE_CONFIG=/config/mapepire.ini \
        --env LOG_LEVEL=$LOG_LEVEL \
        --mount-secret /config=mapepire-config \
        --port 8080 \
        --min-scale 1 \
        --max-scale 5 \
        --cpu 0.25 \
        --memory 0.5G \
        --wait \
        --wait-timeout 600
    
    print_info "Application deployed successfully!"
}

# Get application URL and test
verify_deployment() {
    print_info "Verifying deployment..."
    
    # Get the application URL
    APP_URL=$(ibmcloud ce application get --name $APP_NAME --output json | grep -o '"url":"[^"]*' | cut -d'"' -f4)
    
    if [ -z "$APP_URL" ]; then
        print_error "Could not retrieve application URL"
        exit 1
    fi
    
    print_info "Application URL: $APP_URL"
    
    # Wait a moment for the app to be fully ready
    print_info "Waiting for application to be ready..."
    sleep 10
    
    # Test the health endpoint
    print_info "Testing health endpoint..."
    if curl -f -s "$APP_URL/health" > /dev/null 2>&1; then
        print_info "Health check passed! ✅"
    else
        print_warning "Health check failed. The application may still be starting up."
        print_info "Check logs with: ibmcloud ce application logs --name $APP_NAME"
    fi
    
    print_info "Deployment verification complete!"
    print_info "Your MCP server is available at: $APP_URL"
}

# Main deployment flow
main() {
    print_info "Starting IBM i Sample Database MCP Server deployment to Code Engine..."
    echo ""
    
    load_env_file
    check_prerequisites
    login_to_ibm_cloud
    setup_code_engine_project
    create_mapepire_secret
    create_registry_secret
    deploy_application
    verify_deployment
    
    echo ""
    print_info "🎉 Deployment completed successfully!"
    echo ""
    print_info "Next steps:"
    print_info "1. Configure your MCP client to connect to: $APP_URL"
    print_info "2. Test the available tools using the MCP protocol"
    print_info "3. Monitor the application logs: ibmcloud ce application logs --name $APP_NAME --follow"
    echo ""
    print_info "Useful commands:"
    print_info "  View logs: ibmcloud ce application logs --name $APP_NAME --follow"
    print_info "  View status: ibmcloud ce application get --name $APP_NAME"
    print_info "  Delete app: ibmcloud ce application delete --name $APP_NAME --force"
}

# Run the main function
main "$@"

# Made with Bob
