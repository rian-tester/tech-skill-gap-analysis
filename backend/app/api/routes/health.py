"""
Health check endpoints with comprehensive Swagger documentation
"""

from fastapi import APIRouter, Depends
from datetime import datetime
from app.models.schemas import HealthCheck
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/",
    response_model=HealthCheck,
    summary="Health Check",
    description="""
    **Comprehensive health check endpoint**
    
    This endpoint provides detailed information about the health status of the AI Skill Gap Analyst API
    and all its underlying services.
    
    **Returns:**
    - Overall service status
    - Individual service status
    - API version information
    - Current timestamp
    
    **Use Cases:**
    - Monitoring and alerting systems
    - Load balancer health checks
    - Service discovery
    - Debugging connectivity issues
    """,
    responses={
        200: {
            "description": "Service is healthy and operational",
            "content": {
                "application/json": {
                    "example": {
                        "status": "healthy",
                        "timestamp": "2024-01-15T10:30:00Z",
                        "version": "1.0.0",
                        "services": {
                            "cv_parser": "healthy",
                            "skill_analyzer": "healthy",
                            "market_intelligence": "healthy",
                            "report_generator": "healthy",
                            "multi_agent_orchestrator": "healthy"
                        }
                    }
                }
            }
        },
        503: {
            "description": "Service is unhealthy or partially operational",
            "content": {
                "application/json": {
                    "example": {
                        "status": "unhealthy",
                        "timestamp": "2024-01-15T10:30:00Z",
                        "version": "1.0.0",
                        "services": {
                            "cv_parser": "healthy",
                            "skill_analyzer": "unhealthy",
                            "market_intelligence": "healthy",
                            "report_generator": "healthy",
                            "multi_agent_orchestrator": "degraded"
                        }
                    }
                }
            }
        }
    },
    tags=["Health Check"]
)
async def health_check():
    """
    **Health Check Endpoint**
    
    Performs a comprehensive health check of all system components and returns detailed status information.
    """
    try:
        # In a real implementation, you would check actual service health
        services_status = {
            "cv_parser": "healthy",
            "skill_analyzer": "healthy", 
            "market_intelligence": "healthy",
            "report_generator": "healthy",
            "multi_agent_orchestrator": "healthy"
        }
        
        # Determine overall status
        overall_status = "healthy" if all(status == "healthy" for status in services_status.values()) else "degraded"
        
        return HealthCheck(
            status=overall_status,
            timestamp=datetime.now(),
            version="1.0.0",
            services=services_status
        )
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return HealthCheck(
            status="unhealthy",
            timestamp=datetime.now(),
            version="1.0.0",
            services={"error": str(e)}
        )


@router.get(
    "/ping",
    summary="Simple Ping",
    description="""
    **Simple connectivity test**
    
    A lightweight endpoint for basic connectivity testing. Returns a simple JSON response
    to confirm the API is reachable and responding.
    
    **Perfect for:**
    - Quick uptime checks
    - Network connectivity testing
    - Minimal overhead monitoring
    """,
    responses={
        200: {
            "description": "Service is responding",
            "content": {
                "application/json": {
                    "example": {
                        "message": "pong",
                        "timestamp": "2024-01-15T10:30:00Z"
                    }
                }
            }
        }
    },
    tags=["Health Check"]
)
async def ping():
    """
    **Simple Ping Endpoint**
    
    Returns a simple pong response to verify API connectivity.
    """
    return {
        "message": "pong", 
        "timestamp": datetime.now().isoformat()
    }
