#!/usr/bin/env bash

# AgentForge - Development Environment Startup Script
# This script starts the complete development stack with Docker Compose

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_EXAMPLE_BACKEND="$PROJECT_ROOT/backend/.env.example"
ENV_FILE_BACKEND="$PROJECT_ROOT/backend/.env"
ENV_EXAMPLE_FRONTEND="$PROJECT_ROOT/frontend/.env.example"
ENV_FILE_FRONTEND="$PROJECT_ROOT/frontend/.env.local"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}   AgentForge - Starting Development${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check if Docker is running
echo -e "${YELLOW}▶ Checking Docker...${NC}"
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}✗ Docker is not running. Please start Docker Desktop and try again.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Docker is running${NC}"
echo ""

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}✗ docker-compose not found. Please install Docker Compose.${NC}"
    exit 1
fi

# Check for .env files
echo -e "${YELLOW}▶ Checking environment files...${NC}"

# Backend .env
if [ ! -f "$ENV_FILE_BACKEND" ]; then
    if [ -f "$ENV_EXAMPLE_BACKEND" ]; then
        echo -e "${YELLOW}⚠ Backend .env not found. Copying from .env.example...${NC}"
        cp "$ENV_EXAMPLE_BACKEND" "$ENV_FILE_BACKEND"
        echo -e "${GREEN}✓ Created backend/.env${NC}"
        echo -e "${YELLOW}⚠ Please edit backend/.env with your credentials before continuing${NC}"
        echo ""
        read -p "Press Enter to continue once you've updated the .env file..."
    else
        echo -e "${RED}✗ Neither backend/.env nor backend/.env.example found!${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}✓ Backend .env exists${NC}"
fi

# Frontend .env.local
if [ ! -f "$ENV_FILE_FRONTEND" ]; then
    if [ -f "$ENV_EXAMPLE_FRONTEND" ]; then
        echo -e "${YELLOW}⚠ Frontend .env.local not found. Copying from .env.example...${NC}"
        cp "$ENV_EXAMPLE_FRONTEND" "$ENV_FILE_FRONTEND"
        echo -e "${GREEN}✓ Created frontend/.env.local${NC}"
        echo -e "${YELLOW}⚠ Please edit frontend/.env.local with your credentials before continuing${NC}"
        echo ""
        read -p "Press Enter to continue once you've updated the .env.local file..."
    else
        echo -e "${RED}✗ Neither frontend/.env.local nor frontend/.env.example found!${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}✓ Frontend .env.local exists${NC}"
fi
echo ""

# Change to project root
cd "$PROJECT_ROOT"

# Stop any existing containers
echo -e "${YELLOW}▶ Stopping any existing containers...${NC}"
docker-compose down 2>/dev/null || true
echo ""

# Start services
echo -e "${YELLOW}▶ Starting services...${NC}"
echo -e "${BLUE}This may take a few minutes on first run (downloading images)${NC}"
echo ""

docker-compose up -d --build

echo ""
echo -e "${YELLOW}▶ Waiting for services to be healthy...${NC}"

# Wait for PostgreSQL
echo -n "Waiting for PostgreSQL..."
for i in {1..30}; do
    if docker-compose exec -T postgres pg_isready -U agentforge > /dev/null 2>&1; then
        echo -e " ${GREEN}✓${NC}"
        break
    fi
    echo -n "."
    sleep 2
    if [ $i -eq 30 ]; then
        echo -e " ${RED}✗ Timeout${NC}"
        exit 1
    fi
done

# Wait for Qdrant
echo -n "Waiting for Qdrant..."
for i in {1..30}; do
    if curl -s http://localhost:6333/ > /dev/null 2>&1; then
        echo -e " ${GREEN}✓${NC}"
        break
    fi
    echo -n "."
    sleep 2
    if [ $i -eq 30 ]; then
        echo -e " ${RED}✗ Timeout${NC}"
        exit 1
    fi
done

# Wait for Redis
echo -n "Waiting for Redis..."
for i in {1..30}; do
    if docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; then
        echo -e " ${GREEN}✓${NC}"
        break
    fi
    echo -n "."
    sleep 2
    if [ $i -eq 30 ]; then
        echo -e " ${RED}✗ Timeout${NC}"
        exit 1
    fi
done

# Wait for backend
echo -n "Waiting for Backend API..."
for i in {1..60}; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo -e " ${GREEN}✓${NC}"
        break
    fi
    echo -n "."
    sleep 2
    if [ $i -eq 60 ]; then
        echo -e " ${RED}✗ Timeout${NC}"
        echo -e "${YELLOW}Check logs with: docker-compose logs backend${NC}"
        exit 1
    fi
done

# Wait for frontend
echo -n "Waiting for Frontend..."
for i in {1..60}; do
    if curl -s http://localhost:3000 > /dev/null 2>&1; then
        echo -e " ${GREEN}✓${NC}"
        break
    fi
    echo -n "."
    sleep 2
    if [ $i -eq 60 ]; then
        echo -e " ${YELLOW}⚠ Frontend taking longer than expected${NC}"
        echo -e "${YELLOW}It may still be building. Check logs with: docker-compose logs frontend${NC}"
        break
    fi
done

echo ""

# Run database migrations
echo -e "${YELLOW}▶ Running database migrations...${NC}"
if docker-compose exec -T backend alembic upgrade head; then
    echo -e "${GREEN}✓ Migrations complete${NC}"
else
    echo -e "${RED}✗ Migration failed${NC}"
    echo -e "${YELLOW}This may be expected if migrations haven't been created yet${NC}"
fi
echo ""

# Success message
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   ✓ Development Environment Ready!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "🌐 ${BLUE}Access points:${NC}"
echo -e "   Frontend:    ${GREEN}http://localhost:3000${NC}"
echo -e "   Backend API: ${GREEN}http://localhost:8000${NC}"
echo -e "   API Docs:    ${GREEN}http://localhost:8000/docs${NC}"
echo -e "   Qdrant UI:   ${GREEN}http://localhost:6333/dashboard${NC}"
echo ""
echo -e "📊 ${BLUE}Container status:${NC}"
docker-compose ps
echo ""
echo -e "📝 ${BLUE}Useful commands:${NC}"
echo -e "   View logs:        ${YELLOW}docker-compose logs -f${NC}"
echo -e "   View backend:     ${YELLOW}docker-compose logs -f backend${NC}"
echo -e "   View frontend:    ${YELLOW}docker-compose logs -f frontend${NC}"
echo -e "   Stop services:    ${YELLOW}./scripts/stop-dev.sh${NC}"
echo -e "   Restart service:  ${YELLOW}docker-compose restart <service>${NC}"
echo -e "   Shell (backend):  ${YELLOW}docker-compose exec backend bash${NC}"
echo -e "   Shell (frontend): ${YELLOW}docker-compose exec frontend sh${NC}"
echo ""
echo -e "${GREEN}Happy coding! 🚀${NC}"
