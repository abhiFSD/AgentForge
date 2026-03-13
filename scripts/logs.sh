#!/usr/bin/env bash

# AgentForge - View Container Logs
# This script provides easy access to container logs

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$PROJECT_ROOT"

# Parse arguments
SERVICE=""
FOLLOW=false
TAIL_LINES=100

show_usage() {
    echo -e "${BLUE}Usage:${NC} $0 [OPTIONS] [SERVICE]"
    echo ""
    echo -e "${BLUE}Options:${NC}"
    echo "  -f, --follow         Follow log output (live tail)"
    echo "  -n, --tail LINES     Number of lines to show (default: 100)"
    echo "  -h, --help           Show this help message"
    echo ""
    echo -e "${BLUE}Services:${NC}"
    echo "  backend              FastAPI backend"
    echo "  frontend             Next.js frontend"
    echo "  celery               Celery worker"
    echo "  postgres             PostgreSQL database"
    echo "  qdrant               Qdrant vector database"
    echo "  redis                Redis cache"
    echo "  all                  All services (default)"
    echo ""
    echo -e "${BLUE}Examples:${NC}"
    echo "  $0 -f backend        # Follow backend logs"
    echo "  $0 -n 50 frontend    # Show last 50 lines of frontend logs"
    echo "  $0 -f                # Follow all logs"
}

# Parse command-line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -f|--follow)
            FOLLOW=true
            shift
            ;;
        -n|--tail)
            TAIL_LINES="$2"
            shift 2
            ;;
        -h|--help)
            show_usage
            exit 0
            ;;
        backend|frontend|celery|postgres|qdrant|redis|all)
            SERVICE="$1"
            shift
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            show_usage
            exit 1
            ;;
    esac
done

# Default to all services if none specified
if [ -z "$SERVICE" ] || [ "$SERVICE" = "all" ]; then
    SERVICE=""
fi

# Check if containers are running
if ! docker-compose ps | grep -q "Up"; then
    echo -e "${RED}✗ No containers are running${NC}"
    echo -e "${YELLOW}Start the development environment with: ./scripts/start-dev.sh${NC}"
    exit 1
fi

# Build docker-compose logs command
CMD="docker-compose logs --tail=$TAIL_LINES"

if [ "$FOLLOW" = true ]; then
    CMD="$CMD -f"
fi

CMD="$CMD $SERVICE"

# Display header
echo -e "${BLUE}========================================${NC}"
if [ -z "$SERVICE" ]; then
    echo -e "${BLUE}   Viewing Logs: All Services${NC}"
else
    echo -e "${BLUE}   Viewing Logs: $SERVICE${NC}"
fi
echo -e "${BLUE}========================================${NC}"
echo ""
if [ "$FOLLOW" = true ]; then
    echo -e "${YELLOW}Following logs... Press Ctrl+C to exit${NC}"
else
    echo -e "${YELLOW}Showing last $TAIL_LINES lines${NC}"
fi
echo ""

# Execute command
eval $CMD
