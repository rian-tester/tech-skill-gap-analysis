"""
CV Parser Service for extracting content from various document formats
"""

import logging
from typing import Dict, Any, List, Optional
import tempfile
import os
import re
import asyncio
from datetime import datetime
import uuid

# Document processing libraries
try:
    import PyPDF2
    from pdfplumber import PDF
except ImportError:
    PyPDF2 = None
    PDF = None

try:
    from docx import Document
except ImportError:
    Document = None

logger = logging.getLogger(__name__)


class CVParser:
    """
    Service for parsing CV/Resume documents and extracting structured information
    """
    
    def __init__(self):
        """Initialize the CV parser"""
        self.supported_formats = ['.pdf', '.docx', '.doc', '.txt']
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        logger.info("CV Parser initialized")
    
    async def parse_document(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """
        Parse document and extract structured information
        """
        try:
            file_extension = os.path.splitext(filename)[1].lower()
            
            if file_extension not in self.supported_formats:
                raise ValueError(f"Unsupported file format: {file_extension}")
            
            # Extract text based on file type
            if file_extension == '.pdf':
                raw_text = await self._extract_pdf_text(file_content)
            elif file_extension in ['.docx', '.doc']:
                raw_text = await self._extract_docx_text(file_content)
            elif file_extension == '.txt':
                raw_text = file_content.decode('utf-8')
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
            
            # Parse structured information
            parsed_data = await self._parse_cv_content(raw_text)
            parsed_data['raw_text'] = raw_text
            parsed_data['filename'] = filename
            parsed_data['file_type'] = file_extension
            parsed_data['processing_id'] = str(uuid.uuid4())
            parsed_data['processed_at'] = datetime.now().isoformat()
            
            return parsed_data
            
        except Exception as e:
            logger.error(f"Document parsing failed: {str(e)}")
            raise
    
    async def _extract_pdf_text(self, file_content: bytes) -> str:
        """Extract text from PDF file"""
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_file:
                temp_file.write(file_content)
                temp_file_path = temp_file.name
            
            text = ""
            
            # Try pdfplumber first (better for complex layouts)
            if PDF:
                try:
                    with PDF.open(temp_file_path) as pdf:
                        for page in pdf.pages:
                            page_text = page.extract_text()
                            if page_text:
                                text += page_text + "\n"
                except Exception as e:
                    logger.warning(f"pdfplumber failed: {e}, trying PyPDF2")
            
            # Fallback to PyPDF2
            if not text and PyPDF2:
                try:
                    with open(temp_file_path, 'rb') as file:
                        reader = PyPDF2.PdfReader(file)
                        for page in reader.pages:
                            text += page.extract_text() + "\n"
                except Exception as e:
                    logger.warning(f"PyPDF2 failed: {e}")
            
            # Cleanup
            os.unlink(temp_file_path)
            
            if not text:
                raise ValueError("Could not extract text from PDF")
            
            return text
            
        except Exception as e:
            logger.error(f"PDF text extraction failed: {str(e)}")
            raise
    
    async def _extract_docx_text(self, file_content: bytes) -> str:
        """Extract text from DOCX file"""
        try:
            if not Document:
                raise ImportError("python-docx not installed")
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as temp_file:
                temp_file.write(file_content)
                temp_file_path = temp_file.name
            
            # Extract text
            doc = Document(temp_file_path)
            text = ""
            
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + " "
                    text += "\n"
            
            # Cleanup
            os.unlink(temp_file_path)
            
            return text
            
        except Exception as e:
            logger.error(f"DOCX text extraction failed: {str(e)}")
            raise
    
    async def _parse_cv_content(self, text: str) -> Dict[str, Any]:
        """Parse CV content and extract structured information"""
        try:
            parsed_data = {
                "personal_info": await self._extract_personal_info(text),
                "sections": await self._extract_sections(text),
                "skills": await self._extract_skills_section(text),
                "experience": await self._extract_experience(text),
                "education": await self._extract_education(text),
                "certifications": await self._extract_certifications(text),
                "languages": await self._extract_languages(text)
            }
            
            return parsed_data
            
        except Exception as e:
            logger.error(f"CV content parsing failed: {str(e)}")
            raise
    
    async def _extract_personal_info(self, text: str) -> Dict[str, Any]:
        """Extract personal information from CV text"""
        personal_info = {}
        
        # Extract email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, text)
        if email_match:
            personal_info['email'] = email_match.group()
        
        # Extract phone numbers
        phone_patterns = [
            r'(\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',
            r'(\+\d{1,3}[-.\s]?)?\d{3}[-.\s]?\d{3}[-.\s]?\d{4}',
            r'(\+\d{1,3}[-.\s]?)?\d{10}'
        ]
        
        for pattern in phone_patterns:
            phone_match = re.search(pattern, text)
            if phone_match:
                personal_info['phone'] = phone_match.group()
                break
        
        # Extract LinkedIn profile
        linkedin_pattern = r'linkedin\.com/in/[\w-]+'
        linkedin_match = re.search(linkedin_pattern, text, re.IGNORECASE)
        if linkedin_match:
            personal_info['linkedin'] = "https://" + linkedin_match.group()
        
        # Extract GitHub profile
        github_pattern = r'github\.com/[\w-]+'
        github_match = re.search(github_pattern, text, re.IGNORECASE)
        if github_match:
            personal_info['github'] = "https://" + github_match.group()
        
        # Extract location (basic pattern)
        location_patterns = [
            r'([A-Za-z\s]+,\s*[A-Z]{2})',  # City, ST
            r'([A-Za-z\s]+,\s*[A-Za-z\s]+)',  # City, Country
        ]
        
        for pattern in location_patterns:
            location_match = re.search(pattern, text)
            if location_match:
                personal_info['location'] = location_match.group(1)
                break
        
        # Extract name (first few words, often at the beginning)
        lines = text.split('\n')
        for line in lines[:5]:  # Check first 5 lines
            line = line.strip()
            if line and len(line.split()) >= 2 and len(line) < 50:
                # Basic name validation
                if not re.search(r'[0-9@]', line) and not line.lower().startswith(('email', 'phone', 'address')):
                    personal_info['name'] = line
                    break
        
        return personal_info
    
    async def _extract_sections(self, text: str) -> Dict[str, str]:
        """Extract different sections from CV"""
        sections = {}
        
        # Common section headers
        section_patterns = {
            'experience': r'(work experience|professional experience|employment|career history)',
            'education': r'(education|academic background|qualifications)',
            'skills': r'(skills|technical skills|core competencies|expertise)',
            'projects': r'(projects|portfolio|work samples)',
            'certifications': r'(certifications|certificates|licenses)',
            'summary': r'(summary|profile|objective|about)',
            'achievements': r'(achievements|accomplishments|awards)'
        }
        
        lines = text.split('\n')
        current_section = None
        section_content = []
        
        for line in lines:
            line_lower = line.lower().strip()
            
            # Check if line is a section header
            found_section = None
            for section_name, pattern in section_patterns.items():
                if re.search(pattern, line_lower):
                    found_section = section_name
                    break
            
            if found_section:
                # Save previous section
                if current_section and section_content:
                    sections[current_section] = '\n'.join(section_content)
                
                # Start new section
                current_section = found_section
                section_content = []
            elif current_section:
                section_content.append(line)
        
        # Save last section
        if current_section and section_content:
            sections[current_section] = '\n'.join(section_content)
        
        return sections
    
    async def _extract_skills_section(self, text: str) -> List[str]:
        """Extract skills from the skills section"""
        skills = []
        
        # Find skills section
        sections = await self._extract_sections(text)
        skills_text = sections.get('skills', '')
        
        if skills_text:
            # Split by common delimiters
            skill_items = re.split(r'[,;•\n\t]', skills_text)
            
            for item in skill_items:
                item = item.strip()
                if item and len(item) > 1 and len(item) < 50:
                    # Clean up the skill name
                    item = re.sub(r'^[-•\s]+', '', item)
                    item = re.sub(r'[^\w\s+#.-]', '', item)
                    if item:
                        skills.append(item)
        
        return skills
    
    async def _extract_experience(self, text: str) -> List[Dict[str, Any]]:
        """Extract work experience entries"""
        experience = []
        
        sections = await self._extract_sections(text)
        exp_text = sections.get('experience', '')
        
        if exp_text:
            # Split experience entries (basic approach)
            entries = re.split(r'\n\s*\n', exp_text)
            
            for entry in entries:
                if len(entry.strip()) > 20:  # Minimum length for valid entry
                    exp_entry = {
                        'description': entry.strip(),
                        'dates': self._extract_dates(entry),
                        'company': self._extract_company(entry),
                        'position': self._extract_position(entry)
                    }
                    experience.append(exp_entry)
        
        return experience
    
    async def _extract_education(self, text: str) -> List[Dict[str, Any]]:
        """Extract education entries"""
        education = []
        
        sections = await self._extract_sections(text)
        edu_text = sections.get('education', '')
        
        if edu_text:
            entries = re.split(r'\n\s*\n', edu_text)
            
            for entry in entries:
                if len(entry.strip()) > 10:
                    edu_entry = {
                        'description': entry.strip(),
                        'dates': self._extract_dates(entry),
                        'institution': self._extract_institution(entry),
                        'degree': self._extract_degree(entry)
                    }
                    education.append(edu_entry)
        
        return education
    
    async def _extract_certifications(self, text: str) -> List[str]:
        """Extract certifications"""
        certifications = []
        
        sections = await self._extract_sections(text)
        cert_text = sections.get('certifications', '')
        
        if cert_text:
            cert_items = re.split(r'[,;\n]', cert_text)
            
            for item in cert_items:
                item = item.strip()
                if item and len(item) > 3:
                    certifications.append(item)
        
        return certifications
    
    async def _extract_languages(self, text: str) -> List[str]:
        """Extract languages"""
        languages = []
        
        # Look for language patterns
        lang_patterns = [
            r'(english|spanish|french|german|chinese|japanese|portuguese|italian|russian|arabic)',
            r'languages?:\s*([^\n]+)',
        ]
        
        for pattern in lang_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0] if match else ""
                if match:
                    languages.extend([lang.strip() for lang in match.split(',')])
        
        return list(set(languages))  # Remove duplicates
    
    def _extract_dates(self, text: str) -> List[str]:
        """Extract dates from text"""
        date_patterns = [
            r'\b\d{4}\s*[-–]\s*\d{4}\b',
            r'\b\d{4}\s*[-–]\s*present\b',
            r'\b[A-Za-z]+\s+\d{4}\s*[-–]\s*[A-Za-z]+\s+\d{4}\b',
            r'\b\d{1,2}/\d{4}\s*[-–]\s*\d{1,2}/\d{4}\b'
        ]
        
        dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            dates.extend(matches)
        
        return dates
    
    def _extract_company(self, text: str) -> Optional[str]:
        """Extract company name from experience text"""
        lines = text.split('\n')
        for line in lines[:3]:  # Check first few lines
            line = line.strip()
            if line and not re.search(r'\d{4}', line):  # Skip lines with years
                return line
        return None
    
    def _extract_position(self, text: str) -> Optional[str]:
        """Extract position title from experience text"""
        lines = text.split('\n')
        if lines:
            return lines[0].strip()
        return None
    
    def _extract_institution(self, text: str) -> Optional[str]:
        """Extract institution name from education text"""
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if line and not re.search(r'\d{4}', line):
                return line
        return None
    
    def _extract_degree(self, text: str) -> Optional[str]:
        """Extract degree from education text"""
        degree_patterns = [
            r'(bachelor|master|phd|doctorate|associate|diploma)',
            r'(b\.?s\.?|m\.?s\.?|m\.?a\.?|ph\.?d\.?)',
            r'(degree|certification)'
        ]
        
        for pattern in degree_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                # Extract surrounding context
                start = max(0, match.start() - 20)
                end = min(len(text), match.end() + 20)
                return text[start:end].strip()
        
        return None
    
    def validate_file(self, filename: str, file_size: int) -> bool:
        """Validate file format and size"""
        # Check file extension
        file_extension = os.path.splitext(filename)[1].lower()
        if file_extension not in self.supported_formats:
            return False
        
        # Check file size
        if file_size > self.max_file_size:
            return False
        
        return True
