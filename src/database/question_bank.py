"""
Question Bank - Central repository for interview questions
Combines traditional database with vector search capabilities
"""
import uuid
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
from pathlib import Path

from ..core.models import Question, QuestionType, Difficulty, QuestionMetadata, EvaluationRubric
from .vector_store import VectorStore

logger = logging.getLogger(__name__)


class QuestionBank:
    """
    Central repository for interview questions with search capabilities
    """
    
    def __init__(self, data_dir: str = "data"):
        """
        Initialize Question Bank
        
        Args:
            data_dir: Directory to store data files
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Initialize vector store for semantic search
        self.vector_store = VectorStore(
            index_path=str(self.data_dir / "faiss_index.bin"),
            questions_path=str(self.data_dir / "questions.pkl")
        )
        
        # Load existing data
        self._load_data()
        
        logger.info(f"Initialized QuestionBank with {len(self.vector_store.questions)} questions")
    
    def add_question(self, 
                    question_text: str,
                    question_type: QuestionType,
                    difficulty: Difficulty,
                    tags: List[str],
                    source: str = "Manual",
                    evaluation_rubric: EvaluationRubric = None) -> Question:
        """
        Add a new question to the bank
        
        Args:
            question_text: The question text
            question_type: Type of question (Technical, Behavioral, etc.)
            difficulty: Difficulty level
            tags: List of relevant tags
            source: Source of the question
            evaluation_rubric: Optional evaluation criteria
            
        Returns:
            Created Question object
        """
        # Generate unique ID
        question_id = f"qid_{uuid.uuid4().hex[:8]}"
        
        # Create default rubric if not provided
        if evaluation_rubric is None:
            evaluation_rubric = self._create_default_rubric(question_type, difficulty)
        
        # Create question metadata
        metadata = QuestionMetadata(
            type=question_type,
            difficulty=difficulty,
            tags=tags,
            evaluation_rubric=evaluation_rubric
        )
        
        # Create question object
        question = Question(
            question_id=question_id,
            question_text=question_text,
            source=source,
            metadata=metadata
        )
        
        # Add to vector store
        self.vector_store.add_question(question)
        
        logger.info(f"Added question {question_id}: {question_text[:50]}...")
        return question
    
    def add_questions_batch(self, questions_data: List[Dict[str, Any]]) -> List[Question]:
        """
        Add multiple questions in batch
        
        Args:
            questions_data: List of question data dictionaries
            
        Returns:
            List of created Question objects
        """
        questions = []
        
        for data in questions_data:
            try:
                # Create evaluation rubric
                rubric_data = data.get('evaluation_rubric', {})
                evaluation_rubric = EvaluationRubric(
                    excellent_answer=rubric_data.get('excellent_answer', "Comprehensive and accurate answer"),
                    good_answer=rubric_data.get('good_answer', "Basic understanding demonstrated"),
                    poor_answer=rubric_data.get('poor_answer', "Inadequate or incorrect answer")
                )
                
                question = self.add_question(
                    question_text=data['question_text'],
                    question_type=QuestionType(data['type']),
                    difficulty=Difficulty(data['difficulty']),
                    tags=data.get('tags', []),
                    source=data.get('source', 'Batch Import'),
                    evaluation_rubric=evaluation_rubric
                )
                questions.append(question)
                
            except Exception as e:
                logger.warning(f"Failed to add question: {data.get('question_text', 'Unknown')[:50]}... Error: {e}")
                continue
        
        logger.info(f"Successfully added {len(questions)} questions in batch")
        return questions
    
    def search_questions(self, 
                        query: str = None,
                        tags: List[str] = None,
                        question_type: QuestionType = None,
                        difficulty: Difficulty = None,
                        k: int = 10) -> List[Question]:
        """
        Search questions with various filters
        
        Args:
            query: Text query for semantic search
            tags: Filter by tags
            question_type: Filter by question type
            difficulty: Filter by difficulty
            k: Maximum number of results
            
        Returns:
            List of matching questions
        """
        results = []
        
        if query:
            # Use hybrid search if both query and tags provided
            if tags:
                search_results = self.vector_store.hybrid_search(query, tags, k=k*2)
            else:
                search_results = self.vector_store.search(query, k=k*2)
            
            results = [result.question for result in search_results]
        
        elif tags:
            # Tag-based search only
            search_results = self.vector_store.search_by_tags(tags, k=k*2)
            results = [result.question for result in search_results]
        
        else:
            # No search criteria, return all questions
            results = self.vector_store.questions[:]
        
        # Apply additional filters
        if question_type:
            results = [q for q in results if q.metadata.type == question_type]
        
        if difficulty:
            results = [q for q in results if q.metadata.difficulty == difficulty]
        
        return results[:k]
    
    def get_questions_by_type(self, question_type: QuestionType) -> List[Question]:
        """Get all questions of a specific type"""
        return [q for q in self.vector_store.questions if q.metadata.type == question_type]
    
    def get_questions_by_difficulty(self, difficulty: Difficulty) -> List[Question]:
        """Get all questions of a specific difficulty"""
        return [q for q in self.vector_store.questions if q.metadata.difficulty == difficulty]
    
    def get_random_questions(self, 
                           count: int = 5,
                           question_type: QuestionType = None,
                           difficulty: Difficulty = None) -> List[Question]:
        """Get random questions with optional filters"""
        import random
        
        questions = self.vector_store.questions[:]
        
        # Apply filters
        if question_type:
            questions = [q for q in questions if q.metadata.type == question_type]
        
        if difficulty:
            questions = [q for q in questions if q.metadata.difficulty == difficulty]
        
        # Return random sample
        return random.sample(questions, min(count, len(questions)))
    
    def get_stats(self) -> Dict[str, Any]:
        """Get question bank statistics"""
        return self.vector_store.get_stats()
    
    def save(self):
        """Save question bank to disk"""
        self.vector_store.save()
    
    def _load_data(self):
        """Load existing question data"""
        try:
            self.vector_store.load()
        except Exception as e:
            logger.warning(f"Could not load existing data: {e}")
    
    def _create_default_rubric(self, 
                              question_type: QuestionType, 
                              difficulty: Difficulty) -> EvaluationRubric:
        """Create a default evaluation rubric"""
        
        if question_type == QuestionType.BEHAVIORAL:
            return EvaluationRubric(
                excellent_answer="Provides specific examples using STAR method, demonstrates self-awareness and learning",
                good_answer="Gives concrete example with clear situation and outcome",
                poor_answer="Vague response without specific examples or relevance"
            )
        
        elif question_type == QuestionType.TECHNICAL:
            if difficulty == Difficulty.HARD:
                return EvaluationRubric(
                    excellent_answer="Demonstrates deep understanding, discusses trade-offs, mentions edge cases",
                    good_answer="Shows solid understanding of core concepts",
                    poor_answer="Basic or incorrect understanding of the topic"
                )
            else:
                return EvaluationRubric(
                    excellent_answer="Clear explanation with examples and practical applications",
                    good_answer="Correct answer with basic explanation",
                    poor_answer="Incorrect or incomplete answer"
                )
        
        elif question_type == QuestionType.CODING:
            return EvaluationRubric(
                excellent_answer="Optimal solution with clean code, handles edge cases, explains time/space complexity",
                good_answer="Working solution with reasonable approach",
                poor_answer="Non-working solution or significant logical errors"
            )
        
        elif question_type == QuestionType.SYSTEM_DESIGN:
            return EvaluationRubric(
                excellent_answer="Comprehensive design covering scalability, reliability, and trade-offs",
                good_answer="Basic system design with key components identified",
                poor_answer="Incomplete design missing critical components"
            )
        
        # Default fallback
        return EvaluationRubric(
            excellent_answer="Exceptional answer demonstrating expertise",
            good_answer="Solid answer showing competence",
            poor_answer="Inadequate answer showing lack of understanding"
        )


def create_question_bank(data_dir: str = "data") -> QuestionBank:
    """Factory function to create question bank"""
    return QuestionBank(data_dir=data_dir)
