"""
Quick start script for the Mobile Data Segmentation API
"""
import uvicorn
from app.core.config import settings

if __name__ == "__main__":
    print("=" * 80)
    print(f"Starting {settings.APP_NAME}")
    print(f"Version: {settings.APP_VERSION}")
    print("=" * 80)
    print(f"\nAPI Documentation: http://{settings.API_HOST}:{settings.API_PORT}/docs")
    print(f"ReDoc: http://{settings.API_HOST}:{settings.API_PORT}/redoc")
    print(f"Health Check: http://{settings.API_HOST}:{settings.API_PORT}/api/v1/health")
    print("\nPress Ctrl+C to stop the server\n")
    print("=" * 80)
    
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD,
        log_level="info"
    )

