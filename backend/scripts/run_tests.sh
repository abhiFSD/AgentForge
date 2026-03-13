#!/bin/bash

# ============================================================================
# AgentForge Backend Test Runner
# ============================================================================
# This script runs the complete test suite with different options.
#
# Usage:
#   ./scripts/run_tests.sh [OPTIONS]
#
# Options:
#   all         - Run all tests (default)
#   unit        - Run only unit tests
#   integration - Run only integration tests
#   e2e         - Run only end-to-end tests
#   coverage    - Run tests with coverage report
#   fast        - Run fast tests only (exclude slow)
#   watch       - Run tests in watch mode
#   clean       - Clean test artifacts
# ============================================================================

set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

# Function to print colored output
print_header() {
    echo -e "\n${GREEN}===================================================${NC}"
    echo -e "${GREEN}$1${NC}"
    echo -e "${GREEN}===================================================${NC}\n"
}

print_info() {
    echo -e "${YELLOW}ℹ ${NC}$1"
}

print_error() {
    echo -e "${RED}✗ ERROR: $1${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

# Check if pytest is installed
check_dependencies() {
    if ! command -v pytest &> /dev/null; then
        print_error "pytest not found. Please install dependencies:"
        echo "  pip install -r requirements-dev.txt"
        exit 1
    fi
}

# Clean test artifacts
clean_artifacts() {
    print_info "Cleaning test artifacts..."
    
    rm -rf .pytest_cache
    rm -rf htmlcov
    rm -rf .coverage
    rm -rf **/__pycache__
    rm -rf **/*.pyc
    
    print_success "Test artifacts cleaned"
}

# Run all tests
run_all_tests() {
    print_header "Running All Tests"
    pytest tests/ -v
}

# Run unit tests only
run_unit_tests() {
    print_header "Running Unit Tests"
    pytest tests/ -v -m unit
}

# Run integration tests only
run_integration_tests() {
    print_header "Running Integration Tests"
    pytest tests/ -v -m integration
}

# Run e2e tests only
run_e2e_tests() {
    print_header "Running End-to-End Tests"
    pytest tests/integration/ -v -m e2e
}

# Run tests with coverage
run_with_coverage() {
    print_header "Running Tests with Coverage"
    pytest tests/ -v --cov=app --cov-report=html --cov-report=term-missing
    
    print_success "Coverage report generated in htmlcov/index.html"
}

# Run fast tests only
run_fast_tests() {
    print_header "Running Fast Tests"
    pytest tests/ -v -m "not slow"
}

# Run tests in watch mode
run_watch_mode() {
    print_header "Running Tests in Watch Mode"
    
    if ! command -v pytest-watch &> /dev/null; then
        print_error "pytest-watch not found. Installing..."
        pip install pytest-watch
    fi
    
    ptw --runner "pytest tests/ -v"
}

# Run specific test file
run_specific_test() {
    local test_file="$1"
    
    if [ -z "$test_file" ]; then
        print_error "Please specify a test file"
        echo "Usage: ./run_tests.sh file <test_file_path>"
        exit 1
    fi
    
    print_header "Running Test File: $test_file"
    pytest "$test_file" -v
}

# Show test statistics
show_stats() {
    print_header "Test Statistics"
    
    echo "Total test files:"
    find tests -name "test_*.py" | wc -l
    
    echo -e "\nTotal test cases:"
    grep -r "def test_" tests/ | wc -l
    
    echo -e "\nTest breakdown by category:"
    echo "  Health: $(grep -r "def test_" tests/api/test_health.py | wc -l)"
    echo "  Workspaces: $(grep -r "def test_" tests/api/test_workspaces.py | wc -l)"
    echo "  Folders: $(grep -r "def test_" tests/api/test_folders.py | wc -l)"
    echo "  Files: $(grep -r "def test_" tests/api/test_files.py | wc -l)"
    echo "  Agents: $(grep -r "def test_" tests/api/test_agents.py | wc -l)"
    echo "  Chat: $(grep -r "def test_" tests/api/test_chat.py | wc -l)"
    echo "  Integration: $(grep -r "def test_" tests/integration/ | wc -l)"
}

# Main script logic
main() {
    check_dependencies
    
    local command="${1:-all}"
    
    case "$command" in
        all)
            run_all_tests
            ;;
        unit)
            run_unit_tests
            ;;
        integration)
            run_integration_tests
            ;;
        e2e)
            run_e2e_tests
            ;;
        coverage)
            run_with_coverage
            ;;
        fast)
            run_fast_tests
            ;;
        watch)
            run_watch_mode
            ;;
        clean)
            clean_artifacts
            ;;
        file)
            run_specific_test "$2"
            ;;
        stats)
            show_stats
            ;;
        help|--help|-h)
            echo "AgentForge Backend Test Runner"
            echo ""
            echo "Usage: ./scripts/run_tests.sh [COMMAND]"
            echo ""
            echo "Commands:"
            echo "  all         - Run all tests (default)"
            echo "  unit        - Run only unit tests"
            echo "  integration - Run only integration tests"
            echo "  e2e         - Run only end-to-end tests"
            echo "  coverage    - Run tests with coverage report"
            echo "  fast        - Run fast tests only"
            echo "  watch       - Run tests in watch mode"
            echo "  clean       - Clean test artifacts"
            echo "  file <path> - Run specific test file"
            echo "  stats       - Show test statistics"
            echo "  help        - Show this help message"
            echo ""
            echo "Examples:"
            echo "  ./scripts/run_tests.sh                    # Run all tests"
            echo "  ./scripts/run_tests.sh coverage           # Run with coverage"
            echo "  ./scripts/run_tests.sh file tests/api/test_chat.py"
            ;;
        *)
            print_error "Unknown command: $command"
            echo "Run './scripts/run_tests.sh help' for usage information"
            exit 1
            ;;
    esac
}

# Run main function
main "$@"
