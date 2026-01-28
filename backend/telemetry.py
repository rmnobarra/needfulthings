import os
import uuid
import newrelic.agent
from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

# =============================================================================
# NEW RELIC TAGS FOR DEMONSTRATION
# =============================================================================
# These tags enable rich filtering, segmentation, and dashboarding in New Relic
# Organized by category for demo scenarios

DEMO_TAGS = {
    # --- Service Identity Tags ---
    "service.name": "needful-backend",
    "service.type": "api",
    "service.framework": "fastapi",
    "service.language": "python",
    "service.version": "1.0.0",

    # --- Business Domain Tags ---
    "business.domain": "e-commerce",
    "business.vertical": "retail",
    "business.theme": "cursed-items",
    "business.market": "brazil",
    "business.currency": "BRL",

    # --- Team & Ownership Tags ---
    "team": "needful-things-demo",
    "owner": "platform-engineering",
    "cost_center": "observability-demo",

    # --- Environment Tags ---
    "environment": os.getenv("ENVIRONMENT", "demo"),
    "deployment.type": os.getenv("DEPLOYMENT_TYPE", "docker-compose"),
    "cloud.provider": os.getenv("CLOUD_PROVIDER", "local"),
    "cloud.region": os.getenv("CLOUD_REGION", "sa-east-1"),

    # --- Observability Demo Tags ---
    "demo.purpose": "new-relic-training",
    "demo.features": "apm,custom-metrics,custom-events,distributed-tracing,error-tracking",
    "demo.scenario.chaos": "enabled",
    "demo.scenario.load_test": "enabled",
    "demo.scenario.regional_analysis": "enabled",

    # --- Infrastructure Tags ---
    "infrastructure.container": "docker",
    "infrastructure.orchestrator": os.getenv("ORCHESTRATOR", "docker-compose"),
    "infrastructure.database": "postgresql",
    "infrastructure.database_version": "15",

    # --- Compliance & Security Tags ---
    "data.classification": "demo",
    "data.pii": "synthetic",
    "security.tier": "non-production",
}

# Product category to curse severity mapping for demo
CURSE_SEVERITY_MAP = {
    "Tecnologia Proibida": "high",
    "Beleza Cosmica": "medium",
    "Esportes Extremos": "critical",
    "Eletrodomésticos Sencientes": "low",
    "Acessórios Caóticos": "low",
}

# Region to market segment mapping
REGION_SEGMENT_MAP = {
    "South": "premium",
    "Southeast": "enterprise",
    "Northeast": "growth",
    "North": "emerging",
    "Center-West": "developing",
}


def setup_telemetry(app: FastAPI):
    """
    Configures New Relic APM for tracing and metrics with comprehensive tagging.
    """
    license_key = os.getenv("NEW_RELIC_LICENSE_KEY")
    app_name = os.getenv("NEW_RELIC_APP_NAME", "needful-things-backend")
    log_level = os.getenv("NEW_RELIC_LOG_LEVEL", "info")
    distributed_tracing = os.getenv("NEW_RELIC_DISTRIBUTED_TRACING_ENABLED", "true").lower() == "true"

    if not license_key:
        print("WARNING: NEW_RELIC_LICENSE_KEY not found. New Relic APM disabled.")
        return

    # Initialize New Relic agent programmatically
    newrelic.agent.initialize(
        config_file=None,
        environment=None,
        ignore_errors=True,
        log_file="stderr",
        log_level=log_level,
    )

    # Override settings programmatically
    settings = newrelic.agent.global_settings()
    settings.license_key = license_key
    settings.app_name = app_name
    settings.distributed_tracing.enabled = distributed_tracing
    settings.monitor_mode = True
    settings.transaction_tracer.enabled = True
    settings.error_collector.enabled = True
    settings.browser_monitoring.auto_instrument = False
    settings.slow_sql.enabled = True

    # Set entity tags (labels) for the application
    settings.labels = ";".join([f"{k}:{v}" for k, v in DEMO_TAGS.items() if v])

    # Add Correlation ID and Tags Middleware
    app.add_middleware(DemoTagsMiddleware)

    print(f"New Relic APM initialized for app: {app_name}")
    print(f"Demo tags configured: {len(DEMO_TAGS)} tags")


class DemoTagsMiddleware(BaseHTTPMiddleware):
    """
    Middleware that adds correlation IDs and demo tags to every transaction.
    """
    async def dispatch(self, request: Request, call_next):
        correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))

        # Add correlation ID
        newrelic.agent.add_custom_attribute("correlation_id", correlation_id)

        # Add base demo tags to every transaction
        for key, value in DEMO_TAGS.items():
            if value:
                newrelic.agent.add_custom_attribute(key, value)

        # Add request-specific tags
        newrelic.agent.add_custom_attribute("request.path", request.url.path)
        newrelic.agent.add_custom_attribute("request.method", request.method)

        # Detect and tag chaos engineering requests
        fail_probability = request.headers.get("X-Fail-Probability", "0")
        if float(fail_probability) > 0:
            newrelic.agent.add_custom_attribute("chaos.enabled", True)
            newrelic.agent.add_custom_attribute("chaos.fail_probability", float(fail_probability))
            newrelic.agent.add_custom_attribute("demo.scenario", "chaos-engineering")

        response = await call_next(request)
        response.headers["X-Correlation-ID"] = correlation_id
        return response


