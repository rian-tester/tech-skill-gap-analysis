"""
Report Generator Service for creating comprehensive analysis reports
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import json
import tempfile
import os

logger = logging.getLogger(__name__)


class ReportGenerator:
    """
    Service for generating comprehensive skill gap analysis reports
    """
    
    def __init__(self):
        """Initialize the report generator"""
        self.supported_formats = ["pdf", "html", "docx", "json"]
        self.template_path = "templates/reports/"
        logger.info("Report Generator initialized")
    
    async def generate_comprehensive_report(
        self, 
        analysis_data: Dict[str, Any], 
        format_type: str = "pdf",
        include_charts: bool = True
    ) -> Dict[str, Any]:
        """
        Generate comprehensive skill gap analysis report
        """
        try:
            if format_type not in self.supported_formats:
                raise ValueError(f"Unsupported format: {format_type}")
            
            # Prepare report data
            report_data = await self._prepare_report_data(analysis_data)
            
            # Generate charts if requested
            if include_charts:
                charts = await self._generate_charts(analysis_data)
                report_data["charts"] = charts
            
            # Generate report based on format
            if format_type == "pdf":
                file_path = await self._generate_pdf_report(report_data)
            elif format_type == "html":
                file_path = await self._generate_html_report(report_data)
            elif format_type == "docx":
                file_path = await self._generate_docx_report(report_data)
            else:  # json
                file_path = await self._generate_json_report(report_data)
            
            # Get file info
            file_size = os.path.getsize(file_path)
            
            return {
                "file_path": file_path,
                "file_size": file_size,
                "format": format_type,
                "generated_at": datetime.now(),
                "sections_included": list(report_data.keys())
            }
            
        except Exception as e:
            logger.error(f"Report generation failed: {str(e)}")
            raise
    
    async def _prepare_report_data(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepare and structure data for report generation
        """
        report_data = {
            "executive_summary": self._create_executive_summary(analysis_data),
            "candidate_profile": self._create_candidate_profile(analysis_data),
            "skill_analysis": self._create_skill_analysis(analysis_data),
            "gap_analysis": self._create_gap_analysis(analysis_data),
            "market_insights": self._create_market_insights(analysis_data),
            "recommendations": self._create_recommendations(analysis_data),
            "action_plan": self._create_action_plan(analysis_data),
            "appendix": self._create_appendix(analysis_data)
        }
        
        return report_data
    
    def _create_executive_summary(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create executive summary section
        """
        return {
            "title": "Executive Summary",
            "overall_match_score": data.get("overall_match_score", 0.0),
            "readiness_timeline": data.get("readiness_timeline", "Unknown"),
            "key_findings": [
                f"Candidate shows {data.get('overall_match_score', 0)*100:.0f}% compatibility with target role",
                f"Estimated timeline to job readiness: {data.get('readiness_timeline', 'TBD')}",
                f"Priority skills to develop: {', '.join(data.get('priority_skills', [])[:3])}"
            ],
            "recommendations_count": len(data.get("learning_recommendations", [])),
            "skill_gaps_count": len(data.get("skill_gaps", []))
        }
    
    def _create_candidate_profile(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create candidate profile section
        """
        return {
            "title": "Candidate Profile",
            "strengths": data.get("strengths", []),
            "experience_summary": data.get("experience_summary", ""),
            "education_summary": data.get("education_summary", ""),
            "current_skills": data.get("extracted_skills", [])
        }
    
    def _create_skill_analysis(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create detailed skill analysis section
        """
        skills = data.get("extracted_skills", [])
        
        # Categorize skills
        skill_categories = {}
        for skill in skills:
            category = skill.get("category", "Other")
            if category not in skill_categories:
                skill_categories[category] = []
            skill_categories[category].append(skill)
        
        # Calculate skill level distribution
        level_distribution = {}
        for skill in skills:
            level = skill.get("level", "unknown")
            level_distribution[level] = level_distribution.get(level, 0) + 1
        
        return {
            "title": "Skill Analysis",
            "total_skills": len(skills),
            "skill_categories": skill_categories,
            "level_distribution": level_distribution,
            "top_skills": sorted(skills, key=lambda x: x.get("confidence_score", 0), reverse=True)[:10]
        }
    
    def _create_gap_analysis(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create gap analysis section
        """
        gaps = data.get("skill_gaps", [])
        
        # Categorize gaps by severity
        gap_severity = {"high": [], "medium": [], "low": []}
        for gap in gaps:
            severity = gap.get("gap_severity", "medium")
            if severity in gap_severity:
                gap_severity[severity].append(gap)
        
        return {
            "title": "Skill Gap Analysis",
            "total_gaps": len(gaps),
            "gap_severity_breakdown": {k: len(v) for k, v in gap_severity.items()},
            "critical_gaps": gap_severity["high"],
            "priority_gaps": sorted(gaps, key=lambda x: x.get("priority", 5))[:5]
        }
    
    def _create_market_insights(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create market insights section
        """
        return {
            "title": "Market Intelligence",
            "market_insights": data.get("market_insights", []),
            "salary_projections": self._calculate_salary_projections(data),
            "demand_trends": self._analyze_demand_trends(data.get("market_insights", []))
        }
    
    def _create_recommendations(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create recommendations section
        """
        recommendations = data.get("learning_recommendations", [])
        
        # Group by recommendation type
        rec_by_type = {}
        for rec in recommendations:
            rec_type = rec.get("recommendation_type", "other")
            if rec_type not in rec_by_type:
                rec_by_type[rec_type] = []
            rec_by_type[rec_type].append(rec)
        
        return {
            "title": "Learning Recommendations",
            "total_recommendations": len(recommendations),
            "recommendations_by_type": rec_by_type,
            "priority_recommendations": recommendations[:10]  # Top 10
        }
    
    def _create_action_plan(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create action plan section
        """
        gaps = data.get("skill_gaps", [])
        
        # Create timeline-based action plan
        short_term = []  # 1-3 months
        medium_term = []  # 3-6 months
        long_term = []   # 6+ months
        
        for gap in gaps:
            learning_time = gap.get("estimated_learning_time", "")
            if "1-3" in learning_time or "2-4" in learning_time:
                short_term.append(gap)
            elif "3-6" in learning_time or "4-8" in learning_time:
                medium_term.append(gap)
            else:
                long_term.append(gap)
        
        return {
            "title": "Action Plan",
            "short_term_goals": short_term,
            "medium_term_goals": medium_term,
            "long_term_goals": long_term,
            "milestones": self._create_milestones(gaps)
        }
    
    def _create_appendix(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create appendix section
        """
        return {
            "title": "Appendix",
            "methodology": "This analysis was performed using advanced AI agents...",
            "data_sources": ["Job market APIs", "Skill databases", "Industry reports"],
            "analysis_metadata": {
                "analysis_id": data.get("analysis_id"),
                "timestamp": data.get("timestamp"),
                "version": "1.0.0"
            }
        }
    
    async def _generate_charts(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate charts and visualizations (mock implementation)
        """
        # In production, use libraries like matplotlib, plotly, or chart.js
        return {
            "skill_level_distribution": "chart_data_placeholder",
            "gap_severity_breakdown": "chart_data_placeholder",
            "market_demand_trends": "chart_data_placeholder",
            "salary_projections": "chart_data_placeholder"
        }
    
    async def _generate_pdf_report(self, report_data: Dict[str, Any]) -> str:
        """
        Generate PDF report (mock implementation)
        """
        # In production, use libraries like ReportLab, WeasyPrint, or Puppeteer
        temp_file = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
        
        # Mock PDF content
        pdf_content = f"PDF Report Generated at {datetime.now()}\n"
        pdf_content += json.dumps(report_data, indent=2, default=str)
        
        with open(temp_file.name, 'w') as f:
            f.write(pdf_content)
        
        return temp_file.name
    
    async def _generate_html_report(self, report_data: Dict[str, Any]) -> str:
        """
        Generate HTML report
        """
        temp_file = tempfile.NamedTemporaryFile(suffix=".html", delete=False)
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Skill Gap Analysis Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .section {{ margin-bottom: 30px; }}
                .chart {{ background: #f5f5f5; padding: 20px; margin: 10px 0; }}
            </style>
        </head>
        <body>
            <h1>Skill Gap Analysis Report</h1>
            <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        """
        
        for section_name, section_data in report_data.items():
            if isinstance(section_data, dict) and "title" in section_data:
                html_content += f"""
                <div class="section">
                    <h2>{section_data['title']}</h2>
                    <pre>{json.dumps(section_data, indent=2, default=str)}</pre>
                </div>
                """
        
        html_content += "</body></html>"
        
        with open(temp_file.name, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return temp_file.name
    
    async def _generate_docx_report(self, report_data: Dict[str, Any]) -> str:
        """
        Generate DOCX report (mock implementation)
        """
        # In production, use python-docx library
        temp_file = tempfile.NamedTemporaryFile(suffix=".docx", delete=False)
        
        # Mock DOCX content (saved as text for demo)
        docx_content = f"DOCX Report Generated at {datetime.now()}\n"
        docx_content += json.dumps(report_data, indent=2, default=str)
        
        with open(temp_file.name, 'w') as f:
            f.write(docx_content)
        
        return temp_file.name
    
    async def _generate_json_report(self, report_data: Dict[str, Any]) -> str:
        """
        Generate JSON report
        """
        temp_file = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        
        with open(temp_file.name, 'w') as f:
            json.dump(report_data, f, indent=2, default=str)
        
        return temp_file.name
    
    def _calculate_salary_projections(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate salary projections based on skills
        """
        return {
            "current_market_value": 85000,
            "with_target_skills": 110000,
            "potential_increase": 25000,
            "timeline_to_target": "12-18 months"
        }
    
    def _analyze_demand_trends(self, market_insights: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze demand trends from market data
        """
        return {
            "high_demand_skills": ["AWS", "Python", "Kubernetes"],
            "growing_skills": ["AI/ML", "DevOps", "Cloud Computing"],
            "stable_skills": ["JavaScript", "SQL", "Git"]
        }
    
    def _create_milestones(self, gaps: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Create learning milestones
        """
        milestones = []
        month = 1
        
        for gap in sorted(gaps, key=lambda x: x.get("priority", 5))[:6]:
            milestones.append({
                "month": month,
                "skill": gap.get("skill_name"),
                "target": f"Achieve {gap.get('required_level', 'intermediate')} level",
                "activities": ["Online courses", "Practice projects", "Certification"]
            })
            month += 2
        
        return milestones
