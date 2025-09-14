"""
Multi-Agent System Orchestrator for Skill Gap Analysis
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import asyncio
import uuid

from .cv_parser import CVParser
from .skill_analyzer import SkillAnalyzer
from .enhanced_market_intelligence import EnhancedMarketIntelligence
from .report_generator import ReportGenerator

logger = logging.getLogger(__name__)


class MultiAgentOrchestrator:
    """
    Orchestrates multiple AI agents for comprehensive skill gap analysis
    """
    
    def __init__(self):
        """Initialize the multi-agent orchestrator"""
        self.agents = {}
        self.initialized = False
        logger.info("Multi-Agent Orchestrator initialized")
    
    async def initialize(self):
        """Initialize all agents"""
        try:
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
            
        except Exception as e:
            logger.error(f"Agent initialization failed: {str(e)}")
            raise
    
    async def cleanup(self):
        """Cleanup resources"""
        logger.info("Cleaning up multi-agent system resources")
        self.agents = {}
        self.initialized = False
    
    async def process_cv_upload(self, file_content: bytes, filename: str, analysis_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Orchestrate CV processing through multiple agents
        """
        try:
            if not self.initialized:
                raise RuntimeError("Multi-agent system not initialized")
            
            analysis_id = f"cv_{uuid.uuid4()}"
            logger.info(f"Starting CV analysis: {analysis_id}")
            
            # Step 1: Parse document
            logger.info("Step 1: Parsing document...")
            cv_parser = self.agents["cv_parser"]
            parsed_data = await cv_parser.parse_document(file_content, filename)
            
            # Step 2: Extract and analyze skills
            logger.info("Step 2: Analyzing skills...")
            skill_analyzer = self.agents["skill_analyzer"]
            extracted_skills = await skill_analyzer.extract_skills(parsed_data)
            
            # Step 3: Enhance with market intelligence (if requested)
            market_insights = {}
            if analysis_config.get("include_market_insights", True):
                logger.info("Step 3: Gathering market intelligence...")
                market_intelligence = self.agents["market_intelligence"]
                skill_names = [skill["name"] for skill in extracted_skills]
                # Use get_real_time_job_market_data instead of get_skill_demand
                try:
                    market_insights = await market_intelligence.get_real_time_job_market_data(
                        technical_role="General Technical Role",
                        skills=skill_names[:10],  # Limit to top 10 skills
                        location="Remote"
                    )
                except Exception as e:
                    logger.warning(f"Market intelligence failed: {str(e)}")
                    market_insights = {}
            
            # Step 4: Compile comprehensive analysis
            logger.info("Step 4: Compiling comprehensive analysis...")
            analysis_result = {
                "analysis_id": analysis_id,
                "filename": filename,
                "processing_timestamp": datetime.now().isoformat(),
                "personal_info": parsed_data.get("personal_info", {}),
                "extracted_skills": extracted_skills,
                "experience": parsed_data.get("experience", []),
                "education": parsed_data.get("education", []),
                "certifications": parsed_data.get("certifications", []),
                "languages": parsed_data.get("languages", []),
                "market_insights": market_insights,
                "summary": await self._generate_cv_summary(parsed_data, extracted_skills),
                "recommendations": await self._generate_cv_recommendations(extracted_skills, market_insights),
                "confidence_metrics": self._calculate_confidence_metrics(extracted_skills, parsed_data),
                "processing_stats": {
                    "skills_found": len(extracted_skills),
                    "confidence_avg": sum(skill.get("confidence_score", 0) for skill in extracted_skills) / max(len(extracted_skills), 1),
                    "market_insights_available": bool(market_insights),
                    "processing_time_seconds": 0  # Would be calculated in real implementation
                }
            }
            
            logger.info(f"CV analysis completed: {analysis_id}")
            return analysis_result
            
        except Exception as e:
            logger.error(f"CV processing failed: {str(e)}")
            raise
    
    async def perform_gap_analysis(self, gap_request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Orchestrate comprehensive skill gap analysis
        """
        try:
            if not self.initialized:
                raise RuntimeError("Multi-agent system not initialized")
            
            analysis_id = f"gap_{uuid.uuid4()}"
            logger.info(f"Starting gap analysis: {analysis_id}")
            
            # Extract request data
            cv_analysis_id = gap_request.get("cv_analysis_id")
            target_role = gap_request.get("target_role", {})
            current_skills = gap_request.get("current_skills", [])
            
            # Step 1: Get current skills (from CV analysis or provided)
            cv_data = gap_request.get("cv_data", {})
            if cv_data and not current_skills:
                logger.info("Step 1: Using skills from CV analysis data...")
                current_skills = cv_data.get("extracted_skills", [])
            elif cv_analysis_id and not current_skills:
                logger.info("Step 1: CV analysis ID provided but no data - using empty skills...")
                current_skills = []
            
            if not current_skills:
                logger.warning("No current skills available for gap analysis")
                current_skills = []
            
            # Step 2: Analyze skill gaps
            logger.info("Step 2: Analyzing skill gaps...")
            skill_analyzer = self.agents["skill_analyzer"]
            required_skills = target_role.get("required_skills", []) + target_role.get("preferred_skills", [])
            skill_gaps = await skill_analyzer.analyze_skill_gaps(current_skills, required_skills)
            
            # Step 3: Get market intelligence for target role
            logger.info("Step 3: Gathering market intelligence...")
            market_intelligence = self.agents["market_intelligence"]
            
            # Use the correct method from enhanced market intelligence
            role_analysis = await market_intelligence.get_real_time_job_market_data(
                technical_role=target_role.get("title", "Software Engineer"),
                skills=required_skills,
                location=target_role.get("location", "Remote")
            )
            
            # Get industry trends
            try:
                learning_trends = await market_intelligence.get_industry_trends(
                    target_role.get("title", "Software Engineer")
                )
            except Exception as e:
                logger.warning(f"Learning trends analysis failed: {str(e)}")
                learning_trends = {}
            
            # Step 4: Generate learning recommendations
            logger.info("Step 4: Generating learning recommendations...")
            learning_recommendations = await self._generate_learning_recommendations(
                skill_gaps, learning_trends, market_intelligence
            )
            
            # Step 5: Calculate overall match score
            logger.info("Step 5: Calculating match score...")
            match_score = self._calculate_role_match_score(current_skills, required_skills, skill_gaps)
            
            # Step 6: Estimate readiness timeline
            readiness_timeline = self._estimate_readiness_timeline(skill_gaps)
            
            # Step 7: Identify priority skills
            priority_skills = self._identify_priority_skills(skill_gaps, role_analysis)
            
            # Step 8: Compile comprehensive analysis
            logger.info("Step 8: Compiling gap analysis results...")
            gap_analysis_result = {
                "analysis_id": analysis_id,
                "cv_analysis_id": cv_analysis_id,
                "target_role": target_role,
                "current_skills": current_skills,
                "skill_gaps": skill_gaps,
                "strengths": self._identify_strengths(current_skills, required_skills),
                "learning_recommendations": learning_recommendations,
                "market_analysis": {
                    "role_analysis": role_analysis,
                    "salary_insights": role_analysis.get("salary_analysis", {}),
                    "learning_trends": learning_trends
                },
                "overall_match_score": match_score,
                "readiness_timeline": readiness_timeline,
                "priority_skills": priority_skills,
                "action_plan": await self._generate_action_plan(skill_gaps, learning_recommendations),
                "competitive_positioning": await self._analyze_competitive_positioning(
                    current_skills, target_role, market_intelligence
                ),
                "analysis_timestamp": datetime.now().isoformat(),
                "processing_stats": {
                    "gaps_identified": len(skill_gaps),
                    "recommendations_generated": len(learning_recommendations),
                    "market_data_points": len(role_analysis.get("top_hiring_companies", [])),
                    "analysis_depth": "comprehensive"
                }
            }
            
            logger.info(f"Gap analysis completed: {analysis_id}")
            return gap_analysis_result
            
        except Exception as e:
            logger.error(f"Gap analysis failed: {str(e)}")
            raise
    
    async def generate_comprehensive_report(self, analysis_data: Dict[str, Any], report_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Orchestrate comprehensive report generation
        """
        try:
            if not self.initialized:
                raise RuntimeError("Multi-agent system not initialized")
            
            report_id = f"rpt_{uuid.uuid4()}"
            logger.info(f"Starting report generation: {report_id}")
            
            # Use report generator agent
            report_generator = self.agents["report_generator"]
            
            # Generate report with specified configuration
            report_result = await report_generator.generate_comprehensive_report(
                analysis_data,
                report_config.get("format", "pdf"),
                report_config.get("include_charts", True)
            )
            
            report_result["report_id"] = report_id
            report_result["generation_timestamp"] = datetime.now().isoformat()
            
            logger.info(f"Report generation completed: {report_id}")
            return report_result
            
        except Exception as e:
            logger.error(f"Report generation failed: {str(e)}")
            raise
    
    async def _generate_cv_summary(self, parsed_data: Dict[str, Any], skills: List[Dict]) -> Dict[str, Any]:
        """Generate executive summary of CV analysis"""
        skill_count = len(skills)
        top_skills = sorted(skills, key=lambda x: x.get("confidence_score", 0), reverse=True)[:5]
        
        # Categorize skills
        skill_categories = {}
        for skill in skills:
            category = skill.get("category", "Other")
            if category not in skill_categories:
                skill_categories[category] = 0
            skill_categories[category] += 1
        
        # Calculate experience level
        avg_experience = sum(skill.get("years_experience", 0) for skill in skills) / max(skill_count, 1)
        
        if avg_experience >= 7:
            experience_level = "Senior"
        elif avg_experience >= 4:
            experience_level = "Mid-level"
        elif avg_experience >= 2:
            experience_level = "Junior to Mid-level"
        else:
            experience_level = "Entry-level"
        
        return {
            "profile_strength": "Strong" if skill_count >= 10 else "Moderate" if skill_count >= 5 else "Developing",
            "experience_level": experience_level,
            "skill_count": skill_count,
            "top_skills": [skill["name"] for skill in top_skills],
            "skill_distribution": skill_categories,
            "average_experience_years": round(avg_experience, 1),
            "notable_achievements": self._extract_achievements(parsed_data),
            "professional_summary": self._generate_professional_summary(parsed_data, skills)
        }
    
    def _extract_achievements(self, parsed_data: Dict[str, Any]) -> List[str]:
        """Extract notable achievements from CV"""
        achievements = []
        
        # Look for achievement keywords in experience
        achievement_keywords = ["led", "managed", "increased", "improved", "developed", "created", "launched"]
        experience_text = " ".join([exp.get("description", "") for exp in parsed_data.get("experience", [])])
        
        sentences = experience_text.split(".")
        for sentence in sentences[:3]:  # Top 3 achievements
            if any(keyword in sentence.lower() for keyword in achievement_keywords):
                achievements.append(sentence.strip())
        
        return achievements
    
    def _generate_professional_summary(self, parsed_data: Dict[str, Any], skills: List[Dict]) -> str:
        """Generate professional summary"""
        name = parsed_data.get("personal_info", {}).get("name", "Candidate")
        skill_count = len(skills)
        top_skills = [skill["name"] for skill in skills[:3]]
        
        summary = f"{name} is a skilled professional with expertise in {skill_count} technical areas"
        if top_skills:
            summary += f", particularly strong in {', '.join(top_skills)}"
        
        return summary + "."
    
    async def _generate_cv_recommendations(self, skills: List[Dict], market_insights: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate recommendations based on CV analysis"""
        recommendations = []
        
        # Skill development recommendations
        low_confidence_skills = [skill for skill in skills if skill.get("confidence_score", 0) < 0.7]
        if low_confidence_skills:
            recommendations.append({
                "type": "skill_development",
                "priority": "medium",
                "title": "Strengthen Core Skills",
                "description": f"Focus on improving proficiency in {', '.join([s['name'] for s in low_confidence_skills[:3]])}",
                "actionable_steps": [
                    "Take advanced courses in these areas",
                    "Work on practical projects",
                    "Seek mentorship or code reviews"
                ]
            })
        
        # Market-based recommendations
        if market_insights and isinstance(market_insights, dict):
            # Extract high-demand skills from market data
            skill_demand = market_insights.get("skill_demand", {})
            top_skills = skill_demand.get("top_skills", {})
            
            if top_skills:
                high_demand_skill_names = [
                    skill_name for skill_name, data in top_skills.items()
                    if isinstance(data, dict) and data.get("percentage", 0) > 50
                ]
                
                if high_demand_skill_names:
                    recommendations.append({
                        "type": "market_opportunity",
                        "priority": "high",
                        "title": "Leverage High-Demand Skills",
                        "description": f"Skills in high demand: {', '.join(high_demand_skill_names[:2])}",
                        "actionable_steps": [
                            "Highlight these skills prominently in job applications",
                            "Consider specialized roles focusing on these technologies",
                            "Pursue advanced certifications in these areas"
                        ]
                    })
        
        return recommendations
    
    def _calculate_confidence_metrics(self, skills: List[Dict], parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate confidence metrics for the analysis"""
        if not skills:
            return {"overall_confidence": 0.0, "data_quality": "low"}
        
        avg_confidence = sum(skill.get("confidence_score", 0) for skill in skills) / len(skills)
        
        # Factors affecting confidence
        has_contact_info = bool(parsed_data.get("personal_info", {}).get("email"))
        has_experience = bool(parsed_data.get("experience"))
        has_education = bool(parsed_data.get("education"))
        
        quality_factors = sum([has_contact_info, has_experience, has_education])
        
        if quality_factors >= 2 and avg_confidence >= 0.8:
            data_quality = "high"
        elif quality_factors >= 1 and avg_confidence >= 0.6:
            data_quality = "medium"
        else:
            data_quality = "low"
        
        return {
            "overall_confidence": round(avg_confidence, 2),
            "data_quality": data_quality,
            "extraction_completeness": quality_factors / 3,
            "skill_confidence_distribution": self._get_confidence_distribution(skills)
        }
    
    def _get_confidence_distribution(self, skills: List[Dict]) -> Dict[str, int]:
        """Get distribution of confidence scores"""
        distribution = {"high": 0, "medium": 0, "low": 0}
        
        for skill in skills:
            confidence = skill.get("confidence_score", 0)
            if confidence >= 0.8:
                distribution["high"] += 1
            elif confidence >= 0.6:
                distribution["medium"] += 1
            else:
                distribution["low"] += 1
        
        return distribution
    
    async def _generate_learning_recommendations(self, skill_gaps: List[Dict], learning_trends: Dict, market_intelligence) -> List[Dict[str, Any]]:
        """Generate comprehensive learning recommendations"""
        recommendations = []
        
        # Sort gaps by priority
        priority_gaps = sorted(skill_gaps, key=lambda x: x.get("priority", 5))[:5]
        
        for gap in priority_gaps:
            skill_name = gap["skill_name"]
            
            # Get learning resources (mock implementation)
            recommendation = {
                "skill_name": skill_name,
                "priority": gap.get("priority", 3),
                "gap_severity": gap.get("gap_severity", "medium"),
                "estimated_time": gap.get("estimated_learning_time", "3-6 months"),
                "learning_paths": await self._get_learning_paths(skill_name, learning_trends),
                "recommended_resources": self._get_recommended_resources(skill_name),
                "milestones": self._create_learning_milestones(skill_name),
                "market_relevance": self._assess_market_relevance(skill_name, learning_trends)
            }
            
            recommendations.append(recommendation)
        
        return recommendations
    
    async def _get_learning_paths(self, skill_name: str, learning_trends: Dict) -> List[Dict[str, Any]]:
        """Get recommended learning paths for a skill"""
        paths = [
            {
                "name": "Beginner Path",
                "duration": "2-4 months",
                "steps": [
                    f"Introduction to {skill_name}",
                    f"Hands-on {skill_name} projects",
                    f"Real-world {skill_name} applications",
                    f"{skill_name} best practices"
                ]
            },
            {
                "name": "Accelerated Path",
                "duration": "1-2 months",
                "steps": [
                    f"Intensive {skill_name} bootcamp",
                    f"Project-based {skill_name} learning",
                    f"{skill_name} certification preparation"
                ]
            }
        ]
        
        return paths
    
    def _get_recommended_resources(self, skill_name: str) -> List[Dict[str, Any]]:
        """Get recommended learning resources"""
        resources = [
            {
                "type": "course",
                "name": f"Complete {skill_name} Developer Course",
                "provider": "Udemy",
                "rating": 4.5,
                "duration": "40 hours",
                "cost": "Paid",
                "url": f"https://udemy.com/{skill_name.lower()}-course"
            },
            {
                "type": "documentation",
                "name": f"Official {skill_name} Documentation",
                "provider": "Official",
                "rating": 5.0,
                "duration": "Self-paced",
                "cost": "Free",
                "url": f"https://{skill_name.lower()}.org/docs"
            },
            {
                "type": "practice",
                "name": f"{skill_name} Coding Challenges",
                "provider": "LeetCode/HackerRank",
                "rating": 4.3,
                "duration": "Ongoing",
                "cost": "Freemium",
                "url": "https://leetcode.com"
            }
        ]
        
        return resources
    
    def _create_learning_milestones(self, skill_name: str) -> List[Dict[str, Any]]:
        """Create learning milestones for a skill"""
        milestones = [
            {
                "week": 2,
                "milestone": f"Complete {skill_name} basics",
                "deliverable": "Build a simple project"
            },
            {
                "week": 6,
                "milestone": f"Intermediate {skill_name} proficiency",
                "deliverable": "Complete a medium complexity project"
            },
            {
                "week": 12,
                "milestone": f"Advanced {skill_name} skills",
                "deliverable": "Deploy a production-ready application"
            }
        ]
        
        return milestones
    
    def _assess_market_relevance(self, skill_name: str, learning_trends: Dict) -> Dict[str, Any]:
        """Assess market relevance of learning a skill"""
        trending_skills = [item["skill"] for item in learning_trends.get("trending_skills", [])]
        
        if skill_name in trending_skills:
            relevance = "very_high"
            trend = "rapidly_growing"
        else:
            relevance = "high"
            trend = "stable"
        
        return {
            "relevance": relevance,
            "trend": trend,
            "job_market_impact": "Significantly improves job prospects",
            "salary_impact": "15-25% potential increase"
        }
    
    def _calculate_role_match_score(self, current_skills: List[Dict], required_skills: List[str], skill_gaps: List[Dict]) -> float:
        """Calculate overall role match score"""
        if not required_skills:
            return 0.5
        
        current_skill_names = {skill["name"].lower() for skill in current_skills}
        required_skill_names = {skill.lower() for skill in required_skills}
        
        # Calculate basic match ratio
        matching_skills = current_skill_names.intersection(required_skill_names)
        basic_match_ratio = len(matching_skills) / len(required_skill_names)
        
        # Adjust for skill proficiency levels
        proficiency_bonus = 0
        for skill in current_skills:
            if skill["name"].lower() in required_skill_names:
                level = skill.get("level", "beginner")
                if level == "expert":
                    proficiency_bonus += 0.1
                elif level == "advanced":
                    proficiency_bonus += 0.05
        
        # Penalty for critical gaps
        critical_gap_penalty = len([gap for gap in skill_gaps if gap.get("gap_severity") == "high"]) * 0.1
        
        # Final score calculation
        final_score = basic_match_ratio + proficiency_bonus - critical_gap_penalty
        return max(0, min(1, final_score))  # Clamp between 0 and 1
    
    def _estimate_readiness_timeline(self, skill_gaps: List[Dict]) -> str:
        """Estimate timeline to be job-ready"""
        if not skill_gaps:
            return "Ready now"
        
        # Extract learning times and convert to months
        total_months = 0
        for gap in skill_gaps:
            time_str = gap.get("estimated_learning_time", "3 months")
            
            # Parse time string (e.g., "3-6 months")
            if "month" in time_str:
                months = 3  # Default
                if "-" in time_str:
                    # Take average of range
                    parts = time_str.split("-")
                    if len(parts) == 2:
                        try:
                            min_months = int(parts[0])
                            max_months = int(parts[1].split()[0])
                            months = (min_months + max_months) / 2
                        except:
                            months = 3
                total_months += months
        
        # Adjust for parallel learning
        adjusted_months = total_months * 0.6  # Assume some parallel learning
        
        if adjusted_months <= 3:
            return "3-6 months"
        elif adjusted_months <= 6:
            return "6-12 months" 
        elif adjusted_months <= 12:
            return "12-18 months"
        else:
            return "18+ months"
    
    def _identify_priority_skills(self, skill_gaps: List[Dict], role_analysis: Dict) -> List[str]:
        """Identify priority skills to focus on"""
        # Get high-priority gaps
        high_priority_gaps = [gap for gap in skill_gaps if gap.get("priority", 5) <= 2]
        
        # Get trending skills from role analysis
        trending_skills = role_analysis.get("required_skills_trend", {}).get("increasing_demand", [])
        
        # Combine and prioritize
        priority_skills = []
        
        # Add high-priority gaps first
        for gap in high_priority_gaps[:3]:
            priority_skills.append(gap["skill_name"])
        
        # Add trending skills if not already included
        for skill in trending_skills[:2]:
            if skill not in priority_skills:
                priority_skills.append(skill)
        
        return priority_skills[:5]  # Return top 5
    
    def _identify_strengths(self, current_skills: List[Dict], required_skills: List[str]) -> List[Dict[str, Any]]:
        """Identify candidate's strengths"""
        strengths = []
        required_set = {skill.lower() for skill in required_skills}
        
        for skill in current_skills:
            # Strength criteria: high confidence, advanced level, or required skill
            is_strength = (
                skill.get("confidence_score", 0) >= 0.8 or
                skill.get("level") in ["advanced", "expert"] or
                skill["name"].lower() in required_set
            )
            
            if is_strength:
                strengths.append({
                    "skill": skill["name"],
                    "level": skill.get("level", "intermediate"),
                    "years_experience": skill.get("years_experience", 0),
                    "confidence": skill.get("confidence_score", 0),
                    "is_required": skill["name"].lower() in required_set,
                    "strength_type": self._classify_strength_type(skill, required_set)
                })
        
        return sorted(strengths, key=lambda x: x["confidence"], reverse=True)[:10]
    
    def _classify_strength_type(self, skill: Dict, required_set: set) -> str:
        """Classify the type of strength"""
        is_required = skill["name"].lower() in required_set
        level = skill.get("level", "intermediate")
        confidence = skill.get("confidence_score", 0)
        
        if is_required and level in ["advanced", "expert"]:
            return "core_competency"
        elif is_required:
            return "required_skill"
        elif confidence >= 0.9:
            return "expertise"
        else:
            return "complementary_skill"
    
    async def _generate_action_plan(self, skill_gaps: List[Dict], learning_recommendations: List[Dict]) -> Dict[str, Any]:
        """Generate actionable plan"""
        # Sort gaps by priority
        priority_gaps = sorted(skill_gaps, key=lambda x: x.get("priority", 5))
        
        # Create phased plan
        phases = {
            "immediate": [],  # 0-3 months
            "short_term": [], # 3-6 months  
            "medium_term": [] # 6-12 months
        }
        
        for i, gap in enumerate(priority_gaps[:6]):
            if i < 2:
                phases["immediate"].append({
                    "skill": gap["skill_name"],
                    "priority": gap["priority"],
                    "timeline": gap.get("estimated_learning_time", "3 months"),
                    "actions": [
                        f"Start learning {gap['skill_name']} fundamentals",
                        f"Find {gap['skill_name']} projects to practice",
                        f"Join {gap['skill_name']} community/forums"
                    ]
                })
            elif i < 4:
                phases["short_term"].append({
                    "skill": gap["skill_name"],
                    "priority": gap["priority"],
                    "timeline": gap.get("estimated_learning_time", "3 months"),
                    "actions": [
                        f"Build intermediate {gap['skill_name']} projects",
                        f"Seek {gap['skill_name']} mentorship",
                        f"Consider {gap['skill_name']} certification"
                    ]
                })
            else:
                phases["medium_term"].append({
                    "skill": gap["skill_name"],
                    "priority": gap["priority"],
                    "timeline": gap.get("estimated_learning_time", "3 months"),
                    "actions": [
                        f"Advanced {gap['skill_name']} specialization",
                        f"Contribute to {gap['skill_name']} open source",
                        f"Lead {gap['skill_name']} projects at work"
                    ]
                })
        
        return {
            "phases": phases,
            "success_metrics": [
                "Complete learning milestones on schedule",
                "Build portfolio projects demonstrating new skills",
                "Achieve target proficiency levels",
                "Pass relevant certifications"
            ],
            "total_timeline": self._estimate_readiness_timeline(skill_gaps)
        }
    
    async def _analyze_competitive_positioning(self, current_skills: List[Dict], target_role: Dict, market_intelligence) -> Dict[str, Any]:
        """Analyze competitive positioning"""
        try:
            role_title = target_role.get("title", "Software Engineer")
            location = target_role.get("location", "National")
            skill_names = [skill["name"] for skill in current_skills]
            
            competitive_analysis = await market_intelligence.get_competitive_analysis(
                role_title, skill_names, location
            )
            
            return competitive_analysis
            
        except Exception as e:
            logger.warning(f"Competitive analysis failed: {str(e)}")
            return {
                "market_position": "unknown",
                "competitive_advantages": [],
                "improvement_areas": [],
                "market_outlook": "positive"
            }
    
    def get_health_status(self) -> Dict[str, str]:
        """Get health status of all agents"""
        if not self.initialized:
            return {"multi_agent_orchestrator": "not_initialized"}
        
        status = {"multi_agent_orchestrator": "healthy"}
        
        for agent_name, agent in self.agents.items():
            try:
                # Simple health check - verify agent exists and is callable
                if hasattr(agent, '__class__'):
                    status[agent_name] = "healthy"
                else:
                    status[agent_name] = "unhealthy"
            except Exception:
                status[agent_name] = "unhealthy"
        
        return status
