"""
FastAPI application for Text2SQL service.
"""

import os
import logging
from typing import Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from database import DatabaseManager
from agent import Text2SQLAgent

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('/app/logs/app.log') if os.path.exists('/app/logs') else logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Global variables for database and agent
database_manager = None
text2sql_agent = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan events."""
    global database_manager, text2sql_agent
    
    # Startup
    try:
        logger.info("Initializing application...")
        
        # Initialize database
        database_url = os.getenv("DATABASE_URL", "sqlite:///operations_insights.db")
        database_manager = DatabaseManager(database_url)
        db = database_manager.initialize()
        
        # Initialize agent
        gemini_model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        text2sql_agent = Text2SQLAgent(db, gemini_model)
        
        logger.info("Application initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize application: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")

# Create FastAPI app with lifespan
app = FastAPI(
    title="Text2SQL Operations Insights API",
    description="AI-powered SQL query generation for operational insights",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class QueryRequest(BaseModel):
    """Request model for SQL queries."""
    question: str
    
    class Config:
        schema_extra = {
            "example": {
                "question": "Which department has the highest unresolved issues?"
            }
        }

class QueryResponse(BaseModel):
    """Response model for SQL queries."""
    question: str
    answer: str
    status: str

class DatabaseInfoResponse(BaseModel):
    """Response model for database information."""
    tables: list
    dialect: str
    table_info: dict

class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    message: str

# API Routes
@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint."""
    return {
        "message": "Text2SQL Operations Insights API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    try:
        if text2sql_agent is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Service not ready"
            )
        
        return HealthResponse(
            status="healthy",
            message="Service is running properly"
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Service unhealthy: {str(e)}"
        )

@app.post("/query", response_model=QueryResponse)
async def query_database(request: QueryRequest):
    """Process a natural language query and return SQL results."""
    try:
        if text2sql_agent is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Service not ready"
            )
        
        if not request.question.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Question cannot be empty"
            )
        
        result = text2sql_agent.query(request.question)
        
        return QueryResponse(
            question=result["question"],
            answer=result["answer"],
            status=result["status"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Query processing failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

@app.get("/database/info", response_model=DatabaseInfoResponse)
async def get_database_info():
    """Get information about the database schema."""
    try:
        if text2sql_agent is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Service not ready"
            )
        
        info = text2sql_agent.get_database_info()
        
        if "error" in info:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=info["error"]
            )
        
        return DatabaseInfoResponse(
            tables=info["tables"],
            dialect=info["dialect"],
            table_info=info["table_info"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Database info retrieval failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

@app.get("/examples")
async def get_example_queries():
    """Get example queries that can be asked."""
    return {
        "examples": [
            "Which department has the highest unresolved issues?",
            "What open issues exist in procurement?",
            "Show me unresolved issues older than 48 hours.",
            "Which workflows had the most audits?",
            "Why did Finance miss SLA in Q1?",
            "What are the critical routing gaps?",
            "Show me all overdue follow-up actions.",
            "Which department has the most pending actions?",
            "What are the main causes of audit issues?",
            "Show me all high severity routing gaps."
        ]
    }

if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=False,
        log_level="info"
    )
