"""
Interview Generation Engine
Combines retrieval and generation to create tailored interview questions
"""
import json
import logging
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
import openai
from anthropic import Anthropic

from .models import (
    ParsedJobDescription, Question, SearchResult, QuestionType, 
    Difficulty, QuestionMetadata, EvaluationRubric
)
from ..database.question_bank import QuestionBank

logger = logging.getLogger(__name__)


class InterviewGenerationEngine:
    """
    Engine that generates tailored interview questions based on job descriptions
    """
    
    def __init__(self, 
                 question_bank: QuestionBank,
                 api_provider: str = "openai",
                 api_key: str = None):
        """
        Initialize the generation engine
        
        Args:
            question_bank: QuestionBank instance for retrieval
            api_provider: LLM provider ('openai' or 'anthropic')
            api_key: API key for the LLM provider
        """
        self.question_bank = question_bank
        self.api_provider = api_provider.lower()
        
        # Initialize LLM client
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
        
        logger.info(f"Initialized InterviewGenerationEngine with {self.api_provider}")
    
    def generate_interview_questions(self, 
                                   parsed_jd: ParsedJobDescription,
                                   num_questions: int = 5,
                                   question_mix: Dict[QuestionType, int] = None) -> List[Question]:
        """
        Generate a set of interview questions tailored to the job description
        
        Args:
            parsed_jd: Parsed job description
            num_questions: Total number of questions to generate
            question_mix: Desired distribution of question types
            
        Returns:
            List of selected/generated questions
        """
        if question_mix is None:
            # Default question mix
            question_mix = {
                QuestionType.BEHAVIORAL: 1,
                QuestionType.TECHNICAL: 2,
                QuestionType.CODING: 1,
                QuestionType.SYSTEM_DESIGN: 1
            }
        
        logger.info(f"Generating {num_questions} questions for role: {parsed_jd.job_title}")
        
        all_candidates = []
        
        # Step 1: Retrieve relevant questions from the bank
        retrieved_questions = self._retrieve_relevant_questions(parsed_jd)
        all_candidates.extend(retrieved_questions)
        
        # Step 2: Generate new questions to fill gaps
        generated_questions = self._generate_new_questions(parsed_jd, question_mix)
        all_candidates.extend(generated_questions)
        
        # Step 3: Select best questions based on criteria
        selected_questions = self._select_best_questions(
            all_candidates, 
            num_questions, 
            question_mix,
            parsed_jd
        )
        
        logger.info(f"Selected {len(selected_questions)} questions")
        return selected_questions
    
    def _retrieve_relevant_questions(self, parsed_jd: ParsedJobDescription) -> List[Question]:
        """
        Retrieve relevant questions from the question bank
        """
        logger.info("Retrieving relevant questions from question bank")
        
        # Create search queries
        search_queries = [
            f"{parsed_jd.job_title} interview questions",
            f"Interview questions for {' '.join(parsed_jd.required_skills[:3])}",
            f"{parsed_jd.experience_level.value} level interview questions"
        ]
        
        # Collect all relevant tags
        all_tags = (
            parsed_jd.required_skills + 
            parsed_jd.preferred_skills + 
            parsed_jd.tools_and_technologies +
            self._flatten_skill_graph(parsed_jd.skill_graph)
        )
        
        retrieved_questions = []
        
        # Search with different strategies
        for query in search_queries:
            try:
                questions = self.question_bank.search_questions(
                    query=query,
                    tags=all_tags[:10],  # Limit tags to avoid too broad search
                    k=15
                )
                retrieved_questions.extend(questions)
            except Exception as e:
                logger.warning(f"Search failed for query '{query}': {e}")
        
        # Also do tag-only search
        try:
            tag_questions = self.question_bank.search_questions(
                tags=all_tags[:10],
                k=20
            )
            retrieved_questions.extend(tag_questions)
        except Exception as e:
            logger.warning(f"Tag-based search failed: {e}")
        
        # Remove duplicates
        unique_questions = []
        seen_ids = set()
        
        for question in retrieved_questions:
            if question.question_id not in seen_ids:
                seen_ids.add(question.question_id)
                unique_questions.append(question)
        
        logger.info(f"Retrieved {len(unique_questions)} unique questions")
        return unique_questions
    
    def _generate_new_questions(self, 
                               parsed_jd: ParsedJobDescription,
                               question_mix: Dict[QuestionType, int]) -> List[Question]:
        """
        Generate new questions using LLM
        """
        logger.info("Generating new questions using LLM")
        generated_questions = []
        
        for question_type, count in question_mix.items():
            for i in range(count):
                try:
                    question = self._generate_single_question(parsed_jd, question_type)
                    if question:
                        generated_questions.append(question)
                except Exception as e:
                    logger.warning(f"Failed to generate {question_type.value} question: {e}")
        
        logger.info(f"Generated {len(generated_questions)} new questions")
        return generated_questions
    
    def _generate_single_question(self, 
                                 parsed_jd: ParsedJobDescription,
                                 question_type: QuestionType) -> Optional[Question]:
        """
        Generate a single question of specified type
        """
        # Determine difficulty based on experience level
        difficulty = self._map_experience_to_difficulty(parsed_jd.experience_level)
        
        # Create generation prompt
        prompt = self._build_generation_prompt(parsed_jd, question_type, difficulty)
        
        try:
            # Call LLM
            if self.api_provider == "openai":
                response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are an expert technical interviewer. Generate high-quality interview questions with evaluation rubrics."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=1500
                )
                content = response.choices[0].message.content
                
            elif self.api_provider == "anthropic":
                response = self.client.messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=1500,
                    temperature=0.7,
                    messages=[{
                        "role": "user", 
                        "content": f"You are an expert technical interviewer. Generate high-quality interview questions with evaluation rubrics.\n\n{prompt}"
                    }]
                )
                content = response.content[0].text
            
            # Parse response and create question
            question_data = self._parse_generated_question(content)
            if question_data:
                return self._create_question_from_data(question_data, question_type, difficulty)
            
        except Exception as e:
            logger.error(f"Failed to generate question: {e}")
        
        return None
    
    def _build_generation_prompt(self, 
                                parsed_jd: ParsedJobDescription,
                                question_type: QuestionType,
                                difficulty: Difficulty) -> str:
        """
        Build prompt for question generation
        """
        context = f"""
Job Title: {parsed_jd.job_title}
Experience Level: {parsed_jd.experience_level.value}
Key Skills: {', '.join(parsed_jd.required_skills[:5])}
Technologies: {', '.join(parsed_jd.tools_and_technologies[:5])}
Key Responsibilities: {'; '.join(parsed_jd.responsibilities[:3])}
"""
        
        if question_type == QuestionType.BEHAVIORAL:
            prompt = f"""
Based on the following job description, generate a behavioral interview question.

{context}

Generate a {difficulty.value} behavioral question that assesses leadership, teamwork, problem-solving, or communication skills relevant to this role.

Return ONLY a JSON object with this structure:
{{
    "question_text": "Tell me about a time when...",
    "tags": ["Leadership", "Problem Solving"],
    "evaluation_rubric": {{
        "excellent_answer": "Provides specific example using STAR method...",
        "good_answer": "Gives concrete example...",
        "poor_answer": "Vague response..."
    }}
}}
"""
        
        elif question_type == QuestionType.TECHNICAL:
            prompt = f"""
Based on the following job description, generate a technical interview question.

{context}

Generate a {difficulty.value} technical question that tests knowledge of the required skills or technologies. Focus on practical application and understanding.

Return ONLY a JSON object with this structure:
{{
    "question_text": "Explain how you would...",
    "tags": ["Technology1", "Concept1"],
    "evaluation_rubric": {{
        "excellent_answer": "Demonstrates deep understanding...",
        "good_answer": "Shows solid understanding...",
        "poor_answer": "Basic or incorrect understanding..."
    }}
}}
"""
        
        elif question_type == QuestionType.CODING:
            prompt = f"""
Based on the following job description, generate a coding interview question.

{context}

Generate a {difficulty.value} coding question that tests algorithmic thinking and programming skills relevant to this role.

Return ONLY a JSON object with this structure:
{{
    "question_text": "Write a function that...",
    "tags": ["Algorithms", "Programming"],
    "evaluation_rubric": {{
        "excellent_answer": "Optimal solution with clean code...",
        "good_answer": "Working solution...",
        "poor_answer": "Non-working solution..."
    }}
}}
"""
        
        elif question_type == QuestionType.SYSTEM_DESIGN:
            prompt = f"""
Based on the following job description, generate a system design interview question.

{context}

Generate a {difficulty.value} system design question that tests architectural thinking and scalability understanding.

Return ONLY a JSON object with this structure:
{{
    "question_text": "Design a system that...",
    "tags": ["System Design", "Architecture"],
    "evaluation_rubric": {{
        "excellent_answer": "Comprehensive design covering scalability...",
        "good_answer": "Basic system design...",
        "poor_answer": "Incomplete design..."
    }}
}}
"""
        
        return prompt
    
    def _parse_generated_question(self, content: str) -> Optional[Dict[str, Any]]:
        """
        Parse LLM response into question data
        """
        try:
            # Extract JSON from response
            start = content.find('{')
            end = content.rfind('}') + 1
            json_str = content[start:end]
            
            return json.loads(json_str)
        
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse generated question JSON: {e}")
            logger.error(f"Content: {content}")
            return None
    
    def _create_question_from_data(self, 
                                  data: Dict[str, Any],
                                  question_type: QuestionType,
                                  difficulty: Difficulty) -> Question:
        """
        Create Question object from parsed data
        """
        # Create evaluation rubric
        rubric_data = data.get('evaluation_rubric', {})
        evaluation_rubric = EvaluationRubric(
            excellent_answer=rubric_data.get('excellent_answer', ''),
            good_answer=rubric_data.get('good_answer', ''),
            poor_answer=rubric_data.get('poor_answer', '')
        )
        
        # Create metadata
        metadata = QuestionMetadata(
            type=question_type,
            difficulty=difficulty,
            tags=data.get('tags', []),
            evaluation_rubric=evaluation_rubric
        )
        
        # Create question
        question = Question(
            question_id=f"gen_{uuid.uuid4().hex[:8]}",
            question_text=data['question_text'],
            source='Generated',
            metadata=metadata
        )
        
        return question
    
    def _select_best_questions(self, 
                              candidates: List[Question],
                              num_questions: int,
                              question_mix: Dict[QuestionType, int],
                              parsed_jd: ParsedJobDescription) -> List[Question]:
        """
        Select the best questions from candidates
        """
        selected = []
        
        # Group candidates by type
        by_type = {}
        for question in candidates:
            qtype = question.metadata.type
            if qtype not in by_type:
                by_type[qtype] = []
            by_type[qtype].append(question)
        
        # Select questions for each type
        for question_type, desired_count in question_mix.items():
            type_candidates = by_type.get(question_type, [])
            
            if not type_candidates:
                logger.warning(f"No {question_type.value} questions available")
                continue
            
            # Score and sort candidates
            scored_candidates = []
            for question in type_candidates:
                score = self._score_question_relevance(question, parsed_jd)
                scored_candidates.append((score, question))
            
            scored_candidates.sort(reverse=True, key=lambda x: x[0])
            
            # Select top questions
            count = min(desired_count, len(scored_candidates))
            for i in range(count):
                selected.append(scored_candidates[i][1])
        
        return selected[:num_questions]
    
    def _score_question_relevance(self, 
                                 question: Question,
                                 parsed_jd: ParsedJobDescription) -> float:
        """
        Score question relevance to the job description
        """
        score = 0.0
        
        # Skill matching
        jd_skills = set(skill.lower() for skill in 
                       parsed_jd.required_skills + parsed_jd.preferred_skills)
        question_tags = set(tag.lower() for tag in question.metadata.tags)
        
        skill_overlap = len(jd_skills & question_tags)
        if jd_skills:
            skill_score = skill_overlap / len(jd_skills)
            score += skill_score * 0.5
        
        # Technology matching
        jd_tech = set(tech.lower() for tech in parsed_jd.tools_and_technologies)
        tech_overlap = len(jd_tech & question_tags)
        if jd_tech:
            tech_score = tech_overlap / len(jd_tech)
            score += tech_score * 0.3
        
        # Experience level matching
        if self._difficulty_matches_experience(question.metadata.difficulty, parsed_jd.experience_level):
            score += 0.2
        
        return score
    
    def _map_experience_to_difficulty(self, experience_level) -> Difficulty:
        """Map experience level to question difficulty"""
        mapping = {
            "Entry-level": Difficulty.EASY,
            "Mid-level (3-5 years)": Difficulty.MEDIUM,
            "Senior (5+ years)": Difficulty.HARD,
            "Lead/Principal (8+ years)": Difficulty.HARD,
            "Executive/Director (10+ years)": Difficulty.HARD
        }
        return mapping.get(experience_level.value, Difficulty.MEDIUM)
    
    def _difficulty_matches_experience(self, difficulty: Difficulty, experience_level) -> bool:
        """Check if difficulty matches experience level"""
        expected_difficulty = self._map_experience_to_difficulty(experience_level)
        return difficulty == expected_difficulty
    
    def _flatten_skill_graph(self, skill_graph) -> List[str]:
        """Flatten skill graph into a list of skills"""
        all_skills = []
        for category, skills in skill_graph.dict().items():
            if isinstance(skills, list):
                all_skills.extend(skills)
        return all_skills


def create_generation_engine(question_bank: QuestionBank, 
                           api_provider: str = "openai",
                           api_key: str = None) -> InterviewGenerationEngine:
    """Factory function to create generation engine"""
    return InterviewGenerationEngine(
        question_bank=question_bank,
        api_provider=api_provider,
        api_key=api_key
    )
