"""
Results Storage Service - Lightweight in-memory storage with file backup
Manages analysis results for retrieval and interconnection
"""

import json
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import os
import uuid

logger = logging.getLogger(__name__)


class ResultsStorage:
    """
    Lightweight results storage with memory cache and file backup
    Maximum 400 lines as per file management guidelines
    """
    
    def __init__(self, storage_dir: str = "storage"):
        """Initialize storage with configurable directory"""
        self.storage_dir = storage_dir
        self.memory_cache = {}
        self.cache_expiry = {}
        self.max_cache_size = 1000
        self.cache_ttl_hours = 24
        
        # Create storage directory
        os.makedirs(storage_dir, exist_ok=True)
        logger.info(f"Results storage initialized: {storage_dir}")
    
    async def store_cv_analysis(self, analysis_result: Dict[str, Any]) -> str:
        """Store CV analysis result"""
        analysis_id = analysis_result.get("analysis_id")
        if not analysis_id:
            analysis_id = f"cv_{uuid.uuid4()}"
            analysis_result["analysis_id"] = analysis_id
        
        # Add metadata
        result_data = {
            "type": "cv_analysis",
            "stored_at": datetime.now().isoformat(),
            "data": analysis_result
        }
        
        await self._store_result(analysis_id, result_data)
        logger.info(f"CV analysis stored: {analysis_id}")
        return analysis_id
    
    async def store_gap_analysis(self, gap_result: Dict[str, Any]) -> str:
        """Store gap analysis result"""
        analysis_id = gap_result.get("analysis_id")
        if not analysis_id:
            analysis_id = f"gap_{uuid.uuid4()}"
            gap_result["analysis_id"] = analysis_id
        
        # Add metadata
        result_data = {
            "type": "gap_analysis",
            "stored_at": datetime.now().isoformat(),
            "data": gap_result
        }
        
        await self._store_result(analysis_id, result_data)
        logger.info(f"Gap analysis stored: {analysis_id}")
        return analysis_id
    
    async def get_analysis_result(self, analysis_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve analysis result by ID"""
        try:
            # Check memory cache first
            if self._is_cache_valid(analysis_id):
                logger.debug(f"Retrieved from cache: {analysis_id}")
                return self.memory_cache[analysis_id]
            
            # Load from file
            file_path = os.path.join(self.storage_dir, f"{analysis_id}.json")
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    result_data = json.load(f)
                
                # Update cache
                self._update_cache(analysis_id, result_data)
                logger.debug(f"Retrieved from file: {analysis_id}")
                return result_data
            
            logger.warning(f"Analysis result not found: {analysis_id}")
            return None
            
        except Exception as e:
            logger.error(f"Failed to retrieve analysis {analysis_id}: {str(e)}")
            return None
    
    async def get_cv_analysis_data(self, cv_analysis_id: str) -> Optional[Dict[str, Any]]:
        """Get CV analysis data for gap analysis"""
        result = await self.get_analysis_result(cv_analysis_id)
        if result and result.get("type") == "cv_analysis":
            return result.get("data", {})
        return None
    
    async def list_analyses(self, analysis_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """List stored analyses with optional type filter"""
        analyses = []
        
        try:
            # Check storage directory
            for filename in os.listdir(self.storage_dir):
                if filename.endswith('.json'):
                    analysis_id = filename[:-5]  # Remove .json extension
                    result = await self.get_analysis_result(analysis_id)
                    
                    if result:
                        if analysis_type is None or result.get("type") == analysis_type:
                            summary = {
                                "analysis_id": analysis_id,
                                "type": result.get("type"),
                                "stored_at": result.get("stored_at"),
                                "data_summary": self._create_summary(result.get("data", {}))
                            }
                            analyses.append(summary)
            
            logger.info(f"Listed {len(analyses)} analyses")
            return analyses
            
        except Exception as e:
            logger.error(f"Failed to list analyses: {str(e)}")
            return []
    
    async def cleanup_expired(self):
        """Clean up expired cache entries and old files"""
        try:
            # Clean memory cache
            current_time = datetime.now()
            expired_keys = [
                key for key, expiry in self.cache_expiry.items()
                if current_time > expiry
            ]
            
            for key in expired_keys:
                del self.memory_cache[key]
                del self.cache_expiry[key]
            
            logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")
            
            # Clean old files (older than 7 days)
            cutoff_time = current_time - timedelta(days=7)
            cleaned_files = 0
            
            for filename in os.listdir(self.storage_dir):
                if filename.endswith('.json'):
                    file_path = os.path.join(self.storage_dir, filename)
                    file_mtime = datetime.fromtimestamp(os.path.getmtime(file_path))
                    
                    if file_mtime < cutoff_time:
                        os.remove(file_path)
                        cleaned_files += 1
            
            logger.info(f"Cleaned up {cleaned_files} old files")
            
        except Exception as e:
            logger.error(f"Cleanup failed: {str(e)}")
    
    async def _store_result(self, analysis_id: str, result_data: Dict[str, Any]):
        """Internal method to store result in both cache and file"""
        try:
            # Store in memory cache
            self._update_cache(analysis_id, result_data)
            
            # Store in file
            file_path = os.path.join(self.storage_dir, f"{analysis_id}.json")
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(result_data, f, indent=2, default=str)
            
            logger.debug(f"Stored result: {analysis_id}")
            
        except Exception as e:
            logger.error(f"Failed to store result {analysis_id}: {str(e)}")
            raise
    
    def _update_cache(self, analysis_id: str, result_data: Dict[str, Any]):
        """Update memory cache with size and TTL management"""
        # Manage cache size
        if len(self.memory_cache) >= self.max_cache_size:
            # Remove oldest entry
            oldest_key = min(self.cache_expiry.keys(), key=lambda k: self.cache_expiry[k])
            del self.memory_cache[oldest_key]
            del self.cache_expiry[oldest_key]
        
        # Add to cache
        self.memory_cache[analysis_id] = result_data
        self.cache_expiry[analysis_id] = datetime.now() + timedelta(hours=self.cache_ttl_hours)
    
    def _is_cache_valid(self, analysis_id: str) -> bool:
        """Check if cache entry is valid and not expired"""
        if analysis_id not in self.memory_cache:
            return False
        
        if analysis_id not in self.cache_expiry:
            return False
        
        return datetime.now() < self.cache_expiry[analysis_id]
    
    def _create_summary(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a summary of analysis data"""
        summary = {}
        
        if "extracted_skills" in data:
            summary["skills_count"] = len(data["extracted_skills"])
        
        if "personal_info" in data:
            summary["candidate_name"] = data["personal_info"].get("name", "Unknown")
        
        if "skill_gaps" in data:
            summary["gaps_count"] = len(data["skill_gaps"])
        
        if "overall_match_score" in data:
            summary["match_score"] = data["overall_match_score"]
        
        return summary


# Global storage instance
_storage_instance = None


async def get_storage() -> ResultsStorage:
    """Get or create global storage instance"""
    global _storage_instance
    if _storage_instance is None:
        _storage_instance = ResultsStorage()
    return _storage_instance
