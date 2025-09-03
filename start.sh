#!/bin/bash

# Text2SQL Full-Stack Application Startup Script
set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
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

# Check if Docker and Docker Compose are installed
check_dependencies() {
    echo_info "Checking dependencies..."
    
    if ! command -v docker &> /dev/null; then
        echo_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        echo_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    echo_info "Dependencies check passed"
}

# Check if .env file exists
check_env_file() {
    if [ ! -f .env ]; then
        echo_warn ".env file not found. Creating from template..."
        
        if [ -f .env.example ]; then
            cp .env.example .env
            echo_info ".env file created from .env.example"
            echo_warn "Please edit .env file and add your GOOGLE_API_KEY"
            echo ""
            echo "Required environment variables:"
            echo "  GOOGLE_API_KEY=your_google_gemini_api_key_here"
            echo ""
            read -p "Press Enter after updating .env file..."
        else
            echo_error ".env.example file not found. Please create .env file with required variables."
            exit 1
        fi
    fi
    
    # Check if GOOGLE_API_KEY is set
    if ! grep -q "GOOGLE_API_KEY=.*[^[:space:]]" .env; then
        echo_error "GOOGLE_API_KEY is not set in .env file"
        echo "Please add your Google Gemini API key to .env file:"
        echo "  GOOGLE_API_KEY=your_api_key_here"
        exit 1
    fi
    
    echo_info "Environment configuration check passed"
}

# Create data directory
create_data_dir() {
    if [ ! -d "data" ]; then
        mkdir -p data
        echo_info "Created data directory for database"
    fi
}

# Start the application
start_application() {
    echo_info "Starting Text2SQL full-stack application..."
    
    # Stop any running containers
    docker-compose down 2>/dev/null || true
    
    # Build and start services
    docker-compose up --build -d
    
    echo_info "Application is starting up..."
    echo_info "This may take a few moments for the first run..."
    
    # Wait for services to be ready
    echo_info "Waiting for backend to be ready..."
    for i in {1..30}; do
        if curl -s -f http://localhost:8000/health >/dev/null 2>&1; then
            echo_info "Backend is ready!"
            break
        fi
        if [ $i -eq 30 ]; then
            echo_error "Backend failed to start within 30 seconds"
            echo "Check logs with: docker-compose logs backend"
            exit 1
        fi
        sleep 1
    done
    
    echo_info "Waiting for frontend to be ready..."
    for i in {1..20}; do
        if curl -s -f http://localhost:3000 >/dev/null 2>&1; then
            echo_info "Frontend is ready!"
            break
        fi
        if [ $i -eq 20 ]; then
            echo_warn "Frontend may still be starting up"
            break
        fi
        sleep 1
    done
}

# Display access information
show_access_info() {
    echo ""
    echo "🎉 Text2SQL Application is now running!"
    echo ""
    echo "Access URLs:"
    echo "  📱 Frontend Application: http://localhost:3000"
    echo "  🔧 Backend API:          http://localhost:8000"
    echo "  📚 API Documentation:    http://localhost:8000/docs"
    echo "  ❤️  Health Check:        http://localhost:8000/health"
    echo ""
    echo "Example queries to try:"
    echo "  • Which department has the highest unresolved issues?"
    echo "  • What open issues exist in procurement?"
    echo "  • Show me unresolved issues older than 48 hours"
    echo ""
    echo "Management commands:"
    echo "  📊 View logs:     docker-compose logs -f"
    echo "  🛑 Stop app:      docker-compose down"
    echo "  🔄 Restart:       docker-compose restart"
    echo ""
}

# Main execution
main() {
    echo_info "Text2SQL Full-Stack Application Startup"
    echo_info "========================================"
    
    check_dependencies
    check_env_file
    create_data_dir
    start_application
    show_access_info
    
    # Follow logs
    echo_info "Following application logs (Ctrl+C to stop watching):"
    echo ""
    docker-compose logs -f
}

# Handle script interruption
trap 'echo -e "\n${YELLOW}Startup interrupted${NC}"; exit 1' INT

# Run main function
main "$@"
