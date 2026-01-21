"""
Mobile Data Segmentation API

FastAPI application for querying and segmenting mobile data from parquet files
with geospatial polygon filtering and time range queries.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.api.routes import router
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan context manager
    Handles startup and shutdown events
    """
    # Startup
    print("=" * 80)
    print(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"Data path: {settings.data_path_obj}")
    print(f"API prefix: {settings.API_V1_PREFIX}")
    print("=" * 80)
    
    yield
    
    # Shutdown
    print("Shutting down application...")
    # Close any open connections
    from app.services.data_service import data_service
    data_service.close()


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    Mobile Data Segmentation API provides endpoints to query and segment mobile device users
    based on geospatial and temporal criteria.
    
    ## Features
    
    * **Polygon-based queries**: Find users within a geographic polygon
    * **Time range filtering**: Query data for specific time periods
    * **Advanced filters**: Filter by accuracy, carrier, country, etc.
    * **Efficient processing**: Uses DuckDB for fast parquet file queries
    * **Geospatial operations**: Precise point-in-polygon calculations using Shapely
    
    ## Data Schema
    
    The mobile data contains the following fields:
    - `maid`: Mobile Advertising ID (user identifier)
    - `latitude`/`longitude`: Geographic coordinates
    - `timestamp`: Unix timestamp
    - `horizontal_accuracy`: Location accuracy in meters
    - `country`, `carrier`, `geohash`, etc.
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)


# Include API routes
app.include_router(
    router,
    prefix=settings.API_V1_PREFIX,
    tags=["Mobile Data Queries"]
)


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint - API information
    """
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
        "health": f"{settings.API_V1_PREFIX}/health"
    }


@app.get("/ping", tags=["Health"])
async def ping():
    """
    Simple ping endpoint for load balancers
    """
    return {"ping": "pong"}


# Custom exception handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Handle 404 errors"""
    return JSONResponse(
        status_code=404,
        content={
            "error": "Not Found",
            "message": "The requested resource was not found",
            "path": str(request.url.path)
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Handle 500 errors"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "An internal server error occurred"
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD
    )

