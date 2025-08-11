"""
Interview Package Assembler
Creates final interview packages with structured output
"""
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from .models import (
    ParsedJobDescription, Question, InterviewPackage, QuestionType, Difficulty
)
from .generation_engine import InterviewGenerationEngine

logger = logging.getLogger(__name__)


class InterviewPackageAssembler:
    """
    Assembles final interview packages from generated questions
    """
    
    def __init__(self, generation_engine: InterviewGenerationEngine):
        """
        Initialize package assembler
        
        Args:
            generation_engine: InterviewGenerationEngine instance
        """
        self.generation_engine = generation_engine
        logger.info("Initialized InterviewPackageAssembler")
    
    def create_interview_package(self, 
                               parsed_jd: ParsedJobDescription,
                               package_config: Dict[str, Any] = None) -> InterviewPackage:
        """
        Create a complete interview package
        
        Args:
            parsed_jd: Parsed job description
            package_config: Configuration for the interview package
            
        Returns:
            InterviewPackage object
        """
        if package_config is None:
            package_config = self._get_default_config(parsed_jd)
        
        logger.info(f"Creating interview package for: {parsed_jd.job_title}")
        
        # Generate questions using the engine
        questions = self.generation_engine.generate_interview_questions(
            parsed_jd=parsed_jd,
            num_questions=package_config.get('total_questions', 5),
            question_mix=package_config.get('question_mix')
        )
        
        # Create package metadata
        metadata = self._create_package_metadata(parsed_jd, package_config, questions)
        
        # Create the interview package
        package = InterviewPackage(
            job_title=parsed_jd.job_title,
            total_questions=len(questions),
            questions=questions,
            metadata=metadata,
            generated_at=datetime.now().isoformat()
        )
        
        logger.info(f"Created interview package with {len(questions)} questions")
        return package
    
    def create_custom_package(self,
                            parsed_jd: ParsedJobDescription,
                            behavioral_count: int = 1,
                            technical_count: int = 2,
                            coding_count: int = 1,
                            system_design_count: int = 1,
                            difficulty_preference: str = "auto") -> InterviewPackage:
        """
        Create a custom interview package with specific requirements
        
        Args:
            parsed_jd: Parsed job description
            behavioral_count: Number of behavioral questions
            technical_count: Number of technical questions
            coding_count: Number of coding questions
            system_design_count: Number of system design questions
            difficulty_preference: "easy", "medium", "hard", or "auto"
            
        Returns:
            InterviewPackage object
        """
        # Build custom configuration
        question_mix = {}
        
        if behavioral_count > 0:
            question_mix[QuestionType.BEHAVIORAL] = behavioral_count
        if technical_count > 0:
            question_mix[QuestionType.TECHNICAL] = technical_count
        if coding_count > 0:
            question_mix[QuestionType.CODING] = coding_count
        if system_design_count > 0:
            question_mix[QuestionType.SYSTEM_DESIGN] = system_design_count
        
        total_questions = sum(question_mix.values())
        
        package_config = {
            'total_questions': total_questions,
            'question_mix': question_mix,
            'difficulty_preference': difficulty_preference,
            'custom_config': True
        }
        
        return self.create_interview_package(parsed_jd, package_config)
    
    def create_role_specific_package(self, parsed_jd: ParsedJobDescription) -> InterviewPackage:
        """
        Create a role-specific interview package based on job title and requirements
        
        Args:
            parsed_jd: Parsed job description
            
        Returns:
            InterviewPackage object optimized for the specific role
        """
        role_config = self._get_role_specific_config(parsed_jd)
        return self.create_interview_package(parsed_jd, role_config)
    
    def export_package_json(self, package: InterviewPackage) -> str:
        """
        Export interview package as JSON string
        
        Args:
            package: InterviewPackage to export
            
        Returns:
            JSON string representation
        """
        return json.dumps(package.dict(), indent=2, ensure_ascii=False)
    
    def export_package_formatted(self, package: InterviewPackage) -> str:
        """
        Export interview package in a human-readable format
        
        Args:
            package: InterviewPackage to export
            
        Returns:
            Formatted string representation
        """
        output = []
        output.append(f"INTERVIEW PACKAGE: {package.job_title}")
        output.append("=" * 60)
        output.append(f"Generated: {package.generated_at}")
        output.append(f"Total Questions: {package.total_questions}")
        output.append("")
        
        # Group questions by type
        by_type = {}
        for question in package.questions:
            qtype = question.metadata.type
            if qtype not in by_type:
                by_type[qtype] = []
            by_type[qtype].append(question)
        
        # Output questions by type
        for qtype, questions in by_type.items():
            output.append(f"\n{qtype.value.upper()} QUESTIONS ({len(questions)})")
            output.append("-" * 40)
            
            for i, question in enumerate(questions, 1):
                output.append(f"\n{i}. {question.question_text}")
                output.append(f"   Difficulty: {question.metadata.difficulty.value}")
                output.append(f"   Tags: {', '.join(question.metadata.tags)}")
                output.append(f"   Source: {question.source}")
                
                # Add evaluation rubric
                output.append("   Evaluation Rubric:")
                output.append(f"   • Excellent (5/5): {question.metadata.evaluation_rubric.excellent_answer}")
                output.append(f"   • Good (3/5): {question.metadata.evaluation_rubric.good_answer}")
                output.append(f"   • Poor (1/5): {question.metadata.evaluation_rubric.poor_answer}")
        
        return "\n".join(output)
    
    def _get_default_config(self, parsed_jd: ParsedJobDescription) -> Dict[str, Any]:
        """
        Get default package configuration based on job description
        """
        # Base configuration
        config = {
            'total_questions': 5,
            'question_mix': {
                QuestionType.BEHAVIORAL: 1,
                QuestionType.TECHNICAL: 2,
                QuestionType.CODING: 1,
                QuestionType.SYSTEM_DESIGN: 1
            },
            'difficulty_preference': 'auto'
        }
        
        # Adjust based on experience level
        if parsed_jd.experience_level.value in ["Entry-level"]:
            config['question_mix'] = {
                QuestionType.BEHAVIORAL: 1,
                QuestionType.TECHNICAL: 2,
                QuestionType.CODING: 2,
                QuestionType.SYSTEM_DESIGN: 0
            }
        elif parsed_jd.experience_level.value in ["Senior (5+ years)", "Lead/Principal (8+ years)"]:
            config['question_mix'] = {
                QuestionType.BEHAVIORAL: 2,
                QuestionType.TECHNICAL: 1,
                QuestionType.CODING: 1,
                QuestionType.SYSTEM_DESIGN: 2
            }
            config['total_questions'] = 6
        
        return config
    
    def _get_role_specific_config(self, parsed_jd: ParsedJobDescription) -> Dict[str, Any]:
        """
        Get role-specific configuration based on job title and requirements
        """
        job_title_lower = parsed_jd.job_title.lower()
        
        # Frontend Developer
        if any(term in job_title_lower for term in ['frontend', 'front-end', 'ui', 'react', 'angular', 'vue']):
            return {
                'total_questions': 5,
                'question_mix': {
                    QuestionType.BEHAVIORAL: 1,
                    QuestionType.TECHNICAL: 2,
                    QuestionType.CODING: 2,
                    QuestionType.SYSTEM_DESIGN: 0
                },
                'difficulty_preference': 'auto',
                'focus_areas': ['JavaScript', 'CSS', 'React', 'Performance']
            }
        
        # Backend Developer
        elif any(term in job_title_lower for term in ['backend', 'back-end', 'api', 'server']):
            return {
                'total_questions': 6,
                'question_mix': {
                    QuestionType.BEHAVIORAL: 1,
                    QuestionType.TECHNICAL: 2,
                    QuestionType.CODING: 1,
                    QuestionType.SYSTEM_DESIGN: 2
                },
                'difficulty_preference': 'auto',
                'focus_areas': ['APIs', 'Databases', 'Scalability', 'Performance']
            }
        
        # Data Scientist/Engineer
        elif any(term in job_title_lower for term in ['data', 'ml', 'machine learning', 'ai']):
            return {
                'total_questions': 5,
                'question_mix': {
                    QuestionType.BEHAVIORAL: 1,
                    QuestionType.TECHNICAL: 3,
                    QuestionType.CODING: 1,
                    QuestionType.SYSTEM_DESIGN: 0
                },
                'difficulty_preference': 'auto',
                'focus_areas': ['Statistics', 'Machine Learning', 'Python', 'SQL']
            }
        
        # DevOps/SRE
        elif any(term in job_title_lower for term in ['devops', 'sre', 'infrastructure', 'platform']):
            return {
                'total_questions': 6,
                'question_mix': {
                    QuestionType.BEHAVIORAL: 1,
                    QuestionType.TECHNICAL: 2,
                    QuestionType.CODING: 1,
                    QuestionType.SYSTEM_DESIGN: 2
                },
                'difficulty_preference': 'auto',
                'focus_areas': ['AWS', 'Docker', 'Kubernetes', 'Monitoring']
            }
        
        # Product Manager
        elif any(term in job_title_lower for term in ['product', 'pm']):
            return {
                'total_questions': 5,
                'question_mix': {
                    QuestionType.BEHAVIORAL: 3,
                    QuestionType.TECHNICAL: 2,
                    QuestionType.CODING: 0,
                    QuestionType.SYSTEM_DESIGN: 0
                },
                'difficulty_preference': 'auto',
                'focus_areas': ['Product Strategy', 'Analytics', 'User Experience']
            }
        
        # Default configuration
        return self._get_default_config(parsed_jd)
    
    def _create_package_metadata(self, 
                                parsed_jd: ParsedJobDescription,
                                config: Dict[str, Any],
                                questions: List[Question]) -> Dict[str, Any]:
        """
        Create metadata for the interview package
        """
        metadata = {
            'job_description': {
                'title': parsed_jd.job_title,
                'experience_level': parsed_jd.experience_level.value,
                'key_skills': parsed_jd.required_skills[:5],
                'technologies': parsed_jd.tools_and_technologies[:5]
            },
            'package_config': config,
            'question_distribution': {},
            'difficulty_distribution': {},
            'source_distribution': {},
            'total_tags': []
        }
        
        # Calculate distributions
        for question in questions:
            # Question type distribution
            qtype = question.metadata.type.value
            metadata['question_distribution'][qtype] = metadata['question_distribution'].get(qtype, 0) + 1
            
            # Difficulty distribution
            difficulty = question.metadata.difficulty.value
            metadata['difficulty_distribution'][difficulty] = metadata['difficulty_distribution'].get(difficulty, 0) + 1
            
            # Source distribution
            source = question.source
            metadata['source_distribution'][source] = metadata['source_distribution'].get(source, 0) + 1
            
            # Collect all tags
            metadata['total_tags'].extend(question.metadata.tags)
        
        # Remove duplicate tags
        metadata['total_tags'] = list(set(metadata['total_tags']))
        
        return metadata


def create_package_assembler(generation_engine: InterviewGenerationEngine) -> InterviewPackageAssembler:
    """Factory function to create package assembler"""
    return InterviewPackageAssembler(generation_engine)
