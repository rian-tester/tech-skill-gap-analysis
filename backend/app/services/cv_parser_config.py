"""
Configuration for CV Parser - Role-specific patterns and extractors
"""

from typing import Dict, List, Any
import re


class CVParserConfig:
    """Configuration class for role-specific CV parsing patterns"""
    
    # Common section patterns that work across all roles
    SECTION_PATTERNS = {
        'experience': r'(work experience|professional experience|employment|career history|employment history|experiences)',
        'education': r'(education|academic background|qualifications|academic)',
        'skills': r'(skills|technical skills|core competencies|expertise|skill)',
        'software': r'(software|softwares|tools|technologies|tech stack)',
        'projects': r'(projects|portfolio|work samples)',
        'certifications': r'(certifications|certificates|licenses|certificate)',
        'summary': r'(summary|profile|objective|about|professional profile)',
        'achievements': r'(achievements|accomplishments|awards)',
        'languages': r'(languages|language)',
        'contact': r'(contact|contact information)'
    }
    
    # Role-specific software/tool patterns
    ROLE_SOFTWARE_PATTERNS = {
        'ai_ml': [
            r'\b(?:Python|R|Julia|MATLAB)\b',
            r'\b(?:TensorFlow|PyTorch|Keras|Scikit-learn)\b',
            r'\b(?:Jupyter|Anaconda|Pandas|NumPy|SciPy)\b',
            r'\b(?:OpenCV|YOLO|BERT|GPT|Transformer)\b',
            r'\b(?:MLflow|Kubeflow|TensorBoard|Weights & Biases)\b',
            r'\b(?:Docker|Kubernetes|AWS|GCP|Azure)\b'
        ],
        'game_dev': [
            r'\bUnreal\s+Engine(?:\s+[0-9]+)?\b',
            r'\bUnity(?:\s+3D|\s+Engine)?\b',
            r'\b(?:C\+\+|C#|Lua|Python|GDScript)\b',
            r'\b(?:Blender|Maya|3ds Max|Houdini|ZBrush)\b',
            r'\b(?:Substance\s+(?:Painter|Designer)|Photoshop)\b',
            r'\b(?:Perforce|Git|GitHub|GitLab)\b'
        ],
        'web_dev': [
            r'\b(?:React|Angular|Vue\.js|Svelte)\b',
            r'\b(?:Node\.js|Express|Django|Flask|FastAPI)\b',
            r'\b(?:JavaScript|TypeScript|Python|Java|Go)\b',
            r'\b(?:Docker|Kubernetes|AWS|GCP|Azure)\b',
            r'\b(?:PostgreSQL|MySQL|MongoDB|Redis)\b',
            r'\b(?:Git|GitHub|GitLab|Jenkins|CI/CD)\b'
        ],
        'mobile_dev': [
            r'\b(?:Swift|Kotlin|Java|Objective-C|Dart)\b',
            r'\b(?:iOS|Android|React Native|Flutter|Xamarin)\b',
            r'\b(?:Xcode|Android Studio|VS Code)\b',
            r'\b(?:Firebase|AWS|Core Data|SQLite)\b',
            r'\b(?:TestFlight|App Store|Google Play)\b'
        ],
        'data_analytics': [
            r'\b(?:Python|R|SQL|Scala|Java)\b',
            r'\b(?:Pandas|NumPy|Apache Spark|Kafka)\b',
            r'\b(?:Tableau|Power BI|Looker|QlikView)\b',
            r'\b(?:Snowflake|BigQuery|Redshift|Databricks)\b',
            r'\b(?:Airflow|dbt|Great Expectations)\b'
        ],
        'robotics_iot': [
            r'\b(?:C\+\+|C|Python|ROS|MATLAB)\b',
            r'\b(?:Arduino|Raspberry Pi|ESP32|NVIDIA Jetson)\b',
            r'\b(?:OpenCV|PCL|Gazebo|RViz)\b',
            r'\b(?:MQTT|LoRaWAN|Zigbee|Bluetooth)\b',
            r'\b(?:TensorRT|CUDA|OpenVINO)\b'
        ],
        'blockchain_fintech': [
            r'\b(?:Solidity|Rust|Go|JavaScript|Python)\b',
            r'\b(?:Ethereum|Bitcoin|Polygon|Solana)\b',
            r'\b(?:Web3\.js|Ethers\.js|Hardhat|Truffle)\b',
            r'\b(?:MetaMask|Chainlink|IPFS|The Graph)\b',
            r'\b(?:Smart Contracts|DeFi|NFT|DAO)\b'
        ]
    }
    
    # Generic patterns that work across roles
    GENERIC_SOFTWARE_PATTERNS = [
        r'\b[A-Z][a-zA-Z]+\s+(?:Engine|Studio|Designer|Painter|IDE|Framework)\b',
        r'\b(?:VS Code|Visual Studio|IntelliJ|Eclipse|Atom|Sublime)\b',
        r'\b(?:Git|GitHub|GitLab|Bitbucket|SVN|Mercurial)\b',
        r'\b(?:Docker|Kubernetes|Jenkins|Travis|CircleCI)\b',
        r'\b(?:AWS|Azure|GCP|Heroku|DigitalOcean|Vercel)\b',
        r'\b[A-Z]{2,}\b(?=\s|$)',  # Acronyms like API, SDK, CLI
    ]
    
    @classmethod
    def get_software_patterns_for_roles(cls, role_categories: List[str]) -> List[str]:
        """Get software patterns for specific role categories"""
        patterns = []
        
        for category in role_categories:
            if category in cls.ROLE_SOFTWARE_PATTERNS:
                patterns.extend(cls.ROLE_SOFTWARE_PATTERNS[category])
        
        # Always include generic patterns
        patterns.extend(cls.GENERIC_SOFTWARE_PATTERNS)
        
        return patterns
    
    @classmethod
    def detect_role_category(cls, text: str) -> List[str]:
        """Auto-detect likely role categories from CV text"""
        text_lower = text.lower()
        categories = []
        
        # AI/ML indicators
        if any(keyword in text_lower for keyword in ['machine learning', 'tensorflow', 'pytorch', 'data scientist', 'ai engineer']):
            categories.append('ai_ml')
        
        # Game dev indicators
        if any(keyword in text_lower for keyword in ['unreal', 'unity', 'game dev', 'gameplay', '3d artist', 'vfx']):
            categories.append('game_dev')
        
        # Web dev indicators
        if any(keyword in text_lower for keyword in ['react', 'angular', 'django', 'web dev', 'frontend', 'backend']):
            categories.append('web_dev')
        
        # Mobile dev indicators
        if any(keyword in text_lower for keyword in ['ios', 'android', 'mobile dev', 'swift', 'kotlin', 'react native']):
            categories.append('mobile_dev')
        
        # Data/Analytics indicators
        if any(keyword in text_lower for keyword in ['data engineer', 'analytics', 'tableau', 'sql', 'big data']):
            categories.append('data_analytics')
        
        # Robotics/IoT indicators
        if any(keyword in text_lower for keyword in ['robotics', 'iot', 'embedded', 'arduino', 'ros', 'sensors']):
            categories.append('robotics_iot')
        
        # Blockchain/FinTech indicators
        if any(keyword in text_lower for keyword in ['blockchain', 'solidity', 'ethereum', 'defi', 'fintech', 'crypto']):
            categories.append('blockchain_fintech')
        
        # Default to generic if no specific category detected
        return categories if categories else ['web_dev']  # Web dev as most common default
