"""
Main analysis router - Aggregates all analysis endpoints
"""

from fastapi import APIRouter

from app.api.routes.cv_routes import router as cv_router
from app.api.routes.gap_routes import router as gap_router
from app.api.routes.market_routes import router as market_router
from app.api.routes.fulltest_routes import router as fulltest_router
from app.api.routes.health import router as health_router

# Create main router
router = APIRouter()

# Include all analysis routes
router.include_router(cv_router, tags=["CV Analysis"])
router.include_router(gap_router, tags=["Gap Analysis"])
router.include_router(market_router, tags=["Market Intelligence"])
router.include_router(fulltest_router, tags=["Full System Test"])
router.include_router(health_router, tags=["Health Check"])
