"""
LangGraph Workflow Integration
Enhances existing multi-agent system with LangGraph orchestration
"""

import logging
from typing import Dict, Any, TypedDict, Annotated
from datetime import datetime
import uuid

# Try different LangGraph import patterns for compatibility
try:
    from langgraph.graph import StateGraph, END
except ImportError:
    try:
        from langgraph import StateGraph, END
    except ImportError:
        from langgraph.graph.state import StateGraph
        from langgraph.constants import END

try:
    from langchain_core.messages import BaseMessage
except ImportError:
    # Fallback for older versions
    from langchain.schema import BaseMessage

logger = logging.getLogger(__name__)


class AnalysisState(TypedDict):
    """State that flows through the LangGraph workflow"""
    # Input data
    analysis_id: str
    file_content: bytes
    filename: str
    analysis_config: Dict[str, Any]
    
    # Intermediate results
    parsed_data: Dict[str, Any]
    extracted_skills: list
    market_insights: Dict[str, Any]
    
    # Final results
    analysis_result: Dict[str, Any]
    
    # Metadata
    processing_timestamp: str
    messages: Annotated[list[BaseMessage], "Processing messages"]


class LangGraphWorkflow:
    """
    LangGraph workflow that wraps existing agents
    """
    
    def __init__(self, agents: Dict[str, Any]):
        """Initialize with existing agents"""
        self.agents = agents
        self.workflow = self._build_workflow()
        logger.info("LangGraph workflow initialized")
    
    def _build_workflow(self) -> StateGraph:
        """Build the LangGraph workflow"""
        workflow = StateGraph(AnalysisState)
        
        # Add nodes for each processing step
        workflow.add_node("parse_cv", self._parse_cv_node)
        workflow.add_node("analyze_skills", self._analyze_skills_node)
        workflow.add_node("market_intelligence", self._market_intelligence_node)
        workflow.add_node("compile_results", self._compile_results_node)
        
        # Define the workflow edges
        workflow.add_edge("parse_cv", "analyze_skills")
        workflow.add_edge("analyze_skills", "market_intelligence")
        workflow.add_edge("market_intelligence", "compile_results")
        workflow.add_edge("compile_results", END)
        
        # Set entry point
        workflow.set_entry_point("parse_cv")
        
        return workflow.compile()
    
    async def _parse_cv_node(self, state: AnalysisState) -> AnalysisState:
        """CV parsing node using existing CV parser agent"""
        try:
            logger.info(f"LangGraph: Parsing CV - {state['filename']}")
            cv_parser = self.agents["cv_parser"]
            parsed_data = await cv_parser.parse_document(
                state["file_content"], 
                state["filename"]
            )
            
            state["parsed_data"] = parsed_data
            logger.info("LangGraph: CV parsing completed")
            return state
            
        except Exception as e:
            logger.error(f"LangGraph CV parsing failed: {str(e)}")
            raise
    
    async def _analyze_skills_node(self, state: AnalysisState) -> AnalysisState:
        """Skills analysis node using existing skill analyzer agent"""
        try:
            logger.info("LangGraph: Analyzing skills")
            skill_analyzer = self.agents["skill_analyzer"]
            extracted_skills = await skill_analyzer.extract_skills(
                cv_content=state["parsed_data"]
            )
            
            state["extracted_skills"] = extracted_skills
            logger.info(f"LangGraph: Skills analysis completed - {len(extracted_skills)} skills found")
            return state
            
        except Exception as e:
            logger.error(f"LangGraph skills analysis failed: {str(e)}")
            raise
    
    async def _market_intelligence_node(self, state: AnalysisState) -> AnalysisState:
        """Market intelligence node using existing market intelligence agent"""
        try:
            market_insights = {}
            
            # Check if market insights are requested
            if state["analysis_config"].get("include_market_insights", True):
                logger.info("LangGraph: Gathering market intelligence")
                
                try:
                    market_intelligence = self.agents["market_intelligence"]
                    
                    # Get top skills for market analysis
                    top_skills = [
                        skill.get("name", str(skill)) 
                        for skill in state["extracted_skills"][:5]
                    ]
                    
                    market_insights = await market_intelligence.get_real_time_job_market_data(
                        technical_role="Software Engineer",  # Default role
                        skills=top_skills,
                        location="Remote"
                    )
                    
                    logger.info("LangGraph: Market intelligence completed")
                    
                except Exception as e:
                    logger.warning(f"LangGraph market intelligence failed: {str(e)}")
                    market_insights = {}
            else:
                logger.info("LangGraph: Market intelligence skipped (disabled in config)")
            
            state["market_insights"] = market_insights
            return state
            
        except Exception as e:
            logger.error(f"LangGraph market intelligence node failed: {str(e)}")
            raise
    
    async def _compile_results_node(self, state: AnalysisState) -> AnalysisState:
        """Compile final results node"""
        try:
            logger.info("LangGraph: Compiling final results")
            
            # Import workflow processor methods for consistency
            from .workflow_processor import WorkflowProcessor
            temp_processor = WorkflowProcessor(self.agents)
            
            # Generate summary and recommendations using existing methods
            summary = await temp_processor._generate_cv_summary(
                state["parsed_data"], 
                state["extracted_skills"]
            )
            
            recommendations = await temp_processor._generate_cv_recommendations(
                state["extracted_skills"], 
                state["market_insights"]
            )
            
            confidence_metrics = temp_processor._calculate_confidence_metrics(
                state["extracted_skills"], 
                state["parsed_data"]
            )
            
            # Compile comprehensive result
            analysis_result = {
                "analysis_id": state["analysis_id"],
                "filename": state["filename"],
                "file_size": len(state["file_content"]),
                "processing_timestamp": state["processing_timestamp"],
                "personal_info": state["parsed_data"].get("personal_info", {}),
                "extracted_skills": state["extracted_skills"],
                "experience": state["parsed_data"].get("experience", []),
                "education": state["parsed_data"].get("education", []),
                "certifications": state["parsed_data"].get("certifications", []),
                "languages": state["parsed_data"].get("languages", []),
                "market_insights": state["market_insights"],
                "summary": summary,
                "recommendations": recommendations,
                "confidence_metrics": confidence_metrics,
                "processing_stats": {
                    "skills_found": len(state["extracted_skills"]),
                    "confidence_avg": sum(
                        skill.get("confidence_score", 0) 
                        for skill in state["extracted_skills"]
                    ) / max(len(state["extracted_skills"]), 1),
                    "market_insights_available": bool(state["market_insights"]),
                    "processing_time_seconds": 0,
                    "orchestrated_by": "LangGraph"
                }
            }
            
            state["analysis_result"] = analysis_result
            logger.info(f"LangGraph: Results compilation completed - {state['analysis_id']}")
            return state
            
        except Exception as e:
            logger.error(f"LangGraph results compilation failed: {str(e)}")
            raise
    
    async def process_cv_analysis(
        self, 
        file_content: bytes, 
        filename: str, 
        analysis_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Process CV analysis using LangGraph workflow
        """
        try:
            # Initialize state
            initial_state = AnalysisState(
                analysis_id=f"cv_{uuid.uuid4()}",
                file_content=file_content,
                filename=filename,
                analysis_config=analysis_config,
                parsed_data={},
                extracted_skills=[],
                market_insights={},
                analysis_result={},
                processing_timestamp=datetime.now().isoformat(),
                messages=[]
            )
            
            logger.info(f"LangGraph: Starting CV analysis workflow - {initial_state['analysis_id']}")
            
            # Execute workflow
            final_state = await self.workflow.ainvoke(initial_state)
            
            logger.info(f"LangGraph: CV analysis workflow completed - {final_state['analysis_id']}")
            return final_state["analysis_result"]
            
        except Exception as e:
            logger.error(f"LangGraph CV analysis workflow failed: {str(e)}")
            raise
    
    async def process_gap_analysis(self, gap_request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process gap analysis using existing workflow processor
        Note: This can be enhanced with LangGraph in future iterations
        """
        try:
            logger.info("LangGraph: Processing gap analysis (delegating to standard workflow)")
            
            # For now, delegate to existing workflow processor
            # This can be enhanced with a dedicated LangGraph workflow later
            from .workflow_processor import WorkflowProcessor
            temp_processor = WorkflowProcessor(self.agents)
            
            result = await temp_processor.process_gap_analysis_workflow(gap_request)
            
            # Add LangGraph metadata
            if isinstance(result, dict):
                result.setdefault("processing_stats", {})["orchestrated_by"] = "LangGraph (delegated)"
            
            return result
            
        except Exception as e:
            logger.error(f"LangGraph gap analysis failed: {str(e)}")
            raise
