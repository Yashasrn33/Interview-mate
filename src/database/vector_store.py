"""
Vector Store for semantic search of interview questions
Uses FAISS for local vector database
"""
import pickle
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

from ..core.models import Question, SearchResult

logger = logging.getLogger(__name__)


class VectorStore:
    """
    Vector database for storing and searching interview questions
    """
    
    def __init__(self, 
                 model_name: str = "all-MiniLM-L6-v2",
                 index_path: str = None,
                 questions_path: str = None):
        """
        Initialize vector store
        
        Args:
            model_name: SentenceTransformer model for embeddings
            index_path: Path to save/load FAISS index
            questions_path: Path to save/load questions metadata
        """
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        
        # FAISS index for vector search
        self.index = faiss.IndexFlatIP(self.dimension)  # Inner product for cosine similarity
        
        # Store questions with their metadata
        self.questions: List[Question] = []
        self.question_id_to_idx: Dict[str, int] = {}
        
        # File paths for persistence
        self.index_path = index_path or "data/faiss_index.bin"
        self.questions_path = questions_path or "data/questions.pkl"
        
        logger.info(f"Initialized VectorStore with model: {model_name}")
    
    def add_question(self, question: Question) -> None:
        """
        Add a single question to the vector store
        
        Args:
            question: Question object to add
        """
        # Generate embedding if not provided
        if question.embedding is None:
            embedding = self.model.encode([question.question_text])[0]
            question.embedding = embedding.tolist()
        
        # Normalize embedding for cosine similarity
        embedding_array = np.array([question.embedding], dtype=np.float32)
        faiss.normalize_L2(embedding_array)
        
        # Add to FAISS index
        self.index.add(embedding_array)
        
        # Store question metadata
        question_idx = len(self.questions)
        self.questions.append(question)
        self.question_id_to_idx[question.question_id] = question_idx
        
        logger.debug(f"Added question {question.question_id} to vector store")
    
    def add_questions(self, questions: List[Question]) -> None:
        """
        Add multiple questions to the vector store
        
        Args:
            questions: List of Question objects to add
        """
        logger.info(f"Adding {len(questions)} questions to vector store")
        
        for question in questions:
            self.add_question(question)
    
    def search(self, 
               query: str, 
               k: int = 10, 
               min_score: float = 0.3) -> List[SearchResult]:
        """
        Search for similar questions using semantic similarity
        
        Args:
            query: Search query text
            k: Number of results to return
            min_score: Minimum similarity score threshold
            
        Returns:
            List of SearchResult objects
        """
        if self.index.ntotal == 0:
            logger.warning("Vector store is empty")
            return []
        
        # Generate query embedding
        query_embedding = self.model.encode([query])[0]
        query_array = np.array([query_embedding], dtype=np.float32)
        faiss.normalize_L2(query_array)
        
        # Search FAISS index
        scores, indices = self.index.search(query_array, k)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:  # FAISS returns -1 for empty slots
                continue
                
            if score < min_score:
                continue
            
            question = self.questions[idx]
            result = SearchResult(
                question=question,
                relevance_score=float(score),
                match_reason=f"Semantic similarity: {score:.3f}"
            )
            results.append(result)
        
        logger.info(f"Found {len(results)} relevant questions for query: '{query[:50]}...'")
        return results
    
    def search_by_tags(self, 
                      tags: List[str], 
                      k: int = 50) -> List[SearchResult]:
        """
        Search questions by metadata tags
        
        Args:
            tags: List of tags to search for
            k: Maximum number of results
            
        Returns:
            List of SearchResult objects
        """
        results = []
        tags_lower = [tag.lower() for tag in tags]
        
        for question in self.questions:
            question_tags = [tag.lower() for tag in question.metadata.tags]
            
            # Calculate tag overlap score
            matches = len(set(tags_lower) & set(question_tags))
            if matches > 0:
                score = matches / len(tags_lower)
                result = SearchResult(
                    question=question,
                    relevance_score=score,
                    match_reason=f"Tag matches: {matches}/{len(tags_lower)}"
                )
                results.append(result)
        
        # Sort by relevance score
        results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        logger.info(f"Found {len(results)} questions matching tags: {tags}")
        return results[:k]
    
    def hybrid_search(self, 
                     query: str, 
                     tags: List[str] = None,
                     k: int = 10,
                     semantic_weight: float = 0.7,
                     tag_weight: float = 0.3) -> List[SearchResult]:
        """
        Hybrid search combining semantic similarity and tag matching
        
        Args:
            query: Search query text
            tags: Optional list of tags to boost
            k: Number of results to return
            semantic_weight: Weight for semantic similarity score
            tag_weight: Weight for tag matching score
            
        Returns:
            List of SearchResult objects
        """
        # Get semantic search results
        semantic_results = self.search(query, k=k*2, min_score=0.1)
        
        # Get tag-based results if tags provided
        tag_results = []
        if tags:
            tag_results = self.search_by_tags(tags, k=k*2)
        
        # Combine and re-score results
        combined_scores = {}
        
        # Add semantic scores
        for result in semantic_results:
            qid = result.question.question_id
            combined_scores[qid] = {
                'question': result.question,
                'semantic_score': result.relevance_score,
                'tag_score': 0.0
            }
        
        # Add tag scores
        for result in tag_results:
            qid = result.question.question_id
            if qid in combined_scores:
                combined_scores[qid]['tag_score'] = result.relevance_score
            else:
                combined_scores[qid] = {
                    'question': result.question,
                    'semantic_score': 0.0,
                    'tag_score': result.relevance_score
                }
        
        # Calculate final scores and create results
        final_results = []
        for qid, scores in combined_scores.items():
            final_score = (
                semantic_weight * scores['semantic_score'] + 
                tag_weight * scores['tag_score']
            )
            
            result = SearchResult(
                question=scores['question'],
                relevance_score=final_score,
                match_reason=f"Hybrid: semantic={scores['semantic_score']:.3f}, tags={scores['tag_score']:.3f}"
            )
            final_results.append(result)
        
        # Sort by final score
        final_results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        logger.info(f"Hybrid search returned {len(final_results[:k])} results")
        return final_results[:k]
    
    def get_question_by_id(self, question_id: str) -> Optional[Question]:
        """Get question by ID"""
        idx = self.question_id_to_idx.get(question_id)
        if idx is not None:
            return self.questions[idx]
        return None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get vector store statistics"""
        stats = {
            'total_questions': len(self.questions),
            'index_size': self.index.ntotal,
            'dimension': self.dimension,
            'model_name': self.model._modules['0'].auto_model.name_or_path
        }
        
        if self.questions:
            # Question type distribution
            types = [q.metadata.type for q in self.questions]
            type_counts = {t: types.count(t) for t in set(types)}
            stats['question_types'] = type_counts
            
            # Difficulty distribution
            difficulties = [q.metadata.difficulty for q in self.questions]
            difficulty_counts = {d: difficulties.count(d) for d in set(difficulties)}
            stats['difficulty_distribution'] = difficulty_counts
        
        return stats
    
    def save(self) -> None:
        """Save vector store to disk"""
        try:
            # Save FAISS index
            faiss.write_index(self.index, self.index_path)
            
            # Save questions metadata
            with open(self.questions_path, 'wb') as f:
                pickle.dump({
                    'questions': self.questions,
                    'question_id_to_idx': self.question_id_to_idx
                }, f)
            
            logger.info(f"Saved vector store with {len(self.questions)} questions")
            
        except Exception as e:
            logger.error(f"Failed to save vector store: {e}")
            raise
    
    def load(self) -> None:
        """Load vector store from disk"""
        try:
            # Load FAISS index
            self.index = faiss.read_index(self.index_path)
            
            # Load questions metadata
            with open(self.questions_path, 'rb') as f:
                data = pickle.load(f)
                self.questions = data['questions']
                self.question_id_to_idx = data['question_id_to_idx']
            
            logger.info(f"Loaded vector store with {len(self.questions)} questions")
            
        except FileNotFoundError:
            logger.warning("Vector store files not found, starting with empty store")
        except Exception as e:
            logger.error(f"Failed to load vector store: {e}")
            raise


def create_vector_store(model_name: str = "all-MiniLM-L6-v2") -> VectorStore:
    """Factory function to create vector store"""
    return VectorStore(model_name=model_name)
