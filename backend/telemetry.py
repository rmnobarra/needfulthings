import uuid
from fastapi import FastAPI, Request
from starlette.middleware.base import BaseHTTPMiddleware
from opentelemetry import trace, metrics
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.exporter.prometheus import PrometheusMetricReader
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
from database import engine

def setup_telemetry(app: FastAPI):
    """
    Configures OpenTelemetry Tracing and Metrics (Prometheus).
    """
    # --- TRACING ---
    tracer_provider = TracerProvider()
    # Using Console Exporter for Traces (Logs to stdout)
    span_processor = BatchSpanProcessor(ConsoleSpanExporter())
    tracer_provider.add_span_processor(span_processor)
    trace.set_tracer_provider(tracer_provider)
    
    # --- METRICS (Prometheus) ---
    # PrometheusMetricReader automatically creates a /metrics endpoint visible to scrapers
    # However, in FastAPI/Python OTel, we often need to mount it manually or let the reader handle it.
    # The standard Python exporter works slightly differently than Go/Java.
    # We will instantiate the reader which registers itself to the global controller logic.
    reader = PrometheusMetricReader()
    meter_provider = MeterProvider(metric_readers=[reader])
    metrics.set_meter_provider(meter_provider)

    # --- INSTRUMENTATION ---
    # 1. Instrument FastAPI
    FastAPIInstrumentor.instrument_app(app, tracer_provider=tracer_provider, meter_provider=meter_provider)
    
    # 2. Instrument SQLAlchemy
    SQLAlchemyInstrumentor().instrument(engine=engine, tracer_provider=tracer_provider)
    
    # 3. Add Correlation ID
    app.add_middleware(CorrelationIdMiddleware)

class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
        
        span = trace.get_current_span()
        if span.is_recording():
            span.set_attribute("http.request.header.x_correlation_id", correlation_id)
            span.set_attribute("correlation_id", correlation_id)

        response = await call_next(request)
        response.headers["X-Correlation-ID"] = correlation_id
        return response