def record_custom_event(event_type: str, params: dict):
    """
    Record a custom event in New Relic with demo tags included.
    """
    # Merge demo tags with event params
    enriched_params = {**DEMO_TAGS, **params}

    # Add derived tags based on data
    if "category" in params:
        enriched_params["curse.severity"] = CURSE_SEVERITY_MAP.get(params["category"], "unknown")

    if "region" in params:
        enriched_params["market.segment"] = REGION_SEGMENT_MAP.get(params["region"], "unknown")

    if "price" in params:
        price = params["price"]
        if price < 200:
            enriched_params["price.tier"] = "budget"
        elif price < 1000:
            enriched_params["price.tier"] = "mid"
        else:
            enriched_params["price.tier"] = "premium"

    if "curse_level" in params:
        level = params["curse_level"]
        if level <= 3:
            enriched_params["curse.rating"] = "mild"
        elif level <= 6:
            enriched_params["curse.rating"] = "moderate"
        elif level <= 8:
            enriched_params["curse.rating"] = "severe"
        else:
            enriched_params["curse.rating"] = "catastrophic"

    newrelic.agent.record_custom_event(event_type, enriched_params)


def record_custom_metric(name: str, value: float, tags: dict = None):
    """
    Record a custom metric in New Relic.
    """
    newrelic.agent.record_custom_metric(f"Custom/{name}", value)

    # Also record with tags as attributes if provided
    if tags:
        for key, val in tags.items():
            newrelic.agent.add_custom_attribute(f"metric.{name}.{key}", val)


def add_custom_span_attribute(key: str, value):
    """
    Add a custom attribute to the current transaction/span.
    """
    newrelic.agent.add_custom_attribute(key, value)


def add_business_context(user=None, product=None, order=None):
    """
    Add rich business context to the current transaction for demo purposes.
    """
    if user:
        newrelic.agent.add_custom_attribute("user.region", user.region)
        newrelic.agent.add_custom_attribute("user.state", user.state)
        newrelic.agent.add_custom_attribute("user.market_segment", REGION_SEGMENT_MAP.get(user.region, "unknown"))
        newrelic.agent.add_custom_attribute("geo.region", user.region)
        newrelic.agent.add_custom_attribute("geo.state", user.state)
        if user.lat and user.long:
            newrelic.agent.add_custom_attribute("geo.lat", user.lat)
            newrelic.agent.add_custom_attribute("geo.long", user.long)

    if product:
        newrelic.agent.add_custom_attribute("product.id", product.id)
        newrelic.agent.add_custom_attribute("product.name", product.name)
        newrelic.agent.add_custom_attribute("product.category", product.category)
        newrelic.agent.add_custom_attribute("product.price", product.price)
        newrelic.agent.add_custom_attribute("product.curse_level", product.curse_level)
        newrelic.agent.add_custom_attribute("product.curse_severity", CURSE_SEVERITY_MAP.get(product.category, "unknown"))

        # Price tier
        if product.price < 200:
            newrelic.agent.add_custom_attribute("product.price_tier", "budget")
        elif product.price < 1000:
            newrelic.agent.add_custom_attribute("product.price_tier", "mid")
        else:
            newrelic.agent.add_custom_attribute("product.price_tier", "premium")

    if order:
        newrelic.agent.add_custom_attribute("order.id", order.id)
        newrelic.agent.add_custom_attribute("order.amount", order.amount)
        newrelic.agent.add_custom_attribute("order.status", order.status)
        newrelic.agent.add_custom_attribute("transaction.type", "purchase")
        newrelic.agent.add_custom_attribute("transaction.value", order.amount)


def notice_error(exception: Exception = None, attributes: dict = None):
    """
    Report an error to New Relic with demo tags included.
    """
    enriched_attributes = {**DEMO_TAGS, **(attributes or {})}
    newrelic.agent.notice_error(error=exception, attributes=enriched_attributes)


def tag_transaction(scenario: str, **kwargs):
    """
    Tag current transaction with a specific demo scenario.
    Useful for filtering in New Relic dashboards.

    Scenarios:
    - chaos-engineering: Failure injection testing
    - load-test: High volume stress testing
    - regional-analysis: Geographic segmentation
    - purchase-flow: Standard e-commerce transaction
    - error-tracking: Error handling demonstration
    """
    newrelic.agent.add_custom_attribute("demo.active_scenario", scenario)

    for key, value in kwargs.items():
        newrelic.agent.add_custom_attribute(f"scenario.{key}", value)
