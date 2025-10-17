"""
AI DevOps Agents - Agent Coordinator Service
Main FastAPI application
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

# Initialize FastAPI app
app = FastAPI(
    title="AI DevOps Agents - Agent Coordinator",
    description="Autonomous AI agents for software development and maintenance",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "AI DevOps Agents - Agent Coordinator",
        "version": "0.1.0",
        "status": "running",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    print("🚀 AI DevOps Agents - Agent Coordinator starting...")
    print("✅ Agent Coordinator ready!")

@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    print("👋 AI DevOps Agents - Agent Coordinator shutting down...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
