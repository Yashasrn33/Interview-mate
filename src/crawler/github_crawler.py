"""
GitHub crawler for interview questions from repositories
"""
import re
import logging
from typing import List, Dict, Any
from urllib.parse import urljoin
from bs4 import BeautifulSoup

from .base_crawler import BaseCrawler
from ..core.models import QuestionType, Difficulty

logger = logging.getLogger(__name__)


class GitHubCrawler(BaseCrawler):
    """
    Crawler for GitHub repositories containing interview questions
    """
    
    def __init__(self):
        super().__init__(
            base_url="https://github.com",
            delay_range=(2, 4),  # Be extra respectful to GitHub
            user_agent="InterviewMate Research Bot 1.0"
        )
        
        # Common GitHub repositories with interview questions
        self.target_repos = [
            "jwasham/coding-interview-university",
            "kdn251/interviews", 
            "MaximAbramchuck/awesome-interview-questions",
            "yangshun/tech-interview-handbook",
            "donnemartin/system-design-primer"
        ]
    
    def extract_questions(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """
        Extract questions from GitHub repository pages
        
        Args:
            soup: BeautifulSoup object of the page
            
        Returns:
            List of question dictionaries
        """
        questions = []
        
        # Look for README content
        readme_content = soup.find('div', {'class': 'markdown-body'})
        if not readme_content:
            return questions
        
        # Extract questions from headers and list items
        questions.extend(self._extract_from_headers(readme_content))
        questions.extend(self._extract_from_lists(readme_content))
        
        return questions
    
    def _extract_from_headers(self, content) -> List[Dict[str, Any]]:
        """Extract questions from header elements"""
        questions = []
        
        # Look for h1-h6 headers that contain questions
        for header in content.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            text = self.extract_text(header)
            
            if self.is_valid_question(text):
                # Try to determine question type from context
                question_type = self._infer_question_type(text)
                difficulty = self._infer_difficulty(header)
                
                questions.append({
                    'question_text': text,
                    'type': question_type.value,
                    'difficulty': difficulty.value,
                    'tags': self._extract_tags(text),
                    'source': 'GitHub',
                    'context': 'header'
                })
        
        return questions
    
    def _extract_from_lists(self, content) -> List[Dict[str, Any]]:
        """Extract questions from list items"""
        questions = []
        
        # Look for ordered and unordered lists
        for list_elem in content.find_all(['ul', 'ol']):
            for item in list_elem.find_all('li'):
                text = self.extract_text(item)
                
                if self.is_valid_question(text) and len(text) > 20:
                    # Try to determine question type from context
                    question_type = self._infer_question_type(text)
                    difficulty = self._infer_difficulty(item)
                    
                    questions.append({
                        'question_text': text,
                        'type': question_type.value,
                        'difficulty': difficulty.value,
                        'tags': self._extract_tags(text),
                        'source': 'GitHub',
                        'context': 'list_item'
                    })
        
        return questions
    
    def _infer_question_type(self, text: str) -> QuestionType:
        """Infer question type from text content"""
        text_lower = text.lower()
        
        # Coding question indicators
        coding_keywords = [
            'algorithm', 'implement', 'code', 'function', 'method',
            'array', 'string', 'tree', 'graph', 'sort', 'search',
            'leetcode', 'hackerrank', 'complexity'
        ]
        
        # System design indicators
        system_design_keywords = [
            'design', 'architecture', 'scale', 'system', 'database',
            'load balancer', 'cache', 'microservice', 'distributed',
            'availability', 'consistency', 'partition'
        ]
        
        # Behavioral indicators
        behavioral_keywords = [
            'tell me about', 'describe a time', 'experience with',
            'challenge', 'conflict', 'leadership', 'teamwork',
            'feedback', 'failure', 'success'
        ]
        
        if any(keyword in text_lower for keyword in coding_keywords):
            return QuestionType.CODING
        elif any(keyword in text_lower for keyword in system_design_keywords):
            return QuestionType.SYSTEM_DESIGN
        elif any(keyword in text_lower for keyword in behavioral_keywords):
            return QuestionType.BEHAVIORAL
        else:
            return QuestionType.TECHNICAL
    
    def _infer_difficulty(self, element) -> Difficulty:
        """Infer difficulty from element context"""
        # Look for difficulty indicators in text
        text = self.extract_text(element).lower()
        
        hard_indicators = ['hard', 'advanced', 'expert', 'senior', 'complex', 'difficult']
        easy_indicators = ['easy', 'basic', 'simple', 'beginner', 'junior', 'intro']
        
        if any(indicator in text for indicator in hard_indicators):
            return Difficulty.HARD
        elif any(indicator in text for indicator in easy_indicators):
            return Difficulty.EASY
        else:
            return Difficulty.MEDIUM
    
    def _extract_tags(self, text: str) -> List[str]:
        """Extract relevant tags from question text"""
        tags = []
        text_lower = text.lower()
        
        # Technology tags
        tech_keywords = {
            'python': 'Python',
            'java': 'Java',
            'javascript': 'JavaScript',
            'react': 'React',
            'node': 'Node.js',
            'sql': 'SQL',
            'database': 'Database',
            'aws': 'AWS',
            'docker': 'Docker',
            'kubernetes': 'Kubernetes',
            'api': 'API',
            'rest': 'REST',
            'graphql': 'GraphQL',
            'machine learning': 'Machine Learning',
            'ai': 'AI',
            'algorithm': 'Algorithms',
            'data structure': 'Data Structures'
        }
        
        for keyword, tag in tech_keywords.items():
            if keyword in text_lower:
                tags.append(tag)
        
        # Concept tags based on question content
        if 'scale' in text_lower or 'scalability' in text_lower:
            tags.append('Scalability')
        if 'performance' in text_lower:
            tags.append('Performance')
        if 'security' in text_lower:
            tags.append('Security')
        if 'test' in text_lower:
            tags.append('Testing')
        
        return list(set(tags))  # Remove duplicates
    
    def crawl_repository(self, repo_path: str) -> List[Dict[str, Any]]:
        """
        Crawl a specific GitHub repository
        
        Args:
            repo_path: Repository path like "owner/repo"
            
        Returns:
            List of extracted questions
        """
        url = f"https://github.com/{repo_path}"
        return self.crawl_page(url)
    
    def crawl_all_target_repos(self) -> List[Dict[str, Any]]:
        """Crawl all target repositories"""
        all_questions = []
        
        for repo in self.target_repos:
            logger.info(f"Crawling repository: {repo}")
            
            try:
                questions = self.crawl_repository(repo)
                all_questions.extend(questions)
                
                # Also try to crawl README directly
                readme_url = f"https://github.com/{repo}/blob/main/README.md"
                readme_questions = self.crawl_page(readme_url)
                all_questions.extend(readme_questions)
                
            except Exception as e:
                logger.error(f"Error crawling repository {repo}: {e}")
                continue
        
        # Remove duplicates based on question text
        seen_questions = set()
        unique_questions = []
        
        for question in all_questions:
            question_text = question['question_text'].strip().lower()
            if question_text not in seen_questions:
                seen_questions.add(question_text)
                unique_questions.append(question)
        
        logger.info(f"Crawled {len(unique_questions)} unique questions from GitHub")
        return unique_questions


def create_github_crawler() -> GitHubCrawler:
    """Factory function to create GitHub crawler"""
    return GitHubCrawler()
