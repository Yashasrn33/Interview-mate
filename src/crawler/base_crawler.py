"""
Base crawler class with common functionality for web scraping
"""
import time
import logging
import requests
from typing import List, Dict, Any, Optional
from urllib.robotparser import RobotFileParser
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import random

logger = logging.getLogger(__name__)


class BaseCrawler:
    """
    Base class for web crawlers with respectful crawling practices
    """
    
    def __init__(self, 
                 base_url: str,
                 delay_range: tuple = (1, 3),
                 respect_robots: bool = True,
                 user_agent: str = None):
        """
        Initialize base crawler
        
        Args:
            base_url: Base URL for the website
            delay_range: Range of delays between requests (min, max) in seconds
            respect_robots: Whether to check robots.txt
            user_agent: Custom user agent string
        """
        self.base_url = base_url
        self.delay_range = delay_range
        self.respect_robots = respect_robots
        
        # Set up session with headers
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': user_agent or 'InterviewMate Bot 1.0 (Educational Research)',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Check robots.txt if enabled
        self.robots_parser = None
        if respect_robots:
            self._check_robots_txt()
    
    def _check_robots_txt(self):
        """Check robots.txt for crawling permissions"""
        try:
            robots_url = urljoin(self.base_url, '/robots.txt')
            self.robots_parser = RobotFileParser()
            self.robots_parser.set_url(robots_url)
            self.robots_parser.read()
            logger.info(f"Loaded robots.txt from {robots_url}")
        except Exception as e:
            logger.warning(f"Could not load robots.txt: {e}")
    
    def can_fetch(self, url: str) -> bool:
        """Check if URL can be fetched according to robots.txt"""
        if not self.robots_parser:
            return True
        
        user_agent = self.session.headers.get('User-Agent', '*')
        return self.robots_parser.can_fetch(user_agent, url)
    
    def fetch_page(self, url: str, **kwargs) -> Optional[BeautifulSoup]:
        """
        Fetch a web page with respectful crawling practices
        
        Args:
            url: URL to fetch
            **kwargs: Additional arguments for requests.get()
            
        Returns:
            BeautifulSoup object or None if failed
        """
        # Check robots.txt
        if not self.can_fetch(url):
            logger.warning(f"Robots.txt disallows fetching: {url}")
            return None
        
        # Random delay to be respectful
        delay = random.uniform(*self.delay_range)
        time.sleep(delay)
        
        try:
            logger.debug(f"Fetching: {url}")
            response = self.session.get(url, timeout=30, **kwargs)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            return soup
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch {url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Error parsing {url}: {e}")
            return None
    
    def extract_text(self, element) -> str:
        """Extract clean text from HTML element"""
        if element is None:
            return ""
        
        # Get text and clean it up
        text = element.get_text(strip=True)
        # Remove extra whitespace
        text = ' '.join(text.split())
        return text
    
    def extract_links(self, soup: BeautifulSoup, base_url: str = None) -> List[str]:
        """Extract all links from a page"""
        base_url = base_url or self.base_url
        links = []
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            # Convert relative URLs to absolute
            absolute_url = urljoin(base_url, href)
            links.append(absolute_url)
        
        return links
    
    def is_valid_question(self, text: str) -> bool:
        """
        Basic validation for question text
        
        Args:
            text: Question text to validate
            
        Returns:
            True if text appears to be a valid question
        """
        if not text or len(text.strip()) < 10:
            return False
        
        # Check for question indicators
        text_lower = text.lower().strip()
        
        # Must contain question words or end with question mark
        question_indicators = [
            'what', 'how', 'why', 'when', 'where', 'who', 'which',
            'describe', 'explain', 'discuss', 'tell me', 'walk me through',
            'implement', 'design', 'create', 'build'
        ]
        
        has_question_word = any(word in text_lower for word in question_indicators)
        ends_with_question = text.strip().endswith('?')
        
        return has_question_word or ends_with_question
    
    def extract_questions(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """
        Extract questions from a web page
        This is a base implementation that should be overridden by specific crawlers
        
        Args:
            soup: BeautifulSoup object of the page
            
        Returns:
            List of question dictionaries
        """
        raise NotImplementedError("Subclasses must implement extract_questions method")
    
    def crawl_page(self, url: str) -> List[Dict[str, Any]]:
        """
        Crawl a single page and extract questions
        
        Args:
            url: URL to crawl
            
        Returns:
            List of extracted questions
        """
        soup = self.fetch_page(url)
        if soup is None:
            return []
        
        questions = self.extract_questions(soup)
        logger.info(f"Extracted {len(questions)} questions from {url}")
        
        return questions
    
    def crawl_multiple_pages(self, urls: List[str]) -> List[Dict[str, Any]]:
        """
        Crawl multiple pages and extract questions
        
        Args:
            urls: List of URLs to crawl
            
        Returns:
            List of all extracted questions
        """
        all_questions = []
        
        for i, url in enumerate(urls, 1):
            logger.info(f"Crawling page {i}/{len(urls)}: {url}")
            
            try:
                questions = self.crawl_page(url)
                all_questions.extend(questions)
                
            except Exception as e:
                logger.error(f"Error crawling {url}: {e}")
                continue
        
        logger.info(f"Total questions extracted: {len(all_questions)}")
        return all_questions
