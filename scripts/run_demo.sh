#!/bin/bash

# =============================================================================
# NEEDFUL THINGS - NEW RELIC DEMO SCENARIOS RUNNER
# =============================================================================
# This script runs all demo scenarios to generate rich telemetry data
# for New Relic demonstration purposes.
#
# Usage:
#   ./run_demo.sh              # Run all scenarios
#   ./run_demo.sh chaos        # Run only chaos engineering
#   ./run_demo.sh regional     # Run only regional analysis
#   ./run_demo.sh load         # Run only load testing
#   ./run_demo.sh business     # Run only business metrics
#   ./run_demo.sh product      # Run only product analytics
#   ./run_demo.sh quick        # Quick demo (fewer requests)
#   ./run_demo.sh full         # Full demo (more requests)
#
# =============================================================================

set -e

# Configuration
API_URL="${API_URL:-http://localhost:8000}"
SLEEP_BETWEEN_SCENARIOS="${SLEEP_BETWEEN_SCENARIOS:-2}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Demo intensity (can be overridden)
QUICK_MODE=false
FULL_MODE=false

# Request counts
CHAOS_REQUESTS=20
REGIONAL_REQUESTS=50
LOAD_REQUESTS=100
BUSINESS_REQUESTS=30
PRODUCT_REQUESTS=25

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

