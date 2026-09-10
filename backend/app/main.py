import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import MEDIA_DIR, ASSETS_DIR
from app.database import engine, Base
from app.crypto.signing import init_keys
from app.routers.tests import router as tests_router
from scripts.seed_demo_data import seed_demo_data

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("prism")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Initializing PRISM backend...")
    Base.metadata.create_all(bind=engine)
    init_keys()
    try:
        seed_demo_data(force=False)
    except Exception as e:
        logger.warning(f"Demo data seeding encountered notice: {e}")
    logger.info("PRISM backend initialized successfully.")
    yield
    # Shutdown
    logger.info("Shutting down PRISM backend.")

app = FastAPI(
    title="PRISM API — Presumptive Record and Image Sealing Module",
    description="Tamper-evident presumptive drug test classification and cryptographic sealing system (SIH PS 26231).",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for local frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve media files (raw and corrected images) and printable reference card assets
app.mount("/media", StaticFiles(directory=str(MEDIA_DIR)), name="media")
app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")

# Include API endpoints
app.include_router(tests_router)

@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "PRISM Backend",
        "reagent": "Marquis",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
