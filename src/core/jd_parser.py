"""
Job Description Parser & Skill Extractor
Uses LLM to convert raw JD text into structured data
"""
import json
import logging
from typing import Dict, Any
import openai
from anthropic import Anthropic
from pydantic import ValidationError

from .models import ParsedJobDescription, SkillGraph, ExperienceLevel

logger = logging.getLogger(__name__)


class JDParser:
    """
    Job Description Parser that extracts structured data from raw JD text
    """
    
    def __init__(self, api_provider: str = "openai", api_key: str = None):
        self.api_provider = api_provider.lower()
        
        if self.api_provider == "openai":
            try:
                # Create OpenAI client with minimal parameters to avoid conflicts
                self.client = openai.OpenAI(api_key=api_key)
            except TypeError as e:
                if "proxies" in str(e):
                    # This error suggests there's a global configuration issue
                    logger.warning(f"OpenAI client initialization failed: {e}")
                    logger.info("Trying to create client with clean httpx configuration")
                    
                    # Create a clean httpx client with minimal settings
                    import httpx
                    http_client = httpx.Client(
                        trust_env=False,  # Don't use environment proxy settings
                        verify=True
                    )
                    self.client = openai.OpenAI(
                        api_key=api_key,
                        http_client=http_client
                    )
                else:
                    raise
        elif self.api_provider == "anthropic":
            self.client = Anthropic(api_key=api_key)
        else:
            raise ValueError("Supported providers: 'openai', 'anthropic'")
    
    def parse_job_description(self, jd_text: str) -> ParsedJobDescription:
        """
        Parse raw job description text into structured data
        
        Args:
            jd_text: Raw job description text
            
        Returns:
            ParsedJobDescription object with extracted data
        """
        try:
            # Get structured data from LLM
            structured_data = self._extract_with_llm(jd_text)
            
            # Create skill graph
            skill_graph = self._create_skill_graph(structured_data)
            structured_data["skill_graph"] = skill_graph.dict()
            
            # Validate and create ParsedJobDescription
            parsed_jd = ParsedJobDescription(**structured_data)
            
            logger.info(f"Successfully parsed JD for role: {parsed_jd.job_title}")
            return parsed_jd
            
        except Exception as e:
            logger.error(f"Error parsing job description: {str(e)}")
            raise
    
    def _extract_with_llm(self, jd_text: str) -> Dict[str, Any]:
        """Extract structured data using LLM"""
        
        prompt = self._build_extraction_prompt(jd_text)
        
        if self.api_provider == "openai":
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert technical recruiter. Extract structured data from job descriptions with perfect accuracy."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=2000
            )
            content = response.choices[0].message.content
            
        elif self.api_provider == "anthropic":
            response = self.client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=2000,
                temperature=0.1,
                messages=[{
                    "role": "user", 
                    "content": f"You are an expert technical recruiter. Extract structured data from job descriptions with perfect accuracy.\n\n{prompt}"
                }]
            )
            content = response.content[0].text
        
        # Parse JSON response
        try:
            # Extract JSON from response if it contains additional text
            start = content.find('{')
            end = content.rfind('}') + 1
            json_str = content[start:end]
            
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.error(f"Response content: {content}")
            raise ValueError("LLM response was not valid JSON")
    
    def _build_extraction_prompt(self, jd_text: str) -> str:
        """Build the extraction prompt for the LLM"""
        
        return f"""
Parse the following job description and extract the requested information. Return ONLY a valid JSON object with the exact structure shown below.

Job Description:
{jd_text}

Required JSON structure:
{{
    "job_title": "exact title from the JD",
    "required_skills": ["skill1", "skill2", "skill3"],
    "preferred_skills": ["skill1", "skill2"],
    "responsibilities": ["responsibility1", "responsibility2"],
    "tools_and_technologies": ["tool1", "framework1", "platform1"],
    "experience_level": "Entry-level" | "Mid-level (3-5 years)" | "Senior (5+ years)" | "Lead/Principal (8+ years)" | "Executive/Director (10+ years)"
}}

Guidelines:
- Extract skills that are explicitly mentioned as required vs preferred
- Include programming languages, frameworks, tools, platforms, and methodologies
- Be comprehensive but avoid duplicates
- Use exact experience level strings from the options provided
- If experience level is unclear, infer from role title and responsibilities

Return ONLY the JSON object, no additional text.
"""
    
    def _create_skill_graph(self, structured_data: Dict[str, Any]) -> SkillGraph:
        """
        Create a skill graph/taxonomy from extracted skills
        """
        all_skills = (
            structured_data.get("required_skills", []) + 
            structured_data.get("preferred_skills", []) + 
            structured_data.get("tools_and_technologies", [])
        )
        
        # Use LLM to categorize skills
        categorized_skills = self._categorize_skills(all_skills)
        
        return SkillGraph(**categorized_skills)
    
    def _categorize_skills(self, skills: list) -> Dict[str, list]:
        """Categorize skills into taxonomy using LLM"""
        
        if not skills:
            return {}
        
        prompt = f"""
Categorize the following skills into the appropriate categories. Return ONLY a valid JSON object.

Skills to categorize: {skills}

Required JSON structure:
{{
    "programming_languages": ["Python", "JavaScript"],
    "frameworks": ["React", "Django"],
    "databases": ["PostgreSQL", "MongoDB"],
    "cloud_providers": ["AWS", "Azure"],
    "tools_and_platforms": ["Docker", "Kubernetes"],
    "methodologies": ["Agile", "DevOps"],
    "soft_skills": ["Leadership", "Communication"],
    "other": ["anything that doesn't fit above"]
}}

Guidelines:
- Only include skills that were in the input list
- Each skill should appear in exactly one category
- Use the most appropriate category for each skill
- If uncertain, put in "other" category

Return ONLY the JSON object, no additional text.
"""
        
        try:
            if self.api_provider == "openai":
                response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are an expert at categorizing technical skills. Return only valid JSON."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1,
                    max_tokens=1000
                )
                content = response.choices[0].message.content
                
            elif self.api_provider == "anthropic":
                response = self.client.messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=1000,
                    temperature=0.1,
                    messages=[{
                        "role": "user", 
                        "content": f"You are an expert at categorizing technical skills. Return only valid JSON.\n\n{prompt}"
                    }]
                )
                content = response.content[0].text
            
            # Parse JSON response
            start = content.find('{')
            end = content.rfind('}') + 1
            json_str = content[start:end]
            
            return json.loads(json_str)
            
        except Exception as e:
            logger.warning(f"Failed to categorize skills with LLM: {e}")
            # Fallback: put all skills in "other"
            return {"other": skills}


def create_jd_parser(api_provider: str = "openai", api_key: str = None) -> JDParser:
    """Factory function to create JD parser"""
    return JDParser(api_provider=api_provider, api_key=api_key)
