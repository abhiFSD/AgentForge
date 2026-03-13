#!/usr/bin/env bash

# AgentForge - Stop Development Environment
# This script stops all running Docker containers

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}   AgentForge - Stopping Development${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

cd "$PROJECT_ROOT"

# Check what's running
echo -e "${YELLOW}▶ Current container status:${NC}"
docker-compose ps
echo ""

# Ask for confirmation if volumes should be removed
read -p "Remove volumes (database data will be lost)? [y/N] " -n 1 -r
echo
REMOVE_VOLUMES=$REPLY

echo -e "${YELLOW}▶ Stopping containers...${NC}"

if [[ $REMOVE_VOLUMES =~ ^[Yy]$ ]]; then
    echo -e "${RED}⚠ Removing containers and volumes...${NC}"
    docker-compose down -v
    echo -e "${GREEN}✓ Containers and volumes removed${NC}"
else
    docker-compose down
    echo -e "${GREEN}✓ Containers stopped (volumes preserved)${NC}"
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   ✓ Development Environment Stopped${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${BLUE}To start again, run:${NC} ${YELLOW}./scripts/start-dev.sh${NC}"
echo ""
