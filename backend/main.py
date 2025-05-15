"""
Entry point for IntelliPrep FastAPI application.
"""
import uvicorn
import os

if __name__ == "__main__":
    # Get port from environment or use default
    port = int(os.getenv("PORT", 8080))
    
    # Run the FastAPI application with uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )
