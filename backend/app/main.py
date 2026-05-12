"""app/main.py — simplified app factory (no Redis lifespan)."""

from fastapi import FastAPI
from fastapi.routing import APIRoute
from starlette.middleware.cors import CORSMiddleware

from app.api.v1 import api_router
from app.core.bootstrap import collect_bootstrap_report, emit_bootstrap_events
from app.core.config import settings
from app.core.operational import SystemState


def custom_generate_unique_id(route: APIRoute) -> str:
    tag = route.tags[0] if route.tags else "default"
    return f"{tag}-{route.name}"


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Privacy-first workforce intelligence platform.",
    version="0.1.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    generate_unique_id_function=custom_generate_unique_id,
)


@app.on_event("startup")
def validate_runtime_contract() -> None:
    report = collect_bootstrap_report()
    emit_bootstrap_events(report.events)
    app.state.bootstrap_report = report
    if report.state == SystemState.FAILED:
        raise RuntimeError("Startup contract validation failed.")

if settings.all_cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.all_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(api_router, prefix=settings.API_V1_STR)
