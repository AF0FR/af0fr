from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import ALLOWED_ORIGINS, ALLOWED_ORIGIN_REGEX
from app.routes import azimuth, cw, gateway_cw, gcw_log, membership, net_control, system
from app.schema import initialize_schema


def create_app() -> FastAPI:
    app = FastAPI(title="AF0FR API")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[origin.strip() for origin in ALLOWED_ORIGINS],
        allow_origin_regex=ALLOWED_ORIGIN_REGEX or None,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    def startup():
        initialize_schema()
        membership.initialize()
        gcw_log.initialize()

    @app.on_event("startup")
    async def start_mail():
        app.state.mail_worker = membership.start_worker()

    @app.on_event("shutdown")
    async def stop_mail():
        app.state.mail_worker.cancel()

    app.include_router(system.router)
    app.include_router(net_control.router)
    app.include_router(cw.router)
    app.include_router(azimuth.router)
    app.include_router(gateway_cw.router)
    app.include_router(membership.router)
    app.include_router(gcw_log.router)

    return app


app = create_app()
