import asyncio
import random
import time
from typing import Optional
from fastapi import FastAPI, HTTPException, BackgroundTasks, Header, Response, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from opentelemetry import trace, metrics
from opentelemetry.trace import Status, StatusCode

from telemetry import setup_telemetry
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

# Setup Observability
setup_telemetry(app)
tracer = trace.get_tracer("needful.shop")
meter = metrics.get_meter("needful.shop.business")

# --- DEFINE BUSINESS METRICS ---
sales_counter = meter.create_counter(
    "needful_orders_total",
    description="Total number of cursed items sold",
    unit="1"
)

revenue_counter = meter.create_counter(
    "needful_revenue_total",
    description="Total revenue accumulated",
    unit="BRL"
)

curse_counter = meter.create_counter(
    "needful_curse_load_total",
    description="Accumulated curse level released into the world",
    unit="1"
)

order_duration_histogram = meter.create_histogram(
    "needful_order_duration_seconds",
    description="Time taken to process a purchase",
    unit="s"
)


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute("SELECT 1")
        return {"status": "ok", "service": "needful-things-backend", "db": "connected"}
    except Exception:
        raise HTTPException(status_code=503, detail="Database disconnected")

@app.get("/products")
def get_products(db: Session = Depends(get_db)):
    with tracer.start_as_current_span("db_list_products"):
        products = db.query(Product).all()
        return products

@app.post("/buy")
async def buy_product(
    product_id: int, 
    db: Session = Depends(get_db),
    fail_probability: float = Header(0.0, alias="X-Fail-Probability")
):
    start_time = time.time()
    
    with tracer.start_as_current_span("process_purchase") as span:
        span.set_attribute("product_id", product_id)
        
        # 1. Chaos Engineering
        if random.random() < fail_probability:
            span.set_status(Status(StatusCode.ERROR, "Chaos Monkey Failure"))
            # Record failed metric
            sales_counter.add(1, {"status": "failed", "error": "chaos_monkey"})
            raise HTTPException(status_code=500, detail="Chaos Monkey struck this purchase!")
            
        # 2. Database Lookup
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            span.set_status(Status(StatusCode.ERROR, "Product Not Found"))
            sales_counter.add(1, {"status": "failed", "error": "not_found"})
            raise HTTPException(status_code=404, detail="Product not found")
        
        # 3. Simulate User Selection
        user = db.query(User).order_by(func.random()).first()
        if not user:
             user = User(name="Anonymous Soul", state="XX", region="Unknown")
             db.add(user)
             db.commit()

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
            
            # --- UPDATE METRICS ---
            # Business tags for dimensional slicing
            labels = {
                "region": user.region, 
                "state": user.state,
                "product_name": product.name,
                "category": product.category,
                "status": "success"
            }
            
            sales_counter.add(1, labels)
            revenue_counter.add(product.price, {"category": product.category, "region": user.region})
            curse_counter.add(product.curse_level, {"product_name": product.name})
            
            duration = time.time() - start_time
            order_duration_histogram.record(duration, labels)
            
            span.add_event("Payment Persisted", {"order_id": order.id})
            
            return {
                "status": "purchased", 
                "product": product.name, 
                "curse_applied": True,
                "buyer_location": f"{user.region} ({user.state})"
            }
        except Exception as e:
            db.rollback()
            span.record_exception(e)
            sales_counter.add(1, {"status": "failed", "error": "db_error"})
            raise HTTPException(status_code=500, detail="Database Transaction Failed")

@app.post("/simulation/black-friday")
async def trigger_black_friday(
    background_tasks: BackgroundTasks, 
    intensity: int = 10, 
    error_rate: float = 0.1
):
    return {"status": "Simulation triggered (Use client-side load for full DB stress)"}

# Manual metrics endpoint (Prometheus scrapes this)
from prometheus_client import make_asgi_app
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

