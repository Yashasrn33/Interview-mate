"""
Streamlit UI for Interview Generation Engine
"""
import streamlit as st
import json
import os
import logging
from typing import Dict, Any, List
from pathlib import Path
import sys
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.core.jd_parser import create_jd_parser
from src.core.models import QuestionType, ExperienceLevel
from src.database.question_bank import create_question_bank
from src.core.generation_engine import create_generation_engine
from src.core.package_assembler import create_package_assembler
from src.crawler.github_crawler import create_github_crawler

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page config
st.set_page_config(
    page_title="InterviewMate - AI Interview Generation",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #424242;
        margin-bottom: 1rem;
    }
    .question-card {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #1E88E5;
        margin: 1rem 0;
    }
    .evaluation-rubric {
        background-color: #e3f2fd;
        padding: 1rem;
        border-radius: 8px;
        margin-top: 1rem;
    }
    .success-box {
        background-color: #e8f5e8;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #4caf50;
    }
    .warning-box {
        background-color: #fff3e0;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #ff9800;
    }
</style>
""", unsafe_allow_html=True)


class InterviewMateApp:
    """Main Streamlit application class"""
    
    def __init__(self):
        """Initialize the application"""
        self.setup_session_state()
        self.initialize_components()
    
    def setup_session_state(self):
        """Initialize session state variables"""
        if 'initialized' not in st.session_state:
            st.session_state.initialized = False
            st.session_state.question_bank = None
            st.session_state.generation_engine = None
            st.session_state.package_assembler = None
            st.session_state.current_package = None
            st.session_state.mock_interview_mode = False
            st.session_state.current_question_idx = 0
    
    def initialize_components(self):
        """Initialize core components"""
        api_key = self.get_api_key()
        demo_mode = st.session_state.get('demo_mode', False)
        
        # Always initialize question bank (doesn't need API key)
        if 'question_bank' not in st.session_state or st.session_state.question_bank is None:
            st.session_state.question_bank = create_question_bank()
            self.load_sample_questions()
        
        # Initialize components if we have API key OR demo mode is enabled
        if (api_key or demo_mode) and not st.session_state.initialized:
            try:
                with st.spinner("Initializing InterviewMate..."):
                    if demo_mode:
                        # Demo mode - create mock components
                        st.session_state.generation_engine = "demo_mode"
                        st.session_state.package_assembler = "demo_mode"
                        st.session_state.initialized = True
                        st.success("✅ InterviewMate initialized in demo mode!")
                    else:
                        # Real mode with API key
                        st.session_state.generation_engine = create_generation_engine(
                            st.session_state.question_bank,
                            api_provider="openai",
                            api_key=api_key
                        )
                        st.session_state.package_assembler = create_package_assembler(
                            st.session_state.generation_engine
                        )
                        st.session_state.initialized = True
                        st.success("✅ InterviewMate initialized successfully!")
                    
            except Exception as e:
                st.error(f"Failed to initialize: {str(e)}")
                logger.error(f"Initialization error: {e}")
                st.session_state.initialized = False
        
        elif not api_key and not demo_mode:
            st.session_state.initialized = False
    
    def get_api_key(self) -> str:
        """Get API key from various sources"""
        # Try environment variable first
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            return api_key
        
        # Try session state
        return st.session_state.get('api_key', '')
    
    def load_sample_questions(self):
        """Load sample questions into the question bank"""
        if st.session_state.question_bank.get_stats()['total_questions'] == 0:
            sample_questions = self.get_sample_questions()
            st.session_state.question_bank.add_questions_batch(sample_questions)
            st.session_state.question_bank.save()
    
    def get_sample_questions(self) -> List[Dict[str, Any]]:
        """Get sample questions for demonstration"""
        return [
            {
                'question_text': 'Tell me about a challenging project you worked on and how you overcame obstacles.',
                'type': 'Behavioral',
                'difficulty': 'Medium',
                'tags': ['Leadership', 'Problem Solving'],
                'source': 'Sample',
                'evaluation_rubric': {
                    'excellent_answer': 'Provides specific example using STAR method, demonstrates growth and learning',
                    'good_answer': 'Gives concrete example with clear challenges and solutions',
                    'poor_answer': 'Vague response without specific examples'
                }
            },
            {
                'question_text': 'Explain the difference between SQL and NoSQL databases. When would you use each?',
                'type': 'Technical',
                'difficulty': 'Medium',
                'tags': ['Database', 'SQL', 'NoSQL'],
                'source': 'Sample',
                'evaluation_rubric': {
                    'excellent_answer': 'Clearly explains differences, provides use cases, discusses trade-offs',
                    'good_answer': 'Explains basic differences and provides some use cases',
                    'poor_answer': 'Vague or incorrect explanation'
                }
            },
            {
                'question_text': 'Write a function to find the longest substring without repeating characters.',
                'type': 'Coding',
                'difficulty': 'Medium',
                'tags': ['Algorithms', 'String Processing', 'Sliding Window'],
                'source': 'Sample',
                'evaluation_rubric': {
                    'excellent_answer': 'Optimal sliding window solution with clear explanation',
                    'good_answer': 'Working solution with reasonable approach',
                    'poor_answer': 'Non-working or inefficient solution'
                }
            },
            {
                'question_text': 'Design a URL shortener service like bit.ly. Consider scalability and reliability.',
                'type': 'System Design',
                'difficulty': 'Hard',
                'tags': ['System Design', 'Scalability', 'URL Shortener'],
                'source': 'Sample',
                'evaluation_rubric': {
                    'excellent_answer': 'Comprehensive design covering database, caching, load balancing',
                    'good_answer': 'Basic design with key components identified',
                    'poor_answer': 'Incomplete design missing critical components'
                }
            }
        ]
    
    def render_sidebar(self):
        """Render sidebar with configuration options"""
        st.sidebar.title("⚙️ Configuration")
        
        # API Key configuration
        with st.sidebar.expander("🔑 API Configuration", expanded=True):
            # Demo mode toggle
            demo_mode = st.checkbox("🎬 Demo Mode (No API Key Required)", help="Enable demo mode for testing without API key")
            if demo_mode:
                st.session_state.demo_mode = True
                st.success("✅ Demo mode enabled - using mock responses")
            else:
                st.session_state.demo_mode = False
                
                api_key = st.text_input(
                    "OpenAI API Key",
                    type="password",
                    value=st.session_state.get('api_key', ''),
                    help="Enter your OpenAI API key"
                )
                if api_key:
                    st.session_state.api_key = api_key
                
                # Show current status
                current_api_key = self.get_api_key()
                if current_api_key:
                    st.success("✅ API key configured")
                    if not st.session_state.initialized:
                        if st.button("🔄 Initialize AI Features", key="sidebar_init_button"):
                            st.rerun()
                else:
                    st.warning("⚠️ No API key found")
                    st.info("Set OPENAI_API_KEY environment variable or enter above")
        
        # Question Bank Stats
        if st.session_state.initialized:
            with st.sidebar.expander("📊 Question Bank Stats"):
                stats = st.session_state.question_bank.get_stats()
                st.metric("Total Questions", stats['total_questions'])
                
                if 'question_types' in stats:
                    st.write("**Question Types:**")
                    for qtype, count in stats['question_types'].items():
                        st.write(f"• {qtype}: {count}")
        
        # Data Management
        with st.sidebar.expander("📥 Data Management"):
            if st.button("🕷️ Crawl GitHub Questions"):
                self.crawl_github_questions()
            
            if st.button("💾 Save Question Bank"):
                if st.session_state.question_bank:
                    st.session_state.question_bank.save()
                    st.success("Question bank saved!")
    
    def crawl_github_questions(self):
        """Crawl GitHub for interview questions"""
        try:
            with st.spinner("Crawling GitHub repositories..."):
                crawler = create_github_crawler()
                questions = crawler.crawl_all_target_repos()
                
                if questions:
                    added = st.session_state.question_bank.add_questions_batch(questions)
                    st.success(f"Added {len(added)} new questions!")
                    st.session_state.question_bank.save()
                else:
                    st.warning("No questions found during crawling")
                    
        except Exception as e:
            st.error(f"Crawling failed: {str(e)}")
    
    def render_main_app(self):
        """Render main application interface"""
        st.markdown('<h1 class="main-header">🎯 InterviewMate</h1>', unsafe_allow_html=True)
        st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">AI-Powered Interview Generation & Matching Engine</p>', unsafe_allow_html=True)
        
        # Check if we have an API key or demo mode
        api_key = self.get_api_key()
        demo_mode = st.session_state.get('demo_mode', False)
        
        if not api_key and not demo_mode:
            st.warning("🔑 Please configure your OpenAI API key in the sidebar to enable AI features.")
            st.info("💡 You can also enable Demo Mode in the sidebar for testing without an API key.")
        
        if not st.session_state.initialized and (api_key or demo_mode):
            if demo_mode:
                st.info("🎬 Demo mode enabled! Click 'Initialize' to start with mock AI responses.")
            else:
                st.info("🚀 API key detected! Click 'Initialize' to enable AI features.")
            if st.button("🔄 Initialize AI Features", key="main_init_button"):
                st.rerun()
        
        # Main tabs
        tab1, tab2, tab3 = st.tabs(["📝 Generate Interview", "🎤 Mock Interview", "📊 Analytics"])
        
        with tab1:
            self.render_generation_tab()
        
        with tab2:
            self.render_mock_interview_tab()
        
        with tab3:
            self.render_analytics_tab()
    
    def render_generation_tab(self):
        """Render interview generation tab"""
        st.markdown('<h2 class="sub-header">Generate Interview Package</h2>', unsafe_allow_html=True)
        
        # Job description input
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("📄 Job Description")
            jd_text = st.text_area(
                "Paste Job Description Here",
                height=300,
                placeholder="Paste the job description text here...",
                help="Enter the complete job description text"
            )
        
        with col2:
            st.subheader("⚙️ Package Configuration")
            
            # Quick presets
            preset = st.selectbox(
                "Interview Type Preset",
                ["Auto (Recommended)", "Frontend Developer", "Backend Developer", 
                 "Data Scientist", "DevOps Engineer", "Product Manager", "Custom"]
            )
            
            if preset == "Custom":
                st.write("**Custom Question Mix:**")
                behavioral_count = st.number_input("Behavioral Questions", 0, 5, 1)
                technical_count = st.number_input("Technical Questions", 0, 5, 2)
                coding_count = st.number_input("Coding Questions", 0, 5, 1)
                system_design_count = st.number_input("System Design Questions", 0, 5, 1)
            
            difficulty_preference = st.selectbox(
                "Difficulty Preference",
                ["Auto (Based on Experience)", "Easy", "Medium", "Hard"]
            )
        
        # Generate button
        if st.button("🚀 Generate Interview Package", type="primary", use_container_width=True):
            if not jd_text.strip():
                st.error("Please enter a job description")
                return
            
            if not st.session_state.initialized:
                st.error("Please configure your API key in the sidebar first!")
                return
            
            self.generate_interview_package(jd_text, preset, locals())
        
        # Display generated package
        if st.session_state.current_package:
            self.display_interview_package()
    
    def generate_interview_package(self, jd_text: str, preset: str, config: Dict):
        """Generate interview package from job description"""
        try:
            demo_mode = st.session_state.get('demo_mode', False)
            
            if demo_mode:
                # Demo mode - create mock package
                with st.spinner("🎬 Creating demo interview package..."):
                    package = self.create_demo_package(jd_text, preset)
                    st.session_state.current_package = package
                    st.session_state.mock_interview_mode = False
                    st.session_state.current_question_idx = 0
                    st.success(f"✅ Generated {package.total_questions} demo questions for {package.job_title}")
            else:
                # Real mode with API
                with st.spinner("🧠 Analyzing job description and generating questions..."):
                    # Parse job description
                    jd_parser = create_jd_parser(api_key=self.get_api_key())
                    parsed_jd = jd_parser.parse_job_description(jd_text)
                    
                    # Generate package based on preset
                    if preset == "Custom":
                        package = st.session_state.package_assembler.create_custom_package(
                            parsed_jd,
                            behavioral_count=config.get('behavioral_count', 1),
                            technical_count=config.get('technical_count', 2),
                            coding_count=config.get('coding_count', 1),
                            system_design_count=config.get('system_design_count', 1)
                        )
                    else:
                        package = st.session_state.package_assembler.create_role_specific_package(parsed_jd)
                    
                    st.session_state.current_package = package
                    st.session_state.mock_interview_mode = False
                    st.session_state.current_question_idx = 0
                    
                    st.success(f"✅ Generated {package.total_questions} questions for {package.job_title}")
                
        except Exception as e:
            st.error(f"Failed to generate interview package: {str(e)}")
            logger.error(f"Generation error: {e}")
    
    def create_demo_package(self, jd_text: str, preset: str):
        """Create a demo interview package without API calls"""
        import time
        from datetime import datetime
        
        # Extract job title from text (simple approach)
        lines = jd_text.strip().split('\n')
        job_title = "Software Engineer"  # default
        for line in lines[:5]:
            if any(keyword in line.lower() for keyword in ['engineer', 'developer', 'scientist', 'manager', 'analyst']):
                job_title = line.strip()
                break
        
        # Create demo questions based on preset
        demo_questions = []
        question_bank = st.session_state.question_bank
        
        if preset in ["Frontend Developer", "Auto (Recommended)"]:
            # Get questions suitable for frontend
            all_questions = question_bank.search_questions(tags=["React", "JavaScript", "Frontend"])
            demo_questions = all_questions[:5]
        elif preset == "Backend Developer":
            all_questions = question_bank.search_questions(tags=["API", "Backend", "Database"])
            demo_questions = all_questions[:5]
        elif preset == "Data Scientist":
            all_questions = question_bank.search_questions(tags=["Machine Learning", "Data Science"])
            demo_questions = all_questions[:5]
        else:
            # Default mix
            demo_questions = question_bank.get_random_questions(5)
        
        # If we don't have enough questions, use the sample questions
        if len(demo_questions) < 5:
            demo_questions = question_bank.get_random_questions(5)
        
        # Create mock InterviewPackage structure
        package_data = {
            "job_title": job_title,
            "total_questions": len(demo_questions),
            "questions": demo_questions,
            "metadata": {
                "demo_mode": True,
                "preset_used": preset,
                "generation_method": "Demo - Question Bank Sampling"
            },
            "generated_at": datetime.now().isoformat()
        }
        
        # Create a simple object to mimic InterviewPackage
        class DemoPackage:
            def __init__(self, data):
                self.job_title = data["job_title"]
                self.total_questions = data["total_questions"] 
                self.questions = data["questions"]
                self.metadata = data["metadata"]
                self.generated_at = data["generated_at"]
        
        return DemoPackage(package_data)
    
    def display_interview_package(self):
        """Display the generated interview package"""
        package = st.session_state.current_package
        
        st.markdown("---")
        st.markdown('<h2 class="sub-header">📋 Generated Interview Package</h2>', unsafe_allow_html=True)
        
        # Show demo mode indicator if applicable
        if hasattr(package, 'metadata') and package.metadata.get('demo_mode'):
            st.info("🎬 **Demo Mode** - This package was created using existing questions from the question bank")
        
        # Package summary
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Role", package.job_title)
        with col2:
            st.metric("Total Questions", package.total_questions)
        with col3:
            question_types = len(set(q.metadata.type for q in package.questions))
            st.metric("Question Types", question_types)
        with col4:
            generated_count = len([q for q in package.questions if q.source == "Generated"])
            st.metric("AI Generated", generated_count)
        
        # Export options
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("📄 Export as JSON"):
                if st.session_state.get('demo_mode'):
                    # Demo mode - create simple JSON export
                    import json
                    demo_export = {
                        "job_title": package.job_title,
                        "total_questions": package.total_questions,
                        "questions": [
                            {
                                "question_text": q.question_text,
                                "type": q.metadata.type.value,
                                "difficulty": q.metadata.difficulty.value,
                                "tags": q.metadata.tags,
                                "source": q.source
                            } for q in package.questions
                        ],
                        "generated_at": package.generated_at,
                        "demo_mode": True
                    }
                    json_output = json.dumps(demo_export, indent=2)
                else:
                    json_output = st.session_state.package_assembler.export_package_json(package)
                
                st.download_button(
                    "💾 Download JSON",
                    json_output,
                    f"interview_package_{package.job_title.replace(' ', '_')}.json",
                    "application/json"
                )
        
        with col2:
            if st.button("📝 Export as Text"):
                if st.session_state.get('demo_mode'):
                    # Demo mode - create simple text export
                    text_lines = [
                        f"INTERVIEW PACKAGE: {package.job_title}",
                        "=" * 60,
                        f"Generated: {package.generated_at}",
                        f"Total Questions: {package.total_questions}",
                        f"Mode: Demo (using question bank)",
                        "",
                    ]
                    
                    for i, question in enumerate(package.questions, 1):
                        text_lines.extend([
                            f"{i}. {question.question_text}",
                            f"   Type: {question.metadata.type.value}",
                            f"   Difficulty: {question.metadata.difficulty.value}",
                            f"   Tags: {', '.join(question.metadata.tags)}",
                            f"   Source: {question.source}",
                            ""
                        ])
                    
                    text_output = "\n".join(text_lines)
                else:
                    text_output = st.session_state.package_assembler.export_package_formatted(package)
                
                st.download_button(
                    "💾 Download Text",
                    text_output,
                    f"interview_package_{package.job_title.replace(' ', '_')}.txt",
                    "text/plain"
                )
        
        with col3:
            if st.button("🎤 Start Mock Interview"):
                st.session_state.mock_interview_mode = True
                st.session_state.current_question_idx = 0
                st.rerun()
        
        # Display questions
        self.display_questions_list(package.questions)
    
    def display_questions_list(self, questions: List):
        """Display list of questions with details"""
        st.subheader("📋 Interview Questions")
        
        # Group by type
        by_type = {}
        for question in questions:
            qtype = question.metadata.type.value
            if qtype not in by_type:
                by_type[qtype] = []
            by_type[qtype].append(question)
        
        for qtype, type_questions in by_type.items():
            with st.expander(f"{qtype} Questions ({len(type_questions)})", expanded=True):
                for i, question in enumerate(type_questions, 1):
                    self.render_question_card(question, i)
    
    def render_question_card(self, question, index: int):
        """Render individual question card"""
        st.markdown(
            f"""
            <div class="question-card">
                <h4>Question {index}</h4>
                <p><strong>{question.question_text}</strong></p>
                <p><strong>Difficulty:</strong> {question.metadata.difficulty.value} | 
                   <strong>Source:</strong> {question.source} | 
                   <strong>Tags:</strong> {', '.join(question.metadata.tags)}</p>
            </div>
            """, 
            unsafe_allow_html=True
        )
        
        # Show evaluation rubric with button toggle (avoid nested expanders)
        rubric_key = f"show_rubric_{question.question_id}_{index}"
        if st.button("📝 Show/Hide Evaluation Rubric", key=rubric_key):
            # Toggle the rubric visibility
            session_key = f"rubric_visible_{question.question_id}_{index}"
            current_state = st.session_state.get(session_key, False)
            st.session_state[session_key] = not current_state
        
        # Show rubric if toggled on
        session_key = f"rubric_visible_{question.question_id}_{index}"
        if st.session_state.get(session_key, False):
            rubric = question.metadata.evaluation_rubric
            st.markdown(
                f"""
                <div class="evaluation-rubric">
                    <p><strong>🌟 Excellent (5/5):</strong> {rubric.excellent_answer}</p>
                    <p><strong>👍 Good (3/5):</strong> {rubric.good_answer}</p>
                    <p><strong>👎 Poor (1/5):</strong> {rubric.poor_answer}</p>
                </div>
                """, 
                unsafe_allow_html=True
            )
    
    def render_mock_interview_tab(self):
        """Render mock interview tab"""
        st.markdown('<h2 class="sub-header">🎤 Mock Interview Mode</h2>', unsafe_allow_html=True)
        
        if not st.session_state.current_package:
            st.info("👆 Generate an interview package first to start a mock interview!")
            return
        
        if not st.session_state.mock_interview_mode:
            st.info("🎯 Click 'Start Mock Interview' from the Generate tab to begin!")
            return
        
        package = st.session_state.current_package
        questions = package.questions
        current_idx = st.session_state.current_question_idx
        
        # Progress indicator
        progress = (current_idx + 1) / len(questions)
        st.progress(progress)
        st.write(f"Question {current_idx + 1} of {len(questions)}")
        
        if current_idx < len(questions):
            current_question = questions[current_idx]
            
            # Display current question
            st.markdown(
                f"""
                <div class="question-card">
                    <h3>Question {current_idx + 1}</h3>
                    <h4>{current_question.question_text}</h4>
                    <p><strong>Type:</strong> {current_question.metadata.type.value} | 
                       <strong>Difficulty:</strong> {current_question.metadata.difficulty.value}</p>
                </div>
                """, 
                unsafe_allow_html=True
            )
            
            # Navigation buttons
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("⏮️ Previous") and current_idx > 0:
                    st.session_state.current_question_idx -= 1
                    st.rerun()
            
            with col2:
                show_rubric = st.checkbox("📝 Show Evaluation Rubric")
            
            with col3:
                if st.button("⏭️ Next"):
                    st.session_state.current_question_idx += 1
                    st.rerun()
            
            # Show rubric if requested
            if show_rubric:
                with st.expander("📝 Evaluation Rubric", expanded=True):
                    rubric = current_question.metadata.evaluation_rubric
                    st.markdown(
                        f"""
                        <div class="evaluation-rubric">
                            <p><strong>🌟 Excellent (5/5):</strong> {rubric.excellent_answer}</p>
                            <p><strong>👍 Good (3/5):</strong> {rubric.good_answer}</p>
                            <p><strong>👎 Poor (1/5):</strong> {rubric.poor_answer}</p>
                        </div>
                        """, 
                        unsafe_allow_html=True
                    )
        
        else:
            # Interview completed
            st.markdown(
                """
                <div class="success-box">
                    <h2>🎉 Interview Completed!</h2>
                    <p>You have completed all questions in this interview package.</p>
                </div>
                """, 
                unsafe_allow_html=True
            )
            
            if st.button("🔄 Restart Interview"):
                st.session_state.current_question_idx = 0
                st.rerun()
    
    def render_analytics_tab(self):
        """Render analytics and statistics tab"""
        st.markdown('<h2 class="sub-header">📊 Analytics & Statistics</h2>', unsafe_allow_html=True)
        
        if not st.session_state.initialized:
            st.warning("Please initialize the application first.")
            return
        
        # Question bank statistics
        stats = st.session_state.question_bank.get_stats()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📚 Question Bank Overview")
            st.metric("Total Questions", stats['total_questions'])
            
            if 'question_types' in stats and stats['question_types']:
                st.write("**Question Type Distribution:**")
                for qtype, count in stats['question_types'].items():
                    percentage = (count / stats['total_questions']) * 100
                    st.write(f"• {qtype}: {count} ({percentage:.1f}%)")
        
        with col2:
            st.subheader("🎯 Difficulty Distribution")
            if 'difficulty_distribution' in stats and stats['difficulty_distribution']:
                for difficulty, count in stats['difficulty_distribution'].items():
                    percentage = (count / stats['total_questions']) * 100
                    st.write(f"• {difficulty}: {count} ({percentage:.1f}%)")
        
        # Current package analytics
        if st.session_state.current_package:
            st.subheader("📋 Current Package Analytics")
            package = st.session_state.current_package
            metadata = package.metadata
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Package Distribution:**")
                if 'question_distribution' in metadata:
                    for qtype, count in metadata['question_distribution'].items():
                        st.write(f"• {qtype}: {count}")
            
            with col2:
                st.write("**Source Distribution:**")
                if 'source_distribution' in metadata:
                    for source, count in metadata['source_distribution'].items():
                        st.write(f"• {source}: {count}")
    
    def run(self):
        """Run the Streamlit application"""
        self.render_sidebar()
        self.render_main_app()


def main():
    """Main function to run the Streamlit app"""
    app = InterviewMateApp()
    app.run()


if __name__ == "__main__":
    main()
