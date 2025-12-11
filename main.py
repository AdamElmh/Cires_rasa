from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.db.session import SessionLocal
from backend.db.models import EndpointConfig
from backend.outils.fetchers import fetch_data
from backend.routes import (
    chatRoute, dynamicRouter, agentRoute, buildingsRoute, checkPointsRoutes,
    dashboardRoute, patrolRoutes, preferences_groups, realtimeLocationRoute,
    enrichRoute, configRoute, intentsRoute, chatProxy, adminRoutes, endpointsRoutes, auth
)

app = FastAPI(title="TracUP Chat Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- DYNAMIC ROUTE LOADER ---
@app.on_event("startup")
def load_dynamic_routes():
    db = SessionLocal()
    endpoints = db.query(EndpointConfig).all()

    for ep in endpoints:
        async def dynamic_handler(payload: dict = None, ep=ep):
            return await fetch_data(
                method=ep.method,
                endpoint=ep.endpoint_url,
                payload=payload
            )

        app.add_api_route(
            path=ep.path,
            endpoint=dynamic_handler,
            methods=[ep.method]
        )

# --- STATIC ROUTERS ---
app.include_router(chatRoute.router, prefix="/chat", tags=["chat"])
app.include_router(dynamicRouter.router, prefix="/dynamic", tags=["dynamic"])
app.include_router(agentRoute.router, prefix="/agents", tags=["agents"])
app.include_router(buildingsRoute.router, prefix="/buildings", tags=["buildings"])
app.include_router(checkPointsRoutes.router, prefix="/checkpoints", tags=["checkpoints"])
app.include_router(dashboardRoute.router, prefix="/dashboard", tags=["dashboard"])
app.include_router(patrolRoutes.router, prefix="/patrols", tags=["patrols"])
app.include_router(preferences_groups.router, prefix="/prefs", tags=["preferences"])
app.include_router(realtimeLocationRoute.router, prefix="/realtime", tags=["realtime"])
app.include_router(enrichRoute.router, prefix="/nlu", tags=["nlu"])
app.include_router(configRoute.router)
app.include_router(intentsRoute.router)
app.include_router(chatProxy.router)
app.include_router(adminRoutes.router)
app.include_router(endpointsRoutes.router)
app.include_router(auth.router)
# app.include_router(auth.router)
@app.get("/")
async def root():
    return {"message": "Agent Management API is running"}
