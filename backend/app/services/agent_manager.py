"""
Agent Manager for Multi-Agent System
Handles initialization and management of AI agents
"""

import logging
from typing import Dict, Any
from .cv_parser import CVParser
from .skill_analyzer import SkillAnalyzer
from .enhanced_market_intelligence import EnhancedMarketIntelligence
from .report_generator import ReportGenerator

logger = logging.getLogger(__name__)


class AgentManager:
    """
    Manages initialization and lifecycle of AI agents
    """
    
    def __init__(self):
        """Initialize the agent manager"""
        self.agents = {}
        self.initialized = False
        logger.info("Agent Manager initialized")
    
    async def initialize_agents(self) -> Dict[str, Any]:
        """Initialize all agents and return agent dictionary"""
        try:
            logger.info("Initializing AI agents...")
            
            # Create agent instances
            self.agents = {
                "cv_parser": CVParser(),
                "skill_analyzer": SkillAnalyzer(),
                "market_intelligence": EnhancedMarketIntelligence(),
                "report_generator": ReportGenerator()
            }
            
            # Initialize vector store for market intelligence
            market_agent = self.agents["market_intelligence"]
            await market_agent.initialize_vector_store()
            
            self.initialized = True
            logger.info("All agents initialized successfully")
            
            return self.agents
            
        except Exception as e:
            logger.error(f"Agent initialization failed: {str(e)}")
            raise
    
    def get_agent(self, agent_name: str) -> Any:
        """Get specific agent by name"""
        if not self.initialized:
            raise RuntimeError("Agents not initialized. Call initialize_agents() first.")
        
        return self.agents.get(agent_name)
    
    def get_all_agents(self) -> Dict[str, Any]:
        """Get all agents"""
        if not self.initialized:
            raise RuntimeError("Agents not initialized. Call initialize_agents() first.")
        
        return self.agents
    
    async def cleanup(self):
        """Cleanup agent resources"""
        try:
            logger.info("Cleaning up agent resources...")
            
            # Cleanup market intelligence vector store
            if "market_intelligence" in self.agents:
                market_agent = self.agents["market_intelligence"]
                if hasattr(market_agent, 'cleanup'):
                    await market_agent.cleanup()
            
            self.agents.clear()
            self.initialized = False
            logger.info("Agent cleanup completed")
            
        except Exception as e:
            logger.error(f"Agent cleanup failed: {str(e)}")
    
    def is_initialized(self) -> bool:
        """Check if agents are initialized"""
        return self.initialized
