# New Relic Tags & NRQL Query Guide

## Needful Things - Observability Demo Application

This guide provides comprehensive documentation for all tags, attributes, custom events, and metrics available in the Needful Things demo application for New Relic training and demonstrations.

---

## Table of Contents

1. [Overview](#overview)
2. [Demo Runner Script](#demo-runner-script)
3. [Entity Tags (Application Labels)](#entity-tags-application-labels)
4. [Transaction Attributes](#transaction-attributes)
5. [Custom Events](#custom-events)
6. [Custom Metrics](#custom-metrics)
7. [Demo Scenarios](#demo-scenarios)
8. [NRQL Query Examples](#nrql-query-examples)
9. [Dashboard Building Guide](#dashboard-building-guide)
10. [Alerting Examples](#alerting-examples)

---

## Overview

The Needful Things application is a cursed items e-commerce store designed to demonstrate New Relic's observability capabilities. It generates rich telemetry data including:

- **APM Transactions** with custom attributes
- **Custom Events** for business analytics
- **Custom Metrics** for operational insights
- **Error Tracking** with chaos engineering
- **Distributed Tracing** with correlation IDs

### Application Theme

| Aspect | Description |
|--------|-------------|
| **Business** | E-commerce store selling "cursed" items |
| **Market** | Brazil (5 regions, 14 states) |
| **Products** | 5 cursed items with varying curse levels |
| **Currency** | BRL (Brazilian Real) |

---

## Demo Runner Script

The project includes a comprehensive demo runner script that generates telemetry data for all scenarios.

### Location

```
scripts/run_demo.sh
```

### Basic Usage

```bash
# Run all scenarios with default settings
./scripts/run_demo.sh

# Show help and available options
./scripts/run_demo.sh help
```

### Available Scenarios

| Command | Scenario | Requests | Description |
|---------|----------|----------|-------------|
| `./scripts/run_demo.sh chaos` | Chaos Engineering | 20 | Injects random failures with varying probabilities |
| `./scripts/run_demo.sh regional` | Regional Analysis | 50 | Generates purchases across all Brazilian regions |
| `./scripts/run_demo.sh load` | Load Testing | 100 | Simulates Black Friday high-traffic scenario |
| `./scripts/run_demo.sh business` | Business Metrics | 30 | Generates revenue and order data |
| `./scripts/run_demo.sh product` | Product Analytics | 25 | Purchases all products for curse analysis |

### Intensity Modes

| Command | Mode | Total Requests | Use Case |
|---------|------|----------------|----------|
| `./scripts/run_demo.sh quick` | Quick | ~90 | Fast demo, testing |
| `./scripts/run_demo.sh` | Default | ~225 | Standard demonstration |
| `./scripts/run_demo.sh full` | Full | ~475 | Comprehensive demo with rich data |

### Environment Variables

```bash
# Custom API endpoint
API_URL=http://api:8000 ./scripts/run_demo.sh

# Adjust pause between scenarios (seconds)
SLEEP_BETWEEN_SCENARIOS=5 ./scripts/run_demo.sh
```

### Script Features

- **Colorized Output:** Visual feedback with progress bars
- **API Health Check:** Validates API availability before running
- **NRQL Suggestions:** Shows relevant queries after each scenario
- **Summary Report:** Displays total requests and next steps

### Example Output

```
╔══════════════════════════════════════════════════════════════════╗
║     🔮 NEEDFUL THINGS - NEW RELIC DEMO RUNNER 🔮                ║
╚══════════════════════════════════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  🐒 SCENARIO 1: CHAOS ENGINEERING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ℹ Injecting random failures to demonstrate error tracking
ℹ New Relic features: Error Analytics, Alerts, Distributed Tracing

  Progress: [████████████████████████████████████████] 100% (20/20)

📊 Results: 12 successful, 8 failed (40% error rate)

ℹ NRQL Queries to explore:
  SELECT percentage(count(*), WHERE status = 'failed') FROM NeedfulOrder
  SELECT count(*) FROM NeedfulOrder WHERE error = 'chaos_monkey' FACET chaos.fail_probability
```

### Running in CI/CD

```bash
# Non-interactive mode for CI pipelines
./scripts/run_demo.sh quick 2>&1 | tee demo-output.log

# Check exit code
if [ $? -eq 0 ]; then
  echo "Demo completed successfully"
fi
```

### Combining with New Relic CLI

```bash
# Run demo and then query results
./scripts/run_demo.sh quick

# Query results using newrelic CLI (if installed)
newrelic nrql query --query "SELECT count(*) FROM NeedfulOrder SINCE 15 minutes ago"
```

---

## Entity Tags (Application Labels)

Entity tags are attached to the application in New Relic APM and can be used for filtering and organizing services.

### Service Identity Tags

| Tag | Value | Description |
|-----|-------|-------------|
| `service.name` | `needful-backend` | Unique service identifier |
| `service.type` | `api` | Type of service (api, web, worker) |
| `service.framework` | `fastapi` | Web framework used |
| `service.language` | `python` | Programming language |
| `service.version` | `1.0.0` | Application version |

**NRQL Example:**
```sql
SELECT count(*) FROM Transaction
WHERE tags.service.name = 'needful-backend'
SINCE 1 hour ago
```

### Business Domain Tags

| Tag | Value | Description |
|-----|-------|-------------|
| `business.domain` | `e-commerce` | Business domain classification |
| `business.vertical` | `retail` | Industry vertical |
| `business.theme` | `cursed-items` | Application theme |
| `business.market` | `brazil` | Target market |
| `business.currency` | `BRL` | Transaction currency |

**NRQL Example:**
```sql
SELECT count(*) FROM Transaction
WHERE tags.business.domain = 'e-commerce'
FACET tags.business.market
```

### Team & Ownership Tags

| Tag | Value | Description |
|-----|-------|-------------|
| `team` | `needful-things-demo` | Responsible team |
| `owner` | `platform-engineering` | Service owner |
| `cost_center` | `observability-demo` | Cost allocation |

**NRQL Example:**
```sql
SELECT count(*) FROM Transaction
WHERE tags.team = 'needful-things-demo'
FACET name SINCE 1 day ago
```

### Environment Tags

| Tag | Values | Description |
|-----|--------|-------------|
| `environment` | `demo`, `development`, `staging`, `production` | Deployment environment |
| `deployment.type` | `docker-compose`, `kubernetes` | Deployment method |
| `cloud.provider` | `local`, `aws`, `gcp`, `azure` | Cloud provider |
| `cloud.region` | `sa-east-1`, `us-east-1`, etc. | Cloud region |

**NRQL Example:**
```sql
SELECT count(*) FROM Transaction
WHERE tags.environment = 'demo'
FACET tags.deployment.type
```

### Infrastructure Tags

| Tag | Value | Description |
|-----|-------|-------------|
| `infrastructure.container` | `docker` | Container runtime |
| `infrastructure.orchestrator` | `docker-compose`, `kubernetes` | Orchestrator |
| `infrastructure.database` | `postgresql` | Database type |
| `infrastructure.database_version` | `15` | Database version |

### Compliance & Security Tags

| Tag | Value | Description |
|-----|-------|-------------|
| `data.classification` | `demo` | Data classification level |
| `data.pii` | `synthetic` | PII indicator |
| `security.tier` | `non-production` | Security tier |

---

## Transaction Attributes

These attributes are added to every APM transaction and can be used for filtering and analysis.

### Request Context Attributes

| Attribute | Type | Example | Description |
|-----------|------|---------|-------------|
| `correlation_id` | string | `550e8400-e29b-41d4-a716-446655440000` | Unique request identifier |
| `request.path` | string | `/buy` | HTTP request path |
| `request.method` | string | `POST` | HTTP method |

**NRQL Example:**
```sql
SELECT * FROM Transaction
WHERE correlation_id = '550e8400-e29b-41d4-a716-446655440000'
```

### Geographic Attributes

| Attribute | Type | Values | Description |
|-----------|------|--------|-------------|
| `user.region` | string | `South`, `Southeast`, `Northeast`, `North`, `Center-West` | Brazilian region |
| `user.state` | string | `SP`, `RJ`, `RS`, `BA`, `PE`, etc. | Brazilian state (UF) |
| `user.market_segment` | string | `premium`, `enterprise`, `growth`, `emerging`, `developing` | Market segment |
| `geo.region` | string | Same as user.region | Geographic region |
| `geo.state` | string | Same as user.state | Geographic state |
| `geo.lat` | float | `-23.55` | Latitude coordinate |
| `geo.long` | float | `-46.63` | Longitude coordinate |

**Region to Market Segment Mapping:**

| Region | Market Segment | Description |
|--------|---------------|-------------|
| South | `premium` | High-value market |
| Southeast | `enterprise` | Enterprise customers |
| Northeast | `growth` | Growing market |
| North | `emerging` | Emerging market |
| Center-West | `developing` | Developing market |

**NRQL Example:**
```sql
SELECT count(*) FROM Transaction
WHERE user.region IS NOT NULL
FACET user.region, user.market_segment
SINCE 1 hour ago
```

### Product Attributes

| Attribute | Type | Example | Description |
|-----------|------|---------|-------------|
| `product.id` | integer | `1` | Product identifier |
| `product.name` | string | `Microscópio da Onisciência` | Product name |
| `product.category` | string | `Tecnologia Proibida` | Product category |
| `product.price` | float | `4999.90` | Product price (BRL) |
| `product.price_tier` | string | `budget`, `mid`, `premium` | Price tier |
| `product.curse_level` | integer | `8` | Curse intensity (1-10) |
| `product.curse_severity` | string | `low`, `medium`, `high`, `critical` | Curse severity |

**Price Tier Logic:**

| Price Range | Tier |
|-------------|------|
| < R$ 200 | `budget` |
| R$ 200 - R$ 999 | `mid` |
| ≥ R$ 1000 | `premium` |

**Curse Severity by Category:**

| Category | Severity |
|----------|----------|
| Tecnologia Proibida | `high` |
| Beleza Cosmica | `medium` |
| Esportes Extremos | `critical` |
| Eletrodomésticos Sencientes | `low` |
| Acessórios Caóticos | `low` |

**NRQL Example:**
```sql
SELECT count(*), sum(product.price) FROM Transaction
WHERE product.id IS NOT NULL
FACET product.category, product.price_tier
SINCE 1 hour ago
```

### Order Attributes

| Attribute | Type | Example | Description |
|-----------|------|---------|-------------|
| `order.id` | integer | `123` | Order identifier |
| `order.amount` | float | `4999.90` | Order total (BRL) |
| `order.status` | string | `completed` | Order status |
| `transaction.type` | string | `purchase`, `browse` | Transaction type |
| `transaction.value` | float | `4999.90` | Transaction value |

**NRQL Example:**
```sql
SELECT sum(order.amount) as 'Total Revenue' FROM Transaction
WHERE order.status = 'completed'
FACET user.region
SINCE 1 day ago
```

### Chaos Engineering Attributes

| Attribute | Type | Example | Description |
|-----------|------|---------|-------------|
| `chaos.enabled` | boolean | `true` | Chaos injection active |
| `chaos.fail_probability` | float | `0.3` | Failure probability |
| `demo.scenario` | string | `chaos-engineering` | Active demo scenario |
| `demo.active_scenario` | string | `chaos-engineering` | Current scenario |

**NRQL Example:**
```sql
SELECT count(*) FROM Transaction
WHERE chaos.enabled = true
FACET chaos.fail_probability
SINCE 1 hour ago
```

---

## Custom Events

Custom events provide detailed business analytics beyond APM transactions.

### NeedfulOrder Event

The primary business event for purchase analytics.

**Event Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `status` | string | `success` or `failed` |
| `region` | string | Brazilian region |
| `state` | string | Brazilian state |
| `product_name` | string | Product name |
| `category` | string | Product category |
| `price` | float | Purchase price |
| `curse_level` | integer | Curse intensity |
| `order_id` | integer | Order ID |
| `user_id` | integer | User ID |
| `duration_seconds` | float | Transaction duration |
| `market_segment` | string | Derived market segment |
| `curse_severity` | string | Derived curse severity |
| `price.tier` | string | Derived price tier |
| `curse.rating` | string | Derived curse rating |
| `error` | string | Error type (if failed) |
| `error.type` | string | Detailed error type |

**Curse Rating Logic:**

| Curse Level | Rating |
|-------------|--------|
| 1-3 | `mild` |
| 4-6 | `moderate` |
| 7-8 | `severe` |
| 9-10 | `catastrophic` |

**NRQL Examples:**

```sql
-- Total orders by status
SELECT count(*) FROM NeedfulOrder FACET status SINCE 1 hour ago

-- Revenue by region
SELECT sum(price) as 'Revenue' FROM NeedfulOrder
WHERE status = 'success'
FACET region
SINCE 1 day ago

-- Average order value by category
SELECT average(price) FROM NeedfulOrder
WHERE status = 'success'
FACET category

-- Error analysis
SELECT count(*) FROM NeedfulOrder
WHERE status = 'failed'
FACET error, error.type

-- Orders over time by region
SELECT count(*) FROM NeedfulOrder
FACET region
TIMESERIES 5 minutes
SINCE 1 hour ago

-- Curse level distribution
SELECT histogram(curse_level, 10, 1) FROM NeedfulOrder
WHERE status = 'success'

-- Top products by revenue
SELECT sum(price) as 'Revenue', count(*) as 'Orders'
FROM NeedfulOrder
WHERE status = 'success'
FACET product_name
SINCE 1 day ago

-- Price tier analysis
SELECT count(*), sum(price) FROM NeedfulOrder
FACET `price.tier`
SINCE 1 hour ago

-- Market segment performance
SELECT count(*), average(price), sum(price) FROM NeedfulOrder
WHERE status = 'success'
FACET market_segment

-- Transaction duration percentiles
SELECT percentile(duration_seconds, 50, 90, 95, 99)
FROM NeedfulOrder
WHERE status = 'success'
FACET region
```

### CurseReleased Event

Fun event tracking curse levels released into the world.

**Event Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `product_name` | string | Product that released curse |
| `curse_level` | integer | Curse intensity |
| `curse_severity` | string | Severity rating |
| `victim_region` | string | Affected region |
| `victim_state` | string | Affected state |

**NRQL Examples:**

```sql
-- Total curse load by product
SELECT sum(curse_level) as 'Total Curse Load'
FROM CurseReleased
FACET product_name
SINCE 1 day ago

-- Curse distribution by severity
SELECT count(*) FROM CurseReleased
FACET curse_severity

-- Most cursed regions
SELECT sum(curse_level) FROM CurseReleased
FACET victim_region
SINCE 1 day ago

-- Curse load over time
SELECT sum(curse_level) FROM CurseReleased
TIMESERIES 5 minutes
SINCE 1 hour ago

-- Catastrophic curse tracking
SELECT count(*) FROM CurseReleased
WHERE curse_severity = 'critical'
FACET product_name, victim_region
```

### CatalogView Event

Product catalog browsing analytics.

**Event Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `product_count` | integer | Number of products viewed |
| `action` | string | View action type |

**NRQL Examples:**

```sql
-- Catalog views over time
SELECT count(*) FROM CatalogView
TIMESERIES 5 minutes
SINCE 1 hour ago

-- Average products per view
SELECT average(product_count) FROM CatalogView
SINCE 1 day ago
```

### SimulationTriggered Event

Load test simulation tracking.

**Event Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `simulation_type` | string | Type of simulation |
| `intensity` | integer | Simulation intensity |
| `error_rate` | float | Configured error rate |
| `demo.scenario` | string | Demo scenario name |

**NRQL Examples:**

```sql
-- Simulation history
SELECT * FROM SimulationTriggered
SINCE 1 day ago

-- Simulations by type
SELECT count(*) FROM SimulationTriggered
FACET simulation_type
SINCE 1 week ago
```

---

## Custom Metrics

Custom metrics are recorded for operational monitoring.

### Business Metrics

| Metric Name | Type | Unit | Description |
|-------------|------|------|-------------|
| `Custom/needful_orders_total` | Counter | count | Total orders |
| `Custom/needful_revenue_total` | Counter | BRL | Total revenue |
| `Custom/needful_curse_load_total` | Counter | count | Total curse released |
| `Custom/needful_order_duration_seconds` | Gauge | seconds | Order processing time |
| `Custom/catalog.views` | Counter | count | Catalog page views |
| `Custom/simulation.triggered` | Counter | count | Simulations triggered |

**NRQL Examples:**

```sql
-- Orders metric over time
SELECT rate(count(newrelic.timeslice.value), 1 minute)
FROM Metric
WHERE metricTimesliceName = 'Custom/needful_orders_total'
TIMESERIES

-- Revenue metric
SELECT sum(newrelic.timeslice.value)
FROM Metric
WHERE metricTimesliceName = 'Custom/needful_revenue_total'
SINCE 1 day ago
```

---

## Demo Scenarios

### 1. Chaos Engineering Demo

**Purpose:** Demonstrate error tracking and alerting capabilities.

**How to trigger:**
```bash
# 30% failure rate
curl -X POST "http://localhost:8000/buy?product_id=1" \
     -H "X-Fail-Probability: 0.3"

# 50% failure rate
curl -X POST "http://localhost:8000/buy?product_id=2" \
     -H "X-Fail-Probability: 0.5"
```

**NRQL Queries:**
```sql
-- Error rate analysis
SELECT percentage(count(*), WHERE status = 'failed') as 'Error Rate'
FROM NeedfulOrder
TIMESERIES 1 minute
SINCE 30 minutes ago

-- Chaos-specific errors
SELECT count(*) FROM NeedfulOrder
WHERE error = 'chaos_monkey'
FACET `chaos.fail_probability`
SINCE 1 hour ago

-- Error impact on regions
SELECT count(*) FROM NeedfulOrder
WHERE status = 'failed'
FACET region, error
SINCE 1 hour ago
```

**New Relic Features to Show:**
- Error Analytics
- Distributed Tracing
- Alert Conditions
- Error Inbox

### 2. Regional Analysis Demo

**Purpose:** Demonstrate geographic segmentation and business analytics.

**How to trigger:**
```bash
# Make multiple purchases (random users from different regions)
for i in {1..50}; do
  curl -s -X POST "http://localhost:8000/buy?product_id=$((RANDOM % 5 + 1))" &
done
wait
```

**NRQL Queries:**
```sql
-- Regional revenue distribution
SELECT sum(price) as 'Revenue' FROM NeedfulOrder
WHERE status = 'success'
FACET region
SINCE 1 hour ago

-- Regional order patterns (pie chart)
SELECT count(*) FROM NeedfulOrder
FACET region
SINCE 1 hour ago

-- State-level analysis
SELECT count(*), sum(price) FROM NeedfulOrder
WHERE status = 'success'
FACET state
SINCE 1 hour ago

-- Market segment comparison
SELECT count(*) as 'Orders',
       sum(price) as 'Revenue',
       average(price) as 'AOV'
FROM NeedfulOrder
WHERE status = 'success'
FACET market_segment

-- Regional product preferences
SELECT count(*) FROM NeedfulOrder
WHERE status = 'success'
FACET region, product_name
SINCE 1 day ago

-- Geographic heatmap data
SELECT count(*) FROM Transaction
WHERE geo.lat IS NOT NULL
FACET geo.lat, geo.long
SINCE 1 hour ago
```

**New Relic Features to Show:**
- Custom Events
- NRQL Queries
- Dashboard Widgets (Pie, Bar, Table)
- Faceted Analysis

### 3. Load Testing Demo

**Purpose:** Demonstrate performance monitoring and auto-scaling correlation.

**How to trigger:**
```bash
# Trigger simulation
curl -X POST "http://localhost:8000/simulation/black-friday?intensity=100&error_rate=0.1"

# Generate load
for i in {1..100}; do
  curl -s -X POST "http://localhost:8000/buy?product_id=$((RANDOM % 5 + 1))" \
       -H "X-Fail-Probability: 0.1" &
done
wait
```

**NRQL Queries:**
```sql
-- Throughput over time
SELECT rate(count(*), 1 minute) as 'RPM'
FROM Transaction
WHERE name LIKE '%buy%'
TIMESERIES 1 minute
SINCE 30 minutes ago

-- Response time percentiles
SELECT percentile(duration, 50, 90, 95, 99)
FROM Transaction
WHERE name LIKE '%buy%'
TIMESERIES 1 minute
SINCE 30 minutes ago

-- Error rate during load
SELECT percentage(count(*), WHERE error IS NOT NULL)
FROM Transaction
TIMESERIES 1 minute
SINCE 30 minutes ago

-- Apdex score
SELECT apdex(duration, 0.5)
FROM Transaction
TIMESERIES 1 minute
SINCE 30 minutes ago
```

**New Relic Features to Show:**
- APM Overview
- Throughput Charts
- Response Time Analysis
- Apdex Scoring

### 4. Business Metrics Demo

**Purpose:** Demonstrate custom metrics and business KPI tracking.

**NRQL Queries:**
```sql
-- Revenue dashboard
SELECT sum(price) as 'Total Revenue' FROM NeedfulOrder
WHERE status = 'success'
SINCE 1 day ago

-- Revenue over time
SELECT sum(price) FROM NeedfulOrder
WHERE status = 'success'
TIMESERIES 1 hour
SINCE 1 day ago

-- Average Order Value (AOV)
SELECT average(price) as 'AOV' FROM NeedfulOrder
WHERE status = 'success'
FACET region
SINCE 1 day ago

-- Conversion funnel
SELECT
  filter(count(*), WHERE name LIKE '%products%') as 'Views',
  filter(count(*), WHERE name LIKE '%buy%') as 'Purchases'
FROM Transaction
SINCE 1 day ago

-- Top selling products
SELECT count(*) as 'Units', sum(price) as 'Revenue'
FROM NeedfulOrder
WHERE status = 'success'
FACET product_name
SINCE 1 day ago

-- Hourly revenue pattern
SELECT sum(price) FROM NeedfulOrder
WHERE status = 'success'
FACET hourOf(timestamp)
SINCE 1 week ago
```

**New Relic Features to Show:**
- Custom Dashboards
- Business KPIs
- Trend Analysis
- Comparative Analysis

### 5. Product Analytics Demo

**Purpose:** Demonstrate product-level analytics and curse tracking.

**NRQL Queries:**
```sql
-- Curse level analysis
SELECT sum(curse_level) as 'Total Curse',
       average(curse_level) as 'Avg Curse',
       count(*) as 'Orders'
FROM NeedfulOrder
WHERE status = 'success'
FACET product_name

-- Category performance
SELECT count(*) as 'Orders',
       sum(price) as 'Revenue',
       average(curse_level) as 'Avg Curse'
FROM NeedfulOrder
WHERE status = 'success'
FACET category

-- Price tier distribution
SELECT count(*) FROM NeedfulOrder
FACET `price.tier`
SINCE 1 day ago

-- Curse severity impact
SELECT count(*), sum(curse_level) FROM NeedfulOrder
FACET curse_severity
SINCE 1 day ago

-- Most dangerous products (by curse)
SELECT sum(curse_level) as 'Total Curse Released'
FROM CurseReleased
FACET product_name
SINCE 1 week ago

-- Curse load by region over time
SELECT sum(curse_level) FROM CurseReleased
FACET victim_region
TIMESERIES 1 hour
SINCE 1 day ago
```

---

## Dashboard Building Guide

### Recommended Dashboard Layout

#### Row 1: Key Metrics (Billboard Widgets)
```sql
-- Total Revenue
SELECT sum(price) as 'Revenue (BRL)' FROM NeedfulOrder WHERE status = 'success' SINCE 1 day ago

-- Total Orders
SELECT count(*) as 'Orders' FROM NeedfulOrder WHERE status = 'success' SINCE 1 day ago

-- Error Rate
SELECT percentage(count(*), WHERE status = 'failed') as 'Error Rate %' FROM NeedfulOrder SINCE 1 day ago

-- Average Order Value
SELECT average(price) as 'AOV (BRL)' FROM NeedfulOrder WHERE status = 'success' SINCE 1 day ago

-- Total Curse Load
SELECT sum(curse_level) as 'Curse Released' FROM CurseReleased SINCE 1 day ago
```

#### Row 2: Time Series Charts
```sql
-- Revenue over time (Area Chart)
SELECT sum(price) FROM NeedfulOrder WHERE status = 'success' TIMESERIES 1 hour SINCE 1 day ago

-- Orders over time (Line Chart)
SELECT count(*) FROM NeedfulOrder FACET status TIMESERIES 5 minutes SINCE 1 hour ago

-- Response Time (Line Chart)
SELECT average(duration) * 1000 as 'ms' FROM Transaction TIMESERIES 5 minutes SINCE 1 hour ago
```

#### Row 3: Distribution Charts
```sql
-- Orders by Region (Pie Chart)
SELECT count(*) FROM NeedfulOrder FACET region SINCE 1 day ago

-- Revenue by Category (Bar Chart)
SELECT sum(price) FROM NeedfulOrder WHERE status = 'success' FACET category SINCE 1 day ago

-- Curse Severity Distribution (Pie Chart)
SELECT count(*) FROM NeedfulOrder FACET curse_severity SINCE 1 day ago
```

#### Row 4: Tables
```sql
-- Top Products Table
SELECT count(*) as 'Orders', sum(price) as 'Revenue', average(curse_level) as 'Avg Curse'
FROM NeedfulOrder WHERE status = 'success' FACET product_name SINCE 1 day ago

-- Regional Performance Table
SELECT count(*) as 'Orders', sum(price) as 'Revenue', average(price) as 'AOV'
FROM NeedfulOrder WHERE status = 'success' FACET region, market_segment SINCE 1 day ago

-- Error Summary Table
SELECT count(*) as 'Count', latest(timestamp) as 'Last Seen'
FROM NeedfulOrder WHERE status = 'failed' FACET error, error.type SINCE 1 day ago
```

---

## Alerting Examples

### Critical Alerts

```sql
-- High Error Rate Alert
SELECT percentage(count(*), WHERE status = 'failed')
FROM NeedfulOrder
-- Threshold: > 10% for 5 minutes

-- Revenue Drop Alert
SELECT sum(price) FROM NeedfulOrder
WHERE status = 'success'
-- Threshold: < baseline by 50%

-- High Latency Alert
SELECT percentile(duration_seconds, 95) FROM NeedfulOrder
-- Threshold: > 2 seconds for 5 minutes
```

### Warning Alerts

```sql
-- Elevated Chaos Errors
SELECT count(*) FROM NeedfulOrder
WHERE error = 'chaos_monkey'
-- Threshold: > 10 in 5 minutes

-- Curse Load Spike
SELECT sum(curse_level) FROM CurseReleased
-- Threshold: > 100 in 5 minutes

-- Regional Anomaly
SELECT count(*) FROM NeedfulOrder
FACET region
-- Threshold: Anomaly detection
```

---

## Quick Reference Card

### Most Used Queries

| Purpose | Query |
|---------|-------|
| Total Orders | `SELECT count(*) FROM NeedfulOrder SINCE 1 day ago` |
| Revenue | `SELECT sum(price) FROM NeedfulOrder WHERE status='success'` |
| Error Rate | `SELECT percentage(count(*), WHERE status='failed') FROM NeedfulOrder` |
| By Region | `... FACET region` |
| Over Time | `... TIMESERIES 5 minutes` |
| Top N | `... FACET product_name LIMIT 5` |

### Key Event Types

| Event | Description |
|-------|-------------|
| `Transaction` | APM transactions |
| `NeedfulOrder` | Purchase events |
| `CurseReleased` | Curse tracking |
| `CatalogView` | Product views |
| `TransactionError` | Errors |

### Key Attributes

| Attribute | Available On |
|-----------|--------------|
| `region` | NeedfulOrder, Transaction |
| `product_name` | NeedfulOrder, CurseReleased |
| `status` | NeedfulOrder |
| `price` | NeedfulOrder |
| `curse_level` | NeedfulOrder, CurseReleased |
| `error` | NeedfulOrder |

---

## API Endpoints Reference

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/products` | GET | List products |
| `/buy?product_id=N` | POST | Purchase product |
| `/simulation/black-friday` | POST | Trigger load test |
| `/demo/scenarios` | GET | List demo scenarios |

### Headers

| Header | Purpose | Example |
|--------|---------|---------|
| `X-Fail-Probability` | Chaos injection | `0.3` (30% failures) |
| `X-Correlation-ID` | Request tracing | UUID |

---

## Support

For questions about this demo application:
- Check `/demo/scenarios` endpoint for live documentation
- Review `telemetry.py` for tag definitions
- Consult New Relic documentation for NRQL syntax

---

*Generated for Needful Things - New Relic Observability Demo*
