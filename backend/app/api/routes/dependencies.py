"""
Shared dependencies for analysis routes
"""

from fastapi import Depends
from app.services.orchestrator import MultiAgentOrchestrator
from app.services.results_storage import get_storage
import logging

logger = logging.getLogger(__name__)

# Initialize the multi-agent orchestrator
orchestrator = None


async def get_orchestrator():
    """Get or initialize the orchestrator"""
    global orchestrator
    if orchestrator is None:
        orchestrator = MultiAgentOrchestrator()
        await orchestrator.initialize()
    elif not orchestrator.initialized:
        await orchestrator.initialize()
    return orchestrator


async def get_results_storage():
    """Get results storage instance"""
    return await get_storage()
