"""
CV Parser Service - Streamlined and Role-Agnostic
Enhanced with LLM assistance for complex CV layouts
"""
import os
import re
import tempfile
import uuid
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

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

# LLM imports for enhanced parsing
try:
    from langchain_openai import ChatOpenAI
    from langchain.prompts import ChatPromptTemplate
    from langchain.output_parsers import PydanticOutputParser
    from pydantic import BaseModel, Field
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False

from ..core.config import settings
from .cv_parser_config import CVParserConfig

logger = logging.getLogger(__name__)


class CVStructure(BaseModel):
    """Pydantic model for structured CV parsing output"""
    personal_info: Dict[str, Any] = Field(description="Personal information")
    skills: List[str] = Field(description="Technical and professional skills")
    software_tools: List[str] = Field(description="Software, tools, and technologies")
    experience: List[Dict[str, Any]] = Field(description="Work experience entries")
    education: List[Dict[str, Any]] = Field(description="Education background")
    certifications: List[Dict[str, Any]] = Field(description="Certifications")
    languages: List[Dict[str, str]] = Field(description="Language proficiencies")
    summary: str = Field(description="Professional summary")
    sections: Dict[str, str] = Field(description="Raw sections")


class CVParser:
    """Streamlined CV Parser with role-agnostic capabilities"""
    
    def __init__(self, target_roles: Optional[List[str]] = None):
        self.supported_formats = ['.pdf', '.docx', '.doc', '.txt']
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        self.target_roles = target_roles or []
        self.config = CVParserConfig()
        
        # Initialize LLM
        self.llm = None
        if LLM_AVAILABLE and settings.openai_api_key:
            try:
                self.llm = ChatOpenAI(
                    openai_api_key=settings.openai_api_key,
                    model="gpt-4o-mini",
                    temperature=0.1,
                    max_tokens=2000
                )
            except Exception as e:
                logger.warning(f"LLM initialization failed: {e}")
    
    async def parse_document(self, file_content: bytes, filename: str, 
                           target_roles: Optional[List[str]] = None) -> Dict[str, Any]:
        """Parse document and extract structured information"""
        try:
            # Update target roles if provided
            if target_roles:
                self.target_roles = target_roles
            
            # Validate file
            file_extension = os.path.splitext(filename)[1].lower()
            if file_extension not in self.supported_formats:
                raise ValueError(f"Unsupported file format: {file_extension}")
            
            # Extract text
            raw_text = await self._extract_text(file_content, file_extension)
            
            # Parse with LLM first, fallback to pattern matching
            parsed_data = await self._parse_cv_content(raw_text)
            
            # Add metadata
            parsed_data.update({
                'raw_text': raw_text,
                'filename': filename,
                'file_type': file_extension,
                'processing_id': str(uuid.uuid4()),
                'processed_at': datetime.now().isoformat(),
                'target_roles': self.target_roles
            })
            
            return parsed_data
            
        except Exception as e:
            logger.error(f"Document parsing failed: {str(e)}")
            raise
    
    async def _extract_text(self, file_content: bytes, file_extension: str) -> str:
        """Extract text from document based on file type"""
        if file_extension == '.pdf':
            return await self._extract_pdf_text(file_content)
        elif file_extension in ['.docx', '.doc']:
            return await self._extract_docx_text(file_content)
        elif file_extension == '.txt':
            return file_content.decode('utf-8')
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
    
    async def _extract_pdf_text(self, file_content: bytes) -> str:
        """Extract text from PDF"""
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_file:
            temp_file.write(file_content)
            temp_file_path = temp_file.name
        
        try:
            text = ""
            # Try pdfplumber first
            if PDF:
                try:
                    with PDF.open(temp_file_path) as pdf:
                        text = "\n".join(page.extract_text() or "" for page in pdf.pages)
                except Exception:
                    pass
            
            # Fallback to PyPDF2
            if not text and PyPDF2:
                try:
                    with open(temp_file_path, 'rb') as file:
                        reader = PyPDF2.PdfReader(file)
                        text = "\n".join(page.extract_text() for page in reader.pages)
                except Exception:
                    pass
            
            if not text:
                raise ValueError("Could not extract text from PDF")
            return text
        finally:
            os.unlink(temp_file_path)
    
    async def _extract_docx_text(self, file_content: bytes) -> str:
        """Extract text from DOCX"""
        if not Document:
            raise ImportError("python-docx not installed")
        
        with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as temp_file:
            temp_file.write(file_content)
            temp_file_path = temp_file.name
        
        try:
            doc = Document(temp_file_path)
            text = "\n".join(paragraph.text for paragraph in doc.paragraphs)
            
            # Add table text
            for table in doc.tables:
                for row in table.rows:
                    text += "\n" + " ".join(cell.text for cell in row.cells)
            
            return text
        finally:
            os.unlink(temp_file_path)
    
    async def _parse_cv_content(self, text: str) -> Dict[str, Any]:
        """Parse CV content using LLM or pattern matching"""
        # Try LLM first
        if self.llm:
            try:
                return await self._llm_parse_cv(text)
            except Exception as e:
                logger.warning(f"LLM parsing failed, using pattern matching: {e}")
        
        # Fallback to pattern-based parsing
        return await self._pattern_parse_cv(text)
    
    async def _llm_parse_cv(self, text: str) -> Dict[str, Any]:
        """Use LLM for intelligent CV parsing"""
        parser = PydanticOutputParser(pydantic_object=CVStructure)
        
        role_context = f"Target roles: {', '.join(self.target_roles)}" if self.target_roles else ""
        
        prompt = ChatPromptTemplate.from_template("""
You are an expert CV parser. Extract structured information from this CV.

{role_context}

CV TEXT:
{cv_text}

Extract:
1. Personal info (name, email, phone, location, links)
2. ALL skills and technologies mentioned
3. Work experience with details
4. Education background
5. Certifications
6. Languages with proficiency
7. Professional summary
8. Organize into logical sections

{format_instructions}
""")
        
        formatted_prompt = prompt.format(
            role_context=role_context,
            cv_text=text[:6000],  # Limit for token constraints
            format_instructions=parser.get_format_instructions()
        )
        
        response = await self.llm.ainvoke([{"role": "user", "content": formatted_prompt}])
        cv_structure = parser.parse(response.content)
        
        return cv_structure.dict()
    
    async def _pattern_parse_cv(self, text: str) -> Dict[str, Any]:
        """Pattern-based CV parsing as fallback"""
        sections = self._extract_sections(text)
        
        return {
            "personal_info": self._extract_personal_info(text),
            "sections": sections,
            "skills": self._extract_from_section(sections, 'skills'),
            "software_tools": self._extract_software_tools(text),
            "experience": self._extract_experience(sections.get('experience', '')),
            "education": self._extract_education(sections.get('education', '')),
            "certifications": self._extract_certifications(sections.get('certifications', '')),
            "languages": self._extract_languages(sections.get('languages', '')),
            "summary": sections.get('summary', 'No summary found')
        }
    
    def _extract_sections(self, text: str) -> Dict[str, str]:
        """Extract sections using configured patterns"""
        sections = {}
        lines = text.split('\n')
        current_section = None
        section_content = []
        
        for line in lines:
            line_stripped = line.strip()
            if not line_stripped:
                continue
            
            # Check for section headers
            found_section = None
            for section_name, pattern in self.config.SECTION_PATTERNS.items():
                if re.match(pattern, line_stripped.lower()) and len(line_stripped) < 50:
                    found_section = section_name
                    break
            
            if found_section:
                if current_section and section_content:
                    sections[current_section] = '\n'.join(section_content)
                current_section = found_section
                section_content = []
            elif current_section:
                section_content.append(line_stripped)
        
        if current_section and section_content:
            sections[current_section] = '\n'.join(section_content)
        
        return sections
    
    def _extract_personal_info(self, text: str) -> Dict[str, Any]:
        """Extract personal information using patterns"""
        info = {}
        
        # Name (first few lines, proper case)
        for line in text.split('\n')[:10]:
            line = line.strip()
            if (line and re.match(r'^[A-Z][a-z]+ [A-Z][a-z]+', line) and 
                not re.search(r'[0-9@+]', line) and len(line) < 50):
                info['name'] = line
                break
        
        # Email
        email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        if email_match:
            info['email'] = email_match.group()
        
        # Phone
        phone_match = re.search(r'\+\d{10,15}|\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
        if phone_match:
            info['phone'] = phone_match.group()
        
        # Location
        location_match = re.search(r'([A-Za-z\s]+,\s*[A-Za-z\s]+)', text)
        if location_match:
            info['location'] = location_match.group()
        
        # LinkedIn
        linkedin_match = re.search(r'linkedin\.com/in/[\w-]+', text, re.IGNORECASE)
        if linkedin_match:
            info['linkedin'] = "https://" + linkedin_match.group()
        
        return info
    
    def _extract_software_tools(self, text: str) -> List[str]:
        """Extract software tools based on role categories"""
        # Auto-detect role categories from CV content
        role_categories = self.config.detect_role_category(text)
        
        # Get relevant patterns
        patterns = self.config.get_software_patterns_for_roles(role_categories)
        
        tools = set()
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                clean_match = re.sub(r'\s+', ' ', match.strip())
                if clean_match and len(clean_match) > 1:
                    tools.add(clean_match)
        
        return list(tools)
    
    def _extract_from_section(self, sections: Dict[str, str], section_name: str) -> List[str]:
        """Extract items from a specific section"""
        section_text = sections.get(section_name, '')
        if not section_text:
            return []
        
        # Split by common delimiters
        items = re.split(r'[,;•\n\t|]', section_text)
        
        cleaned_items = []
        for item in items:
            item = re.sub(r'^[-•\s]+', '', item.strip())
            if item and len(item) > 1 and len(item) < 100:
                cleaned_items.append(item)
        
        return cleaned_items
    
    def _extract_experience(self, exp_text: str) -> List[Dict[str, Any]]:
        """Extract work experience entries"""
        if not exp_text:
            return []
        
        # Split by date patterns
        entries = re.split(r'\n(?=\d{4}|\w+\s+\d{4})', exp_text)
        
        experience = []
        for entry in entries:
            if len(entry.strip()) > 20:
                lines = entry.split('\n')
                experience.append({
                    'title': lines[0].strip() if lines else '',
                    'description': entry.strip(),
                    'dates': self._extract_dates(entry)
                })
        
        return experience
    
    def _extract_education(self, edu_text: str) -> List[Dict[str, Any]]:
        """Extract education entries"""
        if not edu_text:
            return []
        
        entries = re.split(r'\n(?=\w+.*\d{4})', edu_text)
        

        
        # Look for professional profile
        if 'professional profile' in text.lower():
            lines = text.split('\n')
            in_profile = False
            profile_lines = []
            
            for line in lines:
                if 'professional profile' in line.lower():
                    in_profile = True
                    continue
                elif in_profile:
                    if line.strip() and not line.isupper():
                        profile_lines.append(line.strip())
                    elif line.strip() and line.isupper() and len(profile_lines) > 0:
                        break
            
            if profile_lines:
                return ' '.join(profile_lines)
        
        return "Professional summary not found"
    
    async def _extract_text_items(self, text: str, section_name: str, delimiters: str = r'[,;•\n\t]') -> List[str]:
        """Generic method to extract items from a text section"""
        items = []
        
        sections = await self._extract_sections(text)
        section_text = sections.get(section_name, '')
        
        if section_text:
            # Split by delimiters and clean up
            item_list = re.split(delimiters, section_text)
            
            for item in item_list:
                item = item.strip()
                if item and len(item) > 1 and len(item) < 100:
                    # Clean up the item
                    item = re.sub(r'^[-•\s]+', '', item)
                    item = re.sub(r'[^\w\s+#.-()]', '', item)
                    if item:
                        items.append(item)
        
        return items
    
    async def _extract_skills_section(self, text: str) -> List[str]:
        """Extract skills from the skills section"""
        return await self._extract_text_items(text, 'skills')
    
    async def _extract_certifications(self, text: str) -> List[Dict[str, Any]]:
        """Extract certifications with enhanced parsing"""
        certifications = []
        
        sections = await self._extract_sections(text)
        cert_text = sections.get('certifications', '') or sections.get('certificate', '')
        
        if cert_text:
            # Look for certification entries with issuer and dates
            cert_lines = cert_text.split('\n')
            current_cert = {}
            
            for line in cert_lines:
                line = line.strip()
                if not line:
                    continue
                
                # Look for issuer patterns
                if re.search(r'issued|issuer|by', line, re.IGNORECASE):
                    if current_cert:
                        certifications.append(current_cert)
                    current_cert = {'issuer': line}
                
                # Look for credential ID patterns
                elif re.search(r'credential|id|number', line, re.IGNORECASE):
                    if current_cert:
                        current_cert['credential_id'] = line
                
                # Look for dates
                elif self._extract_dates(line):
                    if current_cert:
                        current_cert['date'] = line
                
                # Otherwise it's likely the certification name
                else:
                    if not current_cert:
                        current_cert = {}
                    current_cert['name'] = line
            
            # Add the last certification
            if current_cert:
                certifications.append(current_cert)
        
        return certifications
    
    async def _extract_experience(self, text: str) -> List[Dict[str, Any]]:
        """Extract work experience entries with enhanced parsing"""
        experience = []
        
        sections = await self._extract_sections(text)
        exp_text = sections.get('experience', '') or sections.get('employment', '')
        
        if exp_text:
            # Split by date patterns or double newlines
            entries = re.split(r'\n\s*(?=(?:\w+\s+)?\d{4}|\w+\s+\d{4})', exp_text)
            
            for entry in entries:
                entry = entry.strip()
                if len(entry) > 20:  # Minimum length for valid entry
                    lines = entry.split('\n')
                    exp_entry = {
                        'title': self._extract_job_title(lines),
                        'company': self._extract_company_name(lines),
                        'dates': self._extract_dates(entry),
                        'description': entry,
                        'responsibilities': self._extract_responsibilities(lines)
                    }
                    experience.append(exp_entry)
        
        return experience
    
    async def _extract_education(self, text: str) -> List[Dict[str, Any]]:
        """Extract education entries with enhanced parsing"""
        education = []
        
        sections = await self._extract_sections(text)
        edu_text = sections.get('education', '') or sections.get('academic', '')
        
        if edu_text:
            entries = re.split(r'\n\s*(?=\w+.*\(\d{4})', edu_text)
            
            for entry in entries:
                entry = entry.strip()
                if len(entry) > 10:
                    edu_entry = {
                        'institution': self._extract_institution_name(entry),
                        'degree': self._extract_degree_info(entry),
                        'dates': self._extract_dates(entry),
                        'description': entry,
                        'achievements': self._extract_achievements(entry)
                    }
                    education.append(edu_entry)
        
        return education
    
    async def _extract_languages(self, text: str) -> List[Dict[str, str]]:
        """Extract languages with proficiency levels"""
        languages = []
        
        sections = await self._extract_sections(text)
        lang_text = sections.get('languages', '') or sections.get('language', '')
        
        if lang_text:
            lines = lang_text.split('\n')
            current_lang = None
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Check if it's a language name
                if re.match(r'^[A-Z][a-z]+$', line):
                    current_lang = line
                # Check if it's a proficiency level
                elif current_lang and re.match(r'^(Beginner|Elementary|Intermediate|Advanced|Fluent|Native|Expert|Proficient)$', line, re.IGNORECASE):
                    languages.append({
                        'language': current_lang,
                        'proficiency': line
                    })
                    current_lang = None
                # Handle combined format like "English: Native"
                elif ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        languages.append({
                            'language': parts[0].strip(),
                            'proficiency': parts[1].strip()
                        })
        
        # Fallback: search for common language patterns in full text
        if not languages:
            lang_patterns = [
                r'(English|Spanish|French|German|Chinese|Japanese|Portuguese|Italian|Russian|Arabic|Indonesian|Mandarin)',
            ]
            
            for pattern in lang_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    if not any(lang['language'].lower() == match.lower() for lang in languages):
                        languages.append({
                            'language': match,
                            'proficiency': 'Not specified'
                        })
        
        return languages
    
    # Enhanced helper methods
    def _extract_job_title(self, lines: List[str]) -> Optional[str]:
        """Extract job title from experience lines"""
        for line in lines[:3]:
            line = line.strip()
            # Look for patterns like "Junior 3D Artist" or "Pipeline TD"
            if re.search(r'\b(Developer|Engineer|Artist|Designer|Manager|Lead|Senior|Junior|Intern)\b', line, re.IGNORECASE):
                return line
        return lines[0].strip() if lines else None
    
    def _extract_company_name(self, lines: List[str]) -> Optional[str]:
        """Extract company name from experience lines"""
        for line in lines[:5]:
            line = line.strip()
            # Look for "at Company" patterns
            at_match = re.search(r'\bat\s+(.+?)(?:\s|$)', line, re.IGNORECASE)
            if at_match:
                return at_match.group(1)
            # Look for lines ending with company-like names
            if re.search(r'\b(Studio|Technologies|Company|Corp|Inc|Ltd|LLC)\b', line, re.IGNORECASE):
                return line
        return None
    
    def _extract_responsibilities(self, lines: List[str]) -> List[str]:
        """Extract key responsibilities from experience lines"""
        responsibilities = []
        for line in lines[2:]:  # Skip title and company lines
            line = line.strip()
            # Look for bullet points or responsibility indicators
            if re.match(r'^[•·-]\s*', line) or line.startswith(('Created', 'Developed', 'Managed', 'Led', 'Designed')):
                clean_line = re.sub(r'^[•·-]\s*', '', line)
                if len(clean_line) > 10:
                    responsibilities.append(clean_line)
        return responsibilities[:5]  # Limit to top 5 responsibilities
    
    def _extract_institution_name(self, text: str) -> Optional[str]:
        """Extract institution name from education text"""
        lines = text.split('\n')
        for line in lines[:3]:
            line = line.strip()
            # Look for institution patterns
            if re.search(r'\b(University|Institute|College|School|Academy)\b', line, re.IGNORECASE):
                return line
        return lines[0].strip() if lines else None
    
    def _extract_degree_info(self, text: str) -> Optional[str]:
        """Extract degree information"""
        degree_patterns = [
            r'(Bachelor[\'s]*\s+of\s+\w+)',
            r'(Master[\'s]*\s+of\s+\w+)',
            r'(Diploma\s+of\s+\w+)',
            r'\b(B\.?[AS]\.?|M\.?[AS]\.?|Ph\.?D\.?|MBA)\b',
        ]
        
        for pattern in degree_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1) if isinstance(match.group(1), str) else match.group(0)
        
        return None
    
    def _extract_achievements(self, text: str) -> List[str]:
        """Extract academic achievements"""
        achievements = []
        achievement_patterns = [
            r"Dean['\s]*s?\s+(?:Merit\s+)?List",
            r"Cum\s+Laude",
            r"Magna\s+Cum\s+Laude", 
            r"Summa\s+Cum\s+Laude",
            r"Honor[s]?\s+(?:Roll|List)",
            r"GPA:?\s*[0-9.]+",
        ]
        
        for pattern in achievement_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            achievements.extend(matches)
        
        return achievements
    
    def _extract_dates(self, text: str) -> List[str]:
        """Extract dates from text with enhanced patterns"""
        date_patterns = [
            r'\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\s*[-–]\s*(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\b',
            r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4}\s*[-–]\s*(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4}\b',
            r'\b\d{4}\s*[-–]\s*(?:\d{4}|Present|Current)\b',
            r'\b\d{1,2}/\d{4}\s*[-–]\s*\d{1,2}/\d{4}\b',
            r'\(\d{4}[-–]\d{4}\)',
        ]
        
        dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            dates.extend(matches)
        
        return dates
    
    def _generate_experience_summary(self, experience_list: List[Dict[str, Any]]) -> str:
        """Generate experience summary from experience list"""
        if not experience_list:
            return "No work experience found"
        
        total_jobs = len(experience_list)
        job_titles = [exp.get('title', 'Position') for exp in experience_list[:3]]
        
        return f"Professional with {total_jobs} work experiences including {', '.join(job_titles)}"
    
    def _generate_education_summary(self, education_list: List[Dict[str, Any]]) -> str:
        """Generate education summary from education list"""
        if not education_list:
            return "No education information found"
        
        degrees = [edu.get('degree', 'Degree') for edu in education_list]
        institutions = [edu.get('institution', 'Institution') for edu in education_list]
        
        return f"Education: {', '.join(degrees)} from {', '.join(institutions)}"
    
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