print_banner() {
    echo -e "${PURPLE}"
    echo "╔══════════════════════════════════════════════════════════════════╗"
    echo "║                                                                  ║"
    echo "║     🔮 NEEDFUL THINGS - NEW RELIC DEMO RUNNER 🔮                ║"
    echo "║                                                                  ║"
    echo "║     Generating telemetry data for observability demos           ║"
    echo "║                                                                  ║"
    echo "╚══════════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

print_section() {
    echo ""
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${YELLOW}  $1${NC}"
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_metric() {
    echo -e "${PURPLE}📊 $1${NC}"
}

check_api() {
    print_info "Checking API availability at ${API_URL}..."

    if curl -s --connect-timeout 5 "${API_URL}/health" > /dev/null 2>&1; then
        print_success "API is available"
        return 0
    else
        print_error "API is not available at ${API_URL}"
        print_info "Make sure the application is running: docker-compose up -d"
        exit 1
    fi
}

get_random_product() {
    echo $((RANDOM % 5 + 1))
}

get_random_fail_probability() {
    # Returns 0.1, 0.2, 0.3, 0.4, or 0.5
    probabilities=(0.1 0.2 0.3 0.4 0.5)
    echo ${probabilities[$((RANDOM % 5))]}
}

make_purchase() {
    local product_id=$1
    local fail_prob=${2:-0}
    local silent=${3:-false}

    local response
    if [ "$fail_prob" != "0" ]; then
        response=$(curl -s -X POST "${API_URL}/buy?product_id=${product_id}" \
            -H "X-Fail-Probability: ${fail_prob}" \
            -H "Content-Type: application/json" 2>/dev/null || echo '{"error": "request_failed"}')
    else
        response=$(curl -s -X POST "${API_URL}/buy?product_id=${product_id}" \
            -H "Content-Type: application/json" 2>/dev/null || echo '{"error": "request_failed"}')
    fi

    if [ "$silent" != "true" ]; then
        if [[ "$response" == *'"status":"purchased"'* ]]; then
            local product=$(echo "$response" | grep -o '"product":"[^"]*"' | cut -d'"' -f4 || true)
            local location=$(echo "$response" | grep -o '"buyer_location":"[^"]*"' | cut -d'"' -f4 || true)
            echo -e "  ${GREEN}✓${NC} Purchased: ${product} → ${location}"
        elif [[ "$response" == *'"detail"'* ]]; then
            local error=$(echo "$response" | grep -o '"detail":"[^"]*"' | cut -d'"' -f4 || true)
            echo -e "  ${RED}✗${NC} Failed: ${error}"
        fi
    fi
}

make_parallel_purchases() {
    local count=$1
    local fail_prob=${2:-0}

    for ((i=1; i<=count; i++)); do
        product_id=$(get_random_product)
        if [ "$fail_prob" != "0" ]; then
            curl -s -X POST "${API_URL}/buy?product_id=${product_id}" \
                -H "X-Fail-Probability: ${fail_prob}" \
                -H "Content-Type: application/json" > /dev/null 2>&1 &
        else
            curl -s -X POST "${API_URL}/buy?product_id=${product_id}" \
                -H "Content-Type: application/json" > /dev/null 2>&1 &
        fi
    done
    wait
}

show_progress() {
    local current=$1
    local total=$2
    local width=40
    local percent=$((current * 100 / total))
    local filled=$((current * width / total))
    local empty=$((width - filled))

    printf "\r  Progress: ["
    printf "%${filled}s" | tr ' ' '█'
    printf "%${empty}s" | tr ' ' '░'
    printf "] %3d%% (%d/%d)" $percent $current $total
}

# =============================================================================
# DEMO SCENARIO 1: CHAOS ENGINEERING
# =============================================================================

run_chaos_engineering() {
    print_section "🐒 SCENARIO 1: CHAOS ENGINEERING"

    print_info "Injecting random failures to demonstrate error tracking"
    print_info "New Relic features: Error Analytics, Alerts, Distributed Tracing"
    echo ""

    local total=$CHAOS_REQUESTS
    local success=0
    local failed=0

    echo "  Running ${total} requests with varying failure probabilities..."
    echo ""

    for ((i=1; i<=total; i++)); do
        product_id=$(get_random_product)
        fail_prob=$(get_random_fail_probability)

        response=$(curl -s -X POST "${API_URL}/buy?product_id=${product_id}" \
            -H "X-Fail-Probability: ${fail_prob}" \
            -H "Content-Type: application/json" 2>/dev/null || true)

        if [[ "$response" == *'"status":"purchased"'* ]]; then
            ((success++)) || true
        else
            ((failed++)) || true
        fi

        show_progress $i $total
        sleep 0.1
    done

    echo ""
    echo ""
    print_metric "Results: ${success} successful, ${failed} failed ($(( failed * 100 / total ))% error rate)"

    echo ""
    print_info "NRQL Queries to explore:"
    echo -e "  ${CYAN}SELECT percentage(count(*), WHERE status = 'failed') FROM NeedfulOrder SINCE 10 minutes ago${NC}"
    echo -e "  ${CYAN}SELECT count(*) FROM NeedfulOrder WHERE error = 'chaos_monkey' FACET chaos.fail_probability${NC}"
}

# =============================================================================
# DEMO SCENARIO 2: REGIONAL ANALYSIS
# =============================================================================

run_regional_analysis() {
    print_section "🗺️  SCENARIO 2: REGIONAL ANALYSIS"

    print_info "Generating purchases across all Brazilian regions"
    print_info "New Relic features: Custom Events, NRQL, Dashboards, Facets"
    echo ""

    local total=$REGIONAL_REQUESTS

    echo "  Generating ${total} purchases across 5 regions..."
    echo "  (South, Southeast, Northeast, North, Center-West)"
    echo ""

    for ((i=1; i<=total; i++)); do
        product_id=$(get_random_product)
        curl -s -X POST "${API_URL}/buy?product_id=${product_id}" \
            -H "Content-Type: application/json" > /dev/null 2>&1 &

        # Limit concurrent requests
        if (( i % 10 == 0 )); then
            wait
            show_progress $i $total
        fi
    done
    wait
    show_progress $total $total

    echo ""
    echo ""
    print_success "Regional data generated successfully"

    echo ""
    print_info "NRQL Queries to explore:"
    echo -e "  ${CYAN}SELECT count(*) FROM NeedfulOrder FACET region SINCE 10 minutes ago${NC}"
    echo -e "  ${CYAN}SELECT sum(price) FROM NeedfulOrder WHERE status = 'success' FACET region, state${NC}"
    echo -e "  ${CYAN}SELECT count(*) FROM NeedfulOrder FACET market_segment SINCE 10 minutes ago${NC}"
}

# =============================================================================
# DEMO SCENARIO 3: LOAD TESTING
# =============================================================================

run_load_testing() {
    print_section "⚡ SCENARIO 3: LOAD TESTING (BLACK FRIDAY)"

    print_info "Simulating high-traffic Black Friday scenario"
    print_info "New Relic features: APM Overview, Throughput, Response Time, Apdex"
    echo ""

    # Trigger simulation event
    print_info "Triggering Black Friday simulation event..."
    curl -s -X POST "${API_URL}/simulation/black-friday?intensity=${LOAD_REQUESTS}&error_rate=0.1" > /dev/null 2>&1
    print_success "Simulation event recorded"
    echo ""

    local total=$LOAD_REQUESTS
    local batch_size=20
    local batches=$((total / batch_size))

    echo "  Generating ${total} concurrent requests in ${batches} batches..."
    echo ""

    for ((batch=1; batch<=batches; batch++)); do
        # Each batch sends requests in parallel
        for ((i=1; i<=batch_size; i++)); do
            product_id=$(get_random_product)
            # Small chance of failure during load test
            if (( RANDOM % 10 == 0 )); then
                curl -s -X POST "${API_URL}/buy?product_id=${product_id}" \
                    -H "X-Fail-Probability: 0.1" \
                    -H "Content-Type: application/json" > /dev/null 2>&1 &
            else
                curl -s -X POST "${API_URL}/buy?product_id=${product_id}" \
                    -H "Content-Type: application/json" > /dev/null 2>&1 &
            fi
        done
        wait

        show_progress $((batch * batch_size)) $total
        sleep 0.2
    done

    echo ""
    echo ""
    print_success "Load test completed"

    echo ""
    print_info "NRQL Queries to explore:"
    echo -e "  ${CYAN}SELECT rate(count(*), 1 minute) as 'RPM' FROM Transaction TIMESERIES SINCE 10 minutes ago${NC}"
    echo -e "  ${CYAN}SELECT percentile(duration, 50, 90, 95, 99) FROM Transaction SINCE 10 minutes ago${NC}"
    echo -e "  ${CYAN}SELECT apdex(duration, 0.5) FROM Transaction TIMESERIES SINCE 10 minutes ago${NC}"
}

# =============================================================================
# DEMO SCENARIO 4: BUSINESS METRICS
# =============================================================================

run_business_metrics() {
    print_section "💰 SCENARIO 4: BUSINESS METRICS"

    print_info "Generating revenue and order data for business analytics"
    print_info "New Relic features: Custom Metrics, Custom Events, KPI Dashboards"
    echo ""

    local total=$BUSINESS_REQUESTS
    local revenue=0
    local orders=0

    echo "  Generating ${total} successful transactions..."
    echo ""

    for ((i=1; i<=total; i++)); do
        product_id=$(get_random_product)

        response=$(curl -s -X POST "${API_URL}/buy?product_id=${product_id}" \
            -H "Content-Type: application/json" 2>/dev/null || true)

        if [[ "$response" == *'"status":"purchased"'* ]]; then
            ((orders++)) || true
            price=$(echo "$response" | grep -o '"price":[0-9.]*' | cut -d':' -f2 || true)
            revenue=$(echo "$revenue + $price" | bc 2>/dev/null || echo $revenue)
        fi

        show_progress $i $total
        sleep 0.05
    done

    echo ""
    echo ""
    print_metric "Generated: ${orders} orders"

    echo ""
    print_info "NRQL Queries to explore:"
    echo -e "  ${CYAN}SELECT sum(price) as 'Revenue' FROM NeedfulOrder WHERE status = 'success' SINCE 10 minutes ago${NC}"
    echo -e "  ${CYAN}SELECT average(price) as 'AOV' FROM NeedfulOrder FACET region SINCE 10 minutes ago${NC}"
    echo -e "  ${CYAN}SELECT count(*) as 'Orders', sum(price) as 'Revenue' FROM NeedfulOrder FACET category${NC}"
}

# =============================================================================
# DEMO SCENARIO 5: PRODUCT ANALYTICS
# =============================================================================

run_product_analytics() {
    print_section "🔮 SCENARIO 5: PRODUCT & CURSE ANALYTICS"

    print_info "Generating data for product and curse level analysis"
    print_info "New Relic features: Custom Attributes, Faceted Analysis, Histograms"
    echo ""

    local requests_per_product=$((PRODUCT_REQUESTS / 5))

    echo "  Purchasing each product ${requests_per_product} times..."
    echo ""

    # Products with their curse levels for display
    declare -A products
    products[1]="Microscópio da Onisciência (Curse: 8)"
    products[2]="Creme de Beleza Zigerion (Curse: 5)"
    products[3]="Tênis Relativístico (Curse: 10)"
    products[4]="Torradeira do Amor (Curse: 4)"
    products[5]="Luvas do Midas Reverso (Curse: 3)"

    local total_curse=0

    for product_id in 1 2 3 4 5; do
        echo -e "  ${YELLOW}Product ${product_id}:${NC} ${products[$product_id]}"

        for ((i=1; i<=requests_per_product; i++)); do
            curl -s -X POST "${API_URL}/buy?product_id=${product_id}" \
                -H "Content-Type: application/json" > /dev/null 2>&1 &
        done
        wait

        print_success "  Completed ${requests_per_product} purchases"
    done

    echo ""
    print_success "Product analytics data generated"

    echo ""
    print_info "NRQL Queries to explore:"
    echo -e "  ${CYAN}SELECT sum(curse_level) as 'Total Curse' FROM NeedfulOrder FACET product_name SINCE 10 minutes ago${NC}"
    echo -e "  ${CYAN}SELECT histogram(curse_level, 10, 1) FROM NeedfulOrder SINCE 10 minutes ago${NC}"
    echo -e "  ${CYAN}SELECT count(*) FROM NeedfulOrder FACET curse_severity, price.tier SINCE 10 minutes ago${NC}"
    echo -e "  ${CYAN}SELECT sum(curse_level) FROM CurseReleased FACET victim_region TIMESERIES SINCE 10 minutes ago${NC}"
}

# =============================================================================
# COMBINED DEMO RUNNER
# =============================================================================

run_all_scenarios() {
    local start_time=$(date +%s)

    run_chaos_engineering
    sleep $SLEEP_BETWEEN_SCENARIOS

    run_regional_analysis
    sleep $SLEEP_BETWEEN_SCENARIOS

    run_load_testing
    sleep $SLEEP_BETWEEN_SCENARIOS

    run_business_metrics
    sleep $SLEEP_BETWEEN_SCENARIOS

    run_product_analytics

    local end_time=$(date +%s)
    local duration=$((end_time - start_time))

    print_section "📊 DEMO COMPLETE"

    print_success "All scenarios completed in ${duration} seconds"
    echo ""
    print_info "Total requests generated: approximately $((CHAOS_REQUESTS + REGIONAL_REQUESTS + LOAD_REQUESTS + BUSINESS_REQUESTS + PRODUCT_REQUESTS))"
    echo ""

    echo -e "${YELLOW}Next Steps:${NC}"
    echo "  1. Open New Relic One: https://one.newrelic.com"
    echo "  2. Navigate to APM > needful-things-backend"
    echo "  3. Explore Transactions, Errors, and Custom Events"
    echo "  4. Try the NRQL queries shown above"
    echo "  5. Build a dashboard using the query guide"
    echo ""

    echo -e "${YELLOW}Quick NRQL Queries:${NC}"
    echo -e "  ${CYAN}SELECT count(*) FROM NeedfulOrder FACET status SINCE 15 minutes ago${NC}"
    echo -e "  ${CYAN}SELECT sum(price) FROM NeedfulOrder WHERE status = 'success' FACET region${NC}"
    echo -e "  ${CYAN}SELECT count(*) FROM Transaction FACET name SINCE 15 minutes ago${NC}"
}

# =============================================================================
# QUICK DEMO (FEWER REQUESTS)
# =============================================================================

run_quick_demo() {
    CHAOS_REQUESTS=10
    REGIONAL_REQUESTS=20
    LOAD_REQUESTS=30
    BUSINESS_REQUESTS=15
    PRODUCT_REQUESTS=15

    print_info "Running QUICK demo with reduced request counts"
    run_all_scenarios
}

# =============================================================================
# FULL DEMO (MORE REQUESTS)
# =============================================================================

run_full_demo() {
    CHAOS_REQUESTS=50
    REGIONAL_REQUESTS=100
    LOAD_REQUESTS=200
    BUSINESS_REQUESTS=75
    PRODUCT_REQUESTS=50

    print_info "Running FULL demo with increased request counts"
    run_all_scenarios
}

# =============================================================================
# SHOW AVAILABLE SCENARIOS
# =============================================================================

show_help() {
    print_banner

    echo -e "${YELLOW}Usage:${NC}"
    echo "  ./run_demo.sh [scenario]"
    echo ""
    echo -e "${YELLOW}Available Scenarios:${NC}"
    echo "  (no argument)  Run all scenarios with default settings"
    echo "  chaos          Chaos Engineering - Error injection demo"
    echo "  regional       Regional Analysis - Geographic segmentation"
    echo "  load           Load Testing - Black Friday simulation"
    echo "  business       Business Metrics - Revenue and orders"
    echo "  product        Product Analytics - Curse levels and categories"
    echo "  quick          Quick demo (fewer requests, faster)"
    echo "  full           Full demo (more requests, comprehensive)"
    echo "  help           Show this help message"
    echo ""
    echo -e "${YELLOW}Environment Variables:${NC}"
    echo "  API_URL                    API endpoint (default: http://localhost:8000)"
    echo "  SLEEP_BETWEEN_SCENARIOS    Pause between scenarios (default: 2 seconds)"
    echo ""
    echo -e "${YELLOW}Examples:${NC}"
    echo "  ./run_demo.sh                    # Run all scenarios"
    echo "  ./run_demo.sh chaos              # Only chaos engineering"
    echo "  ./run_demo.sh quick              # Quick demo"
    echo "  API_URL=http://api:8000 ./run_demo.sh  # Custom API URL"
    echo ""
}

# =============================================================================
# MAIN
# =============================================================================

main() {
    print_banner
    check_api

    case "${1:-all}" in
        chaos)
            run_chaos_engineering
            ;;
        regional)
            run_regional_analysis
            ;;
        load)
            run_load_testing
            ;;
        business)
            run_business_metrics
            ;;
        product)
            run_product_analytics
            ;;
        quick)
            run_quick_demo
            ;;
        full)
            run_full_demo
            ;;
        help|--help|-h)
            show_help
            exit 0
            ;;
        all|"")
            run_all_scenarios
            ;;
        *)
            print_error "Unknown scenario: $1"
            show_help
            exit 1
            ;;
    esac
}

# Run main function
main "$@"
