"""
Workflow Processor for Multi-Agent System
Handles orchestration of analysis workflows
"""

import logging
import re
from typing import Dict, Any, List
from datetime import datetime
import uuid
import asyncio

logger = logging.getLogger(__name__)


class WorkflowProcessor:
    """
    Processes multi-agent workflows for CV analysis and gap analysis
    """
    
    def __init__(self, agents: Dict[str, Any]):
        """Initialize workflow processor with agents"""
        self.agents = agents
        logger.info("Workflow Processor initialized")
    
    async def process_cv_upload_workflow(
        self, 
        file_content: bytes, 
        filename: str, 
        analysis_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Process CV upload workflow through multiple agents
        """
        try:
            analysis_id = f"cv_{uuid.uuid4()}"
            logger.info(f"Starting CV upload workflow: {analysis_id}")
            
            # Step 1: Parse CV content
            logger.info("Step 1: Parsing CV content...")
            cv_parser = self.agents["cv_parser"]
            parsed_data = await cv_parser.parse_document(file_content, filename)
            
            # Step 2: Extract and analyze skills
            logger.info("Step 2: Extracting skills...")
            skill_analyzer = self.agents["skill_analyzer"]
            extracted_skills = await skill_analyzer.extract_skills(
                cv_content=parsed_data
            )
            
            # Step 3: Get market insights if requested
            market_insights = {}
            if analysis_config.get("include_market_insights", True):
                logger.info("Step 3: Gathering market insights...")
                try:
                    market_intelligence = self.agents["market_intelligence"]
                    
                    # Get general market insights
                    market_insights = await market_intelligence.get_real_time_job_market_data(
                        technical_role="Software Engineer",  # Default role
                        skills=[skill.get("name", str(skill)) for skill in extracted_skills[:5]],
                        location="Remote"
                    )
                except Exception as e:
                    logger.warning(f"Market insights failed: {str(e)}")
                    market_insights = {}
            
            # Step 4: Compile comprehensive analysis result
            logger.info("Step 4: Compiling CV analysis results...")
            analysis_result = {
                "analysis_id": analysis_id,
                "filename": filename,
                "file_size": len(file_content),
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
                    "processing_time_seconds": 0
                }
            }
            
            logger.info(f"CV analysis workflow completed: {analysis_id}")
            return analysis_result
            
        except Exception as e:
            logger.error(f"CV upload workflow failed: {str(e)}")
            raise
    
    async def process_gap_analysis_workflow(self, gap_request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process gap analysis workflow through multiple agents
        """
        try:
            analysis_id = f"gap_{uuid.uuid4()}"
            logger.info(f"Starting gap analysis workflow: {analysis_id}")
            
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
            target_role_title = target_role.get("title", "Software Engineer")
            skill_gaps = await skill_analyzer.analyze_skill_gaps(current_skills, required_skills, target_role_title)
            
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
                "learning_recommendations": learning_recommendations,
                "market_insights": [],  # Convert dict to list format if needed
                "role_analysis": role_analysis,
                "learning_trends": learning_trends,
                "overall_match_score": match_score,
                "readiness_timeline": readiness_timeline,
                "priority_skills": priority_skills,
                "strengths": self._identify_candidate_strengths(current_skills, required_skills),
                "analysis_timestamp": datetime.now().isoformat(),
                "processing_stats": {
                    "total_skills_analyzed": len(current_skills),
                    "required_skills_count": len(required_skills),
                    "gaps_identified": len(skill_gaps),
                    "match_percentage": match_score * 100
                }
            }
            
            logger.info(f"Gap analysis workflow completed: {analysis_id}")
            return gap_analysis_result
            
        except Exception as e:
            logger.error(f"Gap analysis workflow failed: {str(e)}")
            raise
    def _parse_duration_to_years(self, duration_str: str) -> float:
        """Parse duration string to years - handles both explicit durations and date ranges"""
        if not duration_str:
            return 0
        
        years = 0
        months = 0
        
        # First try to extract explicit duration (e.g., "2 years 3 months")
        year_match = re.search(r'(\d+)\s*years?', duration_str, re.IGNORECASE)
        if year_match:
            years = int(year_match.group(1))
        
        month_match = re.search(r'(\d+)\s*months?', duration_str, re.IGNORECASE)
        if month_match:
            months = int(month_match.group(1))
        
        # If no explicit duration found, try to parse date ranges
        if years == 0 and months == 0:
            years = self._calculate_duration_from_dates(duration_str)

        return years + (months / 12)

    def _calculate_duration_from_dates(self, duration_str: str) -> float:
        """Calculate duration in years from date ranges like 'April 2023 - February 2024'"""
        try:
            from datetime import datetime
            
            # Common date range patterns
            date_patterns = [
                r'(\w+\s+\d{4})\s*[-–]\s*(\w+\s+\d{4})',  # April 2023 - February 2024
                r'(\d{1,2}/\d{4})\s*[-–]\s*(\d{1,2}/\d{4})',  # 04/2023 - 02/2024
                r'(\d{4}-\d{2})\s*[-–]\s*(\d{4}-\d{2})',  # 2023-04 - 2024-02
            ]
            
            for pattern in date_patterns:
                match = re.search(pattern, duration_str, re.IGNORECASE)
                if match:
                    start_str, end_str = match.groups()
                    
                    # Handle "Present" case
                    if 'present' in end_str.lower():
                        end_date = datetime.now()
                    else:
                        end_date = self._parse_date_string(end_str)
                    
                    start_date = self._parse_date_string(start_str)
                    
                    if start_date and end_date:
                        # Calculate difference in months
                        months_diff = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)
                        return max(0, months_diff / 12)  # Convert to years
            
            return 0
        except Exception as e:
            logger.debug(f"Failed to parse date range '{duration_str}': {str(e)}")
            return 0

    def _parse_date_string(self, date_str: str) -> datetime:
        """Parse various date string formats"""
        try:
            from datetime import datetime
            
            # Remove extra whitespace
            date_str = date_str.strip()
            
            # Try different date formats
            date_formats = [
                '%B %Y',      # April 2023
                '%b %Y',      # Apr 2023
                '%m/%Y',      # 04/2023
                '%Y-%m',      # 2023-04
            ]
            
            for fmt in date_formats:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue
            
            return None
        except Exception:
            return None
    
    async def _generate_cv_summary(self, parsed_data: Dict[str, Any], skills: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive CV summary"""
        try:
            experience = parsed_data.get("experience", [])
            education = parsed_data.get("education", [])
            
            # Calculate experience years
            total_years = sum(self._parse_duration_to_years(exp.get("duration", "")) for exp in experience)
            
            # Get skill categories
            skill_categories = {}
            for skill in skills:
                category = skill.get("category", "General")
                if category not in skill_categories:
                    skill_categories[category] = []
                skill_categories[category].append(skill)
            
            return {
                "professional_summary": f"Professional with {int(total_years)} years of experience across {len(skill_categories)} skill areas",
                "experience_highlights": [exp.get("job_title", exp.get("title", "Position")) for exp in experience[:3]],
                "education_level": education[0].get("degree", "Degree") if education else "Not specified",
                "skill_categories": list(skill_categories.keys()),
                "top_skills": [skill.get("name", "Skill") for skill in skills[:5]],
                "years_experience": int(total_years)
            }
        except Exception as e:
            logger.error(f"CV summary generation failed: {str(e)}")
            return {"professional_summary": "Summary generation failed", "years_experience": 0}
    
    async def _generate_cv_recommendations(self, skills: List[Dict[str, Any]], market_insights: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate personalized recommendations"""
        try:
            recommendations = []
            
            # Skill improvement recommendations
            for skill in skills[:5]:  # Top 5 skills
                if isinstance(skill, dict):
                    skill_name = skill.get("name", "Unknown")
                    current_level = skill.get("level", "beginner")
                    
                    recommendations.append({
                        "type": "skill_improvement",
                        "skill": skill_name,
                        "current_level": current_level,
                        "recommendation": f"Advance {skill_name} from {current_level} to expert level",
                        "priority": 3,  # Medium priority as integer
                        "resources": ["Online courses", "Practice projects", "Certification"]
                    })
            
            # Market-based recommendations
            if isinstance(market_insights, dict) and market_insights.get("skill_demand"):
                high_demand_skills = []
                skill_demand = market_insights.get("skill_demand", {})
                
                for skill_name, demand_info in skill_demand.items():
                    if isinstance(demand_info, dict) and demand_info.get("demand") == "high":
                        high_demand_skills.append(skill_name)
                
                for skill_name in high_demand_skills[:3]:  # Top 3 high-demand skills
                    recommendations.append({
                        "type": "market_opportunity",
                        "skill": skill_name,
                        "recommendation": f"Learn {skill_name} - high market demand",
                        "priority": 1,  # High priority as integer
                        "market_data": demand_info if 'demand_info' in locals() else {}
                    })
            
            return recommendations
        except Exception as e:
            logger.error(f"CV recommendations generation failed: {str(e)}")
            return []
    
    def _calculate_confidence_metrics(self, skills: List[Dict[str, Any]], parsed_data: Dict[str, Any]) -> Dict[str, float]:
        """Calculate confidence metrics for the analysis"""
        try:
            if not skills:
                return {"overall": 0.0, "skills": 0.0, "experience": 0.5}
            
            # Calculate skill confidence
            skill_confidences = []
            for skill in skills:
                if isinstance(skill, dict):
                    confidence = skill.get("confidence_score", 0.5)
                    skill_confidences.append(confidence)
            
            skill_confidence = sum(skill_confidences) / len(skill_confidences) if skill_confidences else 0.5
            
            # Experience confidence based on data availability
            experience_confidence = 0.8 if parsed_data.get("experience") else 0.3
            
            # Overall confidence
            overall_confidence = (skill_confidence + experience_confidence) / 2
            
            return {
                "overall": overall_confidence,
                "skills": skill_confidence,
                "experience": experience_confidence
            }
        except Exception as e:
            logger.error(f"Confidence metrics calculation failed: {str(e)}")
            return {"overall": 0.5, "skills": 0.5, "experience": 0.5}
    
    async def _generate_learning_recommendations(
        self, 
        skill_gaps: List[Dict[str, Any]], 
        learning_trends: Dict[str, Any], 
        market_intelligence: Any
    ) -> List[Dict[str, Any]]:
        """Generate comprehensive learning recommendations based on skill gaps"""
        recommendations = []
        
        # Learning resource mapping for common skills
        learning_resources = {
            "python": {
                "courses": ["Python for Everybody (Coursera)", "Automate the Boring Stuff with Python"],
                "duration": "6-12 weeks",
                "cost": "Free to $50"
            },
            "javascript": {
                "courses": ["JavaScript: The Complete Guide", "freeCodeCamp JavaScript"],
                "duration": "8-16 weeks", 
                "cost": "Free to $200"
            },
            "react": {
                "courses": ["React - The Complete Guide", "React Official Tutorial"],
                "duration": "4-8 weeks",
                "cost": "Free to $150"
            },
            "node.js": {
                "courses": ["Node.js - The Complete Guide", "Node.js Tutorial for Beginners"],
                "duration": "6-10 weeks",
                "cost": "Free to $100"
            },
            "aws": {
                "courses": ["AWS Cloud Practitioner", "AWS Solutions Architect"],
                "duration": "8-12 weeks",
                "cost": "$50 to $300"
            },
            "docker": {
                "courses": ["Docker for Developers", "Docker & Kubernetes Course"],
                "duration": "4-6 weeks",
                "cost": "Free to $150"
            },
            "kubernetes": {
                "courses": ["Kubernetes for Developers", "Certified Kubernetes Application Developer"],
                "duration": "6-10 weeks",
                "cost": "$100 to $400"
            }
        }
        
        try:
            # Sort gaps by priority and severity
            sorted_gaps = sorted(skill_gaps, key=lambda x: (
                x.get("priority", 3),
                {"high": 1, "medium": 2, "low": 3}.get(x.get("gap_severity", "medium"), 2)
            ))
            
            for gap in sorted_gaps[:15]:  # Top 15 gaps
                skill_name = gap.get("skill_name", "Unknown")
                skill_lower = skill_name.lower()
                gap_severity = gap.get("gap_severity", "medium")
                gap_type = gap.get("gap_type", "missing")
                
                # Get specific resources for the skill or use defaults
                resource_info = learning_resources.get(skill_lower, {
                    "courses": [f"Learn {skill_name} - Comprehensive Course"],
                    "duration": "4-8 weeks",
                    "cost": "Free to $100"
                })
                
                # Determine recommendation type based on gap
                rec_type = "course" if gap_type == "missing" else "skill_improvement"
                
                # Create tailored recommendation
                recommendation = {
                    "skill_name": skill_name,
                    "recommendation_type": rec_type,  # Fixed: was "type"
                    "title": resource_info["courses"][0] if resource_info["courses"] else f"Master {skill_name}",
                    "provider": "Top Online Platforms",
                    "duration": resource_info.get("duration", "4-8 weeks"),
                    "difficulty": gap.get("required_level", "intermediate"),
                    "priority": gap.get("priority", 3),
                    "cost": resource_info.get("cost", "Free to $100"),
                    "gap_severity": gap_severity,
                    "estimated_learning_time": gap.get("estimated_learning_time", "3-6 months"),
                    "description": f"{'Master' if gap_type == 'missing' else 'Improve'} {skill_name} to meet job requirements",
                    "url": f"https://www.coursera.org/search?query={skill_name.replace(' ', '%20')}",
                    "alternative_resources": [
                        f"YouTube: {skill_name} tutorials",
                        f"Official {skill_name} documentation", 
                        f"GitHub: {skill_name} projects"
                    ]
                }
                
                recommendations.append(recommendation)
        
        except Exception as e:
            logger.error(f"Learning recommendations generation failed: {str(e)}")
            # Provide at least basic recommendations
            if skill_gaps:
                for gap in skill_gaps[:5]:
                    recommendations.append({
                        "skill_name": gap.get("skill_name", "Unknown"),
                        "recommendation_type": "course",  # Fixed: was "type"
                        "title": f"Learn {gap.get('skill_name', 'Unknown')}",
                        "provider": "Online Learning Platform",
                        "duration": "4-8 weeks",
                        "difficulty": "intermediate",
                        "priority": gap.get("priority", 3),
                        "cost": "Free to $100"
                    })
        
        logger.info(f"Generated {len(recommendations)} learning recommendations")
        return recommendations
    
    def _calculate_role_match_score(
        self, 
        current_skills: List[Dict[str, Any]], 
        required_skills: List[str], 
        skill_gaps: List[Dict[str, Any]]
    ) -> float:
        """Calculate overall role match score"""
        try:
            if not required_skills:
                return 0.5
            
            # Get current skill names
            current_skill_names = []
            for skill in current_skills:
                if isinstance(skill, dict):
                    current_skill_names.append(skill.get("name", "").lower())
                else:
                    current_skill_names.append(str(skill).lower())
            
            # Calculate matches
            matches = 0
            for required_skill in required_skills:
                if required_skill.lower() in current_skill_names:
                    matches += 1
            
            # Base score from skill matches
            base_score = matches / len(required_skills)
            
            # Adjust based on gap severity
            high_severity_gaps = len([gap for gap in skill_gaps if gap.get("gap_severity") == "high"])
            severity_penalty = min(high_severity_gaps * 0.1, 0.3)
            
            final_score = max(0.0, min(1.0, base_score - severity_penalty))
            return final_score
            
        except Exception as e:
            logger.error(f"Role match score calculation failed: {str(e)}")
            return 0.5
    
    def _estimate_readiness_timeline(self, skill_gaps: List[Dict[str, Any]]) -> str:
        """Estimate realistic timeline to be job-ready"""
        try:
            if not skill_gaps:
                return "Job-ready now"
            
            # Count gaps by severity
            high_gaps = len([gap for gap in skill_gaps if gap.get("gap_severity") == "high"])
            medium_gaps = len([gap for gap in skill_gaps if gap.get("gap_severity") == "medium"])
            low_gaps = len([gap for gap in skill_gaps if gap.get("gap_severity") == "low"])
            
            # Estimate timeline based on gap analysis
            # High gaps: 4-6 months each (critical missing skills)
            # Medium gaps: 2-3 months each (improvement needed)
            # Low gaps: 1 month each (minor improvements)
            months_needed = (high_gaps * 5) + (medium_gaps * 2.5) + (low_gaps * 1)
            
            # Account for parallel learning
            if months_needed > 12:
                months_needed = months_needed * 0.7  # Some skills can be learned in parallel
            
            # Round to reasonable estimates
            if months_needed <= 1:
                return "1-2 months"
            elif months_needed <= 3:
                return "2-4 months"
            elif months_needed <= 6:
                return "4-8 months"
            elif months_needed <= 12:
                return "8-12 months"
            elif months_needed <= 18:
                return "12-18 months"
            else:
                return "18+ months"
                
        except Exception as e:
            logger.error(f"Timeline estimation failed: {str(e)}")
            return "6-12 months"
            
            if months_needed <= 3:
                return "1-3 months"
            elif months_needed <= 6:
                return "3-6 months"
            elif months_needed <= 12:
                return "6-12 months"
            else:
                return "12+ months"
                
        except Exception as e:
            logger.error(f"Readiness timeline estimation failed: {str(e)}")
            return "6-12 months"
    
    def _identify_priority_skills(self, skill_gaps: List[Dict[str, Any]], role_analysis: Dict[str, Any]) -> List[str]:
        """Identify priority skills to focus on"""
        try:
            # Sort gaps by priority and severity
            sorted_gaps = sorted(
                skill_gaps,
                key=lambda x: (x.get("priority", 5), x.get("gap_severity") == "high"),
                reverse=True
            )
            
            # Get top priority skills
            priority_skills = [gap.get("skill_name", "Unknown") for gap in sorted_gaps[:5]]
            
            return priority_skills
            
        except Exception as e:
            logger.error(f"Priority skills identification failed: {str(e)}")
            return []
    
    def _identify_candidate_strengths(self, current_skills: List[Dict[str, Any]], required_skills: List[str]) -> List[Dict[str, Any]]:
        """Identify candidate's strengths"""
        try:
            strengths = []
            
            for skill in current_skills:
                if isinstance(skill, dict):
                    skill_name = skill.get("name", "")
                    skill_level = skill.get("level", "beginner")
                    
                    # Check if it's a required skill and candidate has good level
                    if skill_name in required_skills and skill_level in ["advanced", "expert"]:
                        strengths.append(skill)
                    # Or if it's a high-confidence skill
                    elif skill.get("confidence_score", 0) > 0.8:
                        strengths.append(skill)
            
            return strengths[:10]  # Top 10 strengths
            
        except Exception as e:
            logger.error(f"Strengths identification failed: {str(e)}")
            return []
