"""
Multi-Agent Orchestrator - Enhanced with LangGraph
"""

import logging
from typing import Dict, Any
from .agent_manager import AgentManager
from .workflow_processor import WorkflowProcessor

logger = logging.getLogger(__name__)


class MultiAgentOrchestrator:
    """
    Enhanced orchestrator that uses LangGraph for workflow coordination
    """
    
    def __init__(self):
        """Initialize the multi-agent orchestrator"""
        self.agent_manager = AgentManager()
        self.workflow_processor = None
        self.langgraph_workflow = None
        self.agents = {}
        self.initialized = False
        self.use_langgraph = True  # Flag to enable/disable LangGraph
        logger.info("Multi-Agent Orchestrator initialized")
    
    async def initialize(self):
        """Initialize the orchestrator and all agents"""
        try:
            # Initialize agents through agent manager
            self.agents = await self.agent_manager.initialize_agents()
            
            # Initialize workflow processor with agents (backward compatibility)
            self.workflow_processor = WorkflowProcessor(self.agents)
            
            # Initialize LangGraph workflow if available
            if self.use_langgraph:
                try:
                    from .langgraph_workflow import LangGraphWorkflow
                    self.langgraph_workflow = LangGraphWorkflow(self.agents)
                    logger.info("LangGraph workflow initialized successfully")
                except ImportError as ie:
                    logger.warning(f"LangGraph not available: {ie}. Falling back to standard workflow.")
                    self.use_langgraph = False
                except Exception as e:
                    logger.warning(f"LangGraph initialization failed: {e}. Falling back to standard workflow.")
                    self.use_langgraph = False
            
            self.initialized = True
            orchestration_type = "LangGraph" if self.use_langgraph else "Standard"
            logger.info(f"Multi-Agent Orchestrator fully initialized ({orchestration_type} mode)")
            
        except Exception as e:
            logger.error(f"Orchestrator initialization failed: {str(e)}")
            raise
    
    async def process_cv_upload(
        self, 
        file_content: bytes, 
        filename: str, 
        analysis_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Process CV upload through LangGraph workflow or fallback to standard workflow
        """
        if not self.initialized:
            raise RuntimeError("Orchestrator not initialized. Call initialize() first.")
        
        try:
            # Use LangGraph workflow if available
            if self.use_langgraph and self.langgraph_workflow:
                logger.info("Processing CV upload with LangGraph workflow")
                return await self.langgraph_workflow.process_cv_analysis(
                    file_content, filename, analysis_config
                )
            
            # Fallback to standard workflow processor
            else:
                logger.info("Processing CV upload with standard workflow")
                return await self.workflow_processor.process_cv_upload_workflow(
                    file_content, filename, analysis_config
                )
                
        except Exception as e:
            logger.error(f"CV upload processing failed: {str(e)}")
            raise
    
    async def perform_gap_analysis(self, gap_request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform gap analysis through LangGraph workflow or fallback to standard workflow
        """
        if not self.initialized:
            raise RuntimeError("Orchestrator not initialized. Call initialize() first.")
        
        try:
            # Use LangGraph workflow if available
            if self.use_langgraph and self.langgraph_workflow:
                logger.info("Processing gap analysis with LangGraph workflow")
                return await self.langgraph_workflow.process_gap_analysis(gap_request)
            
            # Fallback to standard workflow processor
            else:
                logger.info("Processing gap analysis with standard workflow")
                return await self.workflow_processor.process_gap_analysis_workflow(gap_request)
                
        except Exception as e:
            logger.error(f"Gap analysis processing failed: {str(e)}")
            raise
    
    async def generate_report(self, analysis_data: Dict[str, Any], report_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate report using the report generator agent
        """
        if not self.initialized:
            raise RuntimeError("Orchestrator not initialized. Call initialize() first.")
        
        report_generator = self.agents.get("report_generator")
        if not report_generator:
            raise RuntimeError("Report generator not available")
        
        return await report_generator.generate_comprehensive_report(analysis_data, report_config)
    
    def get_agent(self, agent_name: str) -> Any:
        """Get specific agent by name"""
        return self.agent_manager.get_agent(agent_name)
    
    async def cleanup(self):
        """Cleanup orchestrator resources"""
        try:
            if self.agent_manager:
                await self.agent_manager.cleanup()
            
            self.workflow_processor = None
            self.agents.clear()
            self.initialized = False
            logger.info("Orchestrator cleanup completed")
            
        except Exception as e:
            logger.error(f"Orchestrator cleanup failed: {str(e)}")
    
    def is_ready(self) -> bool:
        """Check if orchestrator is ready for processing"""
        return self.initialized and self.agent_manager.is_initialized()
    
    def get_status(self) -> Dict[str, Any]:
        """Get orchestrator status"""
        return {
            "initialized": self.initialized,
            "agents_available": list(self.agents.keys()) if self.agents else [],
            "workflow_processor_ready": self.workflow_processor is not None,
            "langgraph_workflow_ready": self.langgraph_workflow is not None,
            "using_langgraph": self.use_langgraph,
            "agent_manager_ready": self.agent_manager.is_initialized()
        }
