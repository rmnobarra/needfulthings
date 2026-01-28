import random
import time
from fastapi import FastAPI, HTTPException, BackgroundTasks, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
import newrelic.agent

from telemetry import (
    setup_telemetry,
    record_custom_event,
    record_custom_metric,
    add_custom_span_attribute,
    add_business_context,
    tag_transaction,
    notice_error,
    REGION_SEGMENT_MAP,
    CURSE_SEVERITY_MAP,
)
from database import get_db, Base, engine
from models import Product, Order, User

# Ensure tables exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Needful Things API")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup Observability (New Relic APM with Demo Tags)
setup_telemetry(app)


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Health check endpoint - demonstrates basic transaction tagging."""
    tag_transaction("health-check", endpoint="health")
    try:
        db.execute("SELECT 1")
        add_custom_span_attribute("health.db_status", "connected")
        return {"status": "ok", "service": "needful-things-backend", "db": "connected"}
    except Exception:
        add_custom_span_attribute("health.db_status", "disconnected")
        raise HTTPException(status_code=503, detail="Database disconnected")


@app.get("/products")
@newrelic.agent.function_trace(name="db_list_products")
def get_products(db: Session = Depends(get_db)):
    """
    List all cursed products.
    Demonstrates: Function tracing, catalog browsing metrics.
    """
    tag_transaction("catalog-browse", endpoint="products")
    add_custom_span_attribute("transaction.type", "browse")

    products = db.query(Product).all()

    # Record browsing metrics
    record_custom_metric("catalog.views", 1)
    add_custom_span_attribute("catalog.product_count", len(products))

    # Record custom event for analytics
    record_custom_event("CatalogView", {
        "product_count": len(products),
        "action": "list_all"
    })

    return products


@app.post("/buy")
async def buy_product(
    product_id: int,
    db: Session = Depends(get_db),
    fail_probability: float = Header(0.0, alias="X-Fail-Probability")
):
    """
    Purchase a cursed item.

    Demonstrates:
    - Custom business metrics (revenue, orders, curse load)
    - Custom events with rich dimensional data
    - Chaos engineering (X-Fail-Probability header)
    - Error tracking with context
    - Geographic/regional segmentation
    - Transaction tagging for demo scenarios
    """
    start_time = time.time()

    # Tag transaction based on chaos engineering status
    if fail_probability > 0:
        tag_transaction("chaos-engineering",
                       fail_probability=fail_probability,
                       chaos_type="random_failure")
    else:
        tag_transaction("purchase-flow", endpoint="buy")

    # Add product ID to transaction
    add_custom_span_attribute("product_id", product_id)
    add_custom_span_attribute("transaction.type", "purchase")

    # 1. Chaos Engineering - Inject random failures for demo
    if random.random() < fail_probability:
        duration = time.time() - start_time

        # Record failed metrics with rich tags
        record_custom_metric("needful_orders_total", 1, {"status": "failed", "error": "chaos_monkey"})

        record_custom_event("NeedfulOrder", {
            "status": "failed",
            "error": "chaos_monkey",
            "error.type": "injected_failure",
            "chaos.fail_probability": fail_probability,
            "duration_seconds": duration,
            "product_id": product_id
        })

        notice_error(attributes={
            "error_type": "chaos_monkey",
            "chaos.enabled": True,
            "chaos.fail_probability": fail_probability
        })

        raise HTTPException(status_code=500, detail="Chaos Monkey struck this purchase!")

    # 2. Database Lookup
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        record_custom_metric("needful_orders_total", 1, {"status": "failed", "error": "not_found"})
        record_custom_event("NeedfulOrder", {
            "status": "failed",
            "error": "not_found",
            "error.type": "product_not_found",
            "product_id": product_id
        })
        raise HTTPException(status_code=404, detail="Product not found")

    # 3. Simulate User Selection (random Brazilian user)
    user = db.query(User).order_by(func.random()).first()
    if not user:
        user = User(name="Anonymous Soul", state="XX", region="Unknown")
        db.add(user)
        db.commit()

    # Add rich business context to transaction
    add_business_context(user=user, product=product)

    # Tag for regional analysis demo
    tag_transaction("regional-analysis",
                   region=user.region,
                   state=user.state,
                   market_segment=REGION_SEGMENT_MAP.get(user.region, "unknown"))

    # 4. Create Order Transaction
    try:
        order = Order(
            user_id=user.id,
            product_id=product.id,
            amount=product.price,
            status="completed"
        )
        db.add(order)
        db.commit()

        # Add order context
        add_business_context(order=order)

        duration = time.time() - start_time

        # --- RECORD METRICS IN NEW RELIC ---
        record_custom_metric("needful_orders_total", 1, {
            "status": "success",
            "region": user.region,
            "category": product.category
        })
        record_custom_metric("needful_revenue_total", product.price, {
            "region": user.region,
            "category": product.category
        })
        record_custom_metric("needful_curse_load_total", product.curse_level, {
            "product": product.name,
            "severity": CURSE_SEVERITY_MAP.get(product.category, "unknown")
        })
        record_custom_metric("needful_order_duration_seconds", duration, {
            "region": user.region,
            "status": "success"
        })

        # Record detailed custom event with ALL business dimensions
        record_custom_event("NeedfulOrder", {
            "status": "success",
            "region": user.region,
            "state": user.state,
            "product_name": product.name,
            "category": product.category,
            "price": product.price,
            "curse_level": product.curse_level,
            "order_id": order.id,
            "user_id": user.id,
            "duration_seconds": duration,
            # Derived tags for demo filtering
            "market_segment": REGION_SEGMENT_MAP.get(user.region, "unknown"),
            "curse_severity": CURSE_SEVERITY_MAP.get(product.category, "unknown"),
        })

        # Record curse release event (fun demo metric!)
        record_custom_event("CurseReleased", {
            "product_name": product.name,
            "curse_level": product.curse_level,
            "curse_severity": CURSE_SEVERITY_MAP.get(product.category, "unknown"),
            "victim_region": user.region,
            "victim_state": user.state,
        })

        return {
            "status": "purchased",
            "product": product.name,
            "curse_applied": True,
            "buyer_location": f"{user.region} ({user.state})",
            "curse_level": product.curse_level,
            "price": product.price
        }

    except Exception as e:
        db.rollback()
        duration = time.time() - start_time

        notice_error(e, {
            "product_id": product_id,
            "error_type": "db_error",
            "duration_seconds": duration
        })

        record_custom_metric("needful_orders_total", 1, {"status": "failed", "error": "db_error"})
        record_custom_event("NeedfulOrder", {
            "status": "failed",
            "error": "db_error",
            "error.type": "database_transaction_failed",
            "product_id": product_id,
            "duration_seconds": duration
        })

        raise HTTPException(status_code=500, detail="Database Transaction Failed")


@app.post("/simulation/black-friday")
async def trigger_black_friday(
    background_tasks: BackgroundTasks,
    intensity: int = 10,
    error_rate: float = 0.1
):
    """
    Trigger a Black Friday simulation for load testing.

    Demonstrates:
    - Load test scenario tagging
    - High-volume transaction metrics
    - Error rate injection
    """
    tag_transaction("load-test",
                   simulation="black-friday",
                   intensity=intensity,
                   error_rate=error_rate)

    record_custom_event("SimulationTriggered", {
        "simulation_type": "black-friday",
        "intensity": intensity,
        "error_rate": error_rate,
        "demo.scenario": "load-test"
    })

    record_custom_metric("simulation.triggered", 1, {
        "type": "black-friday",
        "intensity": intensity
    })

    return {
        "status": "Simulation triggered",
        "intensity": intensity,
        "error_rate": error_rate,
        "message": "Use client-side load generator with X-Fail-Probability header for chaos testing"
    }


@app.get("/demo/scenarios")
def list_demo_scenarios():
    """
    List available demo scenarios for New Relic demonstration.
    Useful endpoint for training sessions.
    """
    tag_transaction("demo-info", endpoint="scenarios")

    return {
        "available_scenarios": [
            {
                "name": "Chaos Engineering",
                "description": "Inject random failures to demonstrate error tracking",
                "how_to": "Add header 'X-Fail-Probability: 0.3' to /buy requests",
                "new_relic_features": ["Error Analytics", "Alerts", "Distributed Tracing"]
            },
            {
                "name": "Regional Analysis",
                "description": "Analyze purchase patterns by Brazilian region",
                "how_to": "Make multiple /buy requests and filter by region in New Relic",
                "new_relic_features": ["Custom Events", "NRQL", "Dashboards"]
            },
            {
                "name": "Load Testing",
                "description": "Simulate high traffic Black Friday scenario",
                "how_to": "POST to /simulation/black-friday with intensity parameter",
                "new_relic_features": ["APM Overview", "Throughput", "Response Time"]
            },
            {
                "name": "Business Metrics",
                "description": "Track revenue, orders, and curse levels",
                "how_to": "Query NeedfulOrder events or Custom metrics in NRQL",
                "new_relic_features": ["Custom Metrics", "Custom Events", "Dashboards"]
            },
            {
                "name": "Product Analytics",
                "description": "Analyze curse levels and product categories",
                "how_to": "Filter NeedfulOrder by product.category or curse_level",
                "new_relic_features": ["Custom Attributes", "Facets", "NRQL"]
            }
        ],
        "sample_nrql_queries": [
            "SELECT count(*) FROM NeedfulOrder FACET region SINCE 1 hour ago",
            "SELECT sum(price) FROM NeedfulOrder WHERE status = 'success' FACET category",
            "SELECT average(duration_seconds) FROM NeedfulOrder FACET product_name",
            "SELECT count(*) FROM NeedfulOrder WHERE error IS NOT NULL FACET error",
            "SELECT sum(curse_level) FROM NeedfulOrder FACET region TIMESERIES",
        ],
        "tags_available": [
            "service.name", "business.domain", "team", "environment",
            "region", "state", "product.category", "curse.severity",
            "price.tier", "market.segment", "demo.scenario"
        ]
    }
