import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from engine.routes.intents import router as intents_router
from engine.routes.escalations import router as escalations_router
from engine.routes.decisions import router as decisions_router
from engine.routes.stream import router as stream_router
from engine.routes.reconcile import router as reconcile_router
from engine.routes.policy import router as policy_router
from engine.services.reconcile import reconcile_service

app = FastAPI(
    title="SEB-CHENEB Intent Firewall",
    description="The intent firewall and policy governor layer for onchain AI agents.",
    version="1.0.0"
)

# Enable CORS for Next.js console
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(intents_router)
app.include_router(escalations_router)
app.include_router(decisions_router)
app.include_router(stream_router)
app.include_router(reconcile_router)
app.include_router(policy_router)

@app.on_event("startup")
async def startup_event():
    """Start background periodic reconciliation sweep."""
    async def bg_sweep():
        while True:
            await asyncio.sleep(5.0)
            await reconcile_service.sweep()
    asyncio.create_task(bg_sweep())

@app.get("/")
async def root():
    return {
        "status": "online",
        "system": "SEB-CHENEB Intent Firewall",
        "mcp_surface": "engine.mcp_server",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("engine.main:app", host="0.0.0.0", port=8000, reload=True)
