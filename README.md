# 🎯 InterviewMate - AI-Powered Interview Generation & Matching Engine

An intelligent system that transforms unstructured job descriptions into structured, role-specific interview packages. InterviewMate automates the creation of high-quality, relevant interview questions by parsing job descriptions, sourcing real-world questions, and generating new ones tailored to specific roles.

## 🌟 Features

- **🧠 Intelligent JD Parsing**: Uses advanced LLM to extract structured data from job descriptions
- **🔍 Semantic Question Search**: Vector-based search for relevant interview questions
- **🤖 AI Question Generation**: Generates custom questions based on role requirements
- **📊 Smart Question Categorization**: Organizes questions by type, difficulty, and tags
- **🎨 Beautiful Web Interface**: Streamlit-powered UI for easy interaction
- **🕷️ Web Crawling**: Automatically gathers questions from GitHub repositories
- **📋 Multiple Export Formats**: JSON and formatted text outputs
- **🎤 Mock Interview Mode**: Interactive interview simulation

## 🏗️ System Architecture

```
Input: Job Description Text
       ↓
[JD Parser] → Extracts skills, requirements, experience level
       ↓
[Skill Graph] → Organizes skills into taxonomy
       ↓
[Generation Engine] → Retrieves + Generates questions
       ↓
[Package Assembler] → Creates final interview package
       ↓
Output: Structured Interview Package
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key (or Anthropic API key)

### Installation

1. **Clone the repository**
   ```bash
   git clone <https://github.com/Yashasrn33/Interview-mate>
   cd Interviewmate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env_example.txt .env
   # Edit .env and add your API keys
   ```

4. **Run the application**
   ```bash
   streamlit run app.py
   ```

5. **Open your browser** to `http://localhost:8501`

## 🎮 Usage

### 1. Configure API Key
- Enter your OpenAI API key in the sidebar
- The system will initialize automatically

### 2. Generate Interview Package
- Paste a job description in the text area
- Choose an interview type preset or customize
- Click "Generate Interview Package"

### 3. Review Questions
- Browse generated questions organized by type
- View evaluation rubrics for each question
- Export as JSON or formatted text

### 4. Mock Interview Mode
- Start an interactive interview simulation
- Navigate through questions one by one
- Access evaluation rubrics as needed

## 📁 Project Structure

```
Interviewmate/
├── src/
│   ├── core/               # Core components
│   │   ├── models.py       # Pydantic data models
│   │   ├── jd_parser.py    # Job description parser
│   │   ├── generation_engine.py  # Question generation
│   │   ├── package_assembler.py  # Final package creation
│   │   ├── config.py       # Configuration settings
│   │   └── utils.py        # Utility functions
│   ├── database/           # Data storage
│   │   ├── vector_store.py # FAISS vector database
│   │   └── question_bank.py # Question repository
│   ├── crawler/            # Web crawling
│   │   ├── base_crawler.py # Base crawler class
│   │   └── github_crawler.py # GitHub-specific crawler
│   └── ui/                 # User interface
│       └── streamlit_app.py # Streamlit application
├── data/                   # Data files (created at runtime)
├── logs/                   # Log files (created at runtime)
├── tests/                  # Test files
├── app.py                  # Main entry point
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 🔧 Core Components

### 1. Job Description Parser (`jd_parser.py`)
- Extracts structured data from raw job descriptions
- Uses GPT-4 or Claude for intelligent parsing
- Creates skill taxonomies and categorizations

### 2. Question Bank (`question_bank.py`)
- Central repository for interview questions
- Supports filtering by type, difficulty, and tags
- Integrates with vector store for semantic search

### 3. Vector Store (`vector_store.py`)
- FAISS-based vector database for semantic search
- Sentence transformer embeddings
- Hybrid search combining semantic and tag-based matching

### 4. Generation Engine (`generation_engine.py`)
- Combines retrieval and generation strategies
- Creates role-specific questions using LLM
- Scores and ranks questions for relevance

### 5. Package Assembler (`package_assembler.py`)
- Assembles final interview packages
- Supports multiple export formats
- Role-specific optimization

## 🎯 Question Types

- **Behavioral**: Situational and experience-based questions
- **Technical**: Knowledge and concept questions
- **Coding**: Algorithm and programming challenges
- **System Design**: Architecture and scalability questions

## 📊 Example Output

```json
{
  "job_title": "Senior Software Engineer",
  "total_questions": 5,
  "questions": [
    {
      "question_id": "qid_abc123",
      "question_text": "Tell me about a time when you had to optimize a slow-performing application.",
      "source": "Generated",
      "metadata": {
        "type": "Behavioral",
        "difficulty": "Medium",
        "tags": ["Performance", "Problem Solving"],
        "evaluation_rubric": {
          "excellent_answer": "Provides specific example using STAR method...",
          "good_answer": "Gives concrete example with measurable results...",
          "poor_answer": "Vague response without specific details..."
        }
      }
    }
  ],
  "generated_at": "2024-01-15T10:30:00"
}
```

## 🛠️ Configuration

Key configuration options in `src/core/config.py`:

- **API Provider**: Choose between OpenAI and Anthropic
- **Vector Model**: Sentence transformer model for embeddings
- **Question Limits**: Maximum questions per type
- **Crawler Settings**: Delays and robots.txt compliance

## 🧪 Testing

Run tests with:
```bash
python -m pytest tests/
```

## 📈 Performance

- **Vector Search**: Sub-second semantic search across thousands of questions
- **Generation**: 2-3 seconds per AI-generated question
- **Parsing**: ~5 seconds for complex job descriptions
- **Storage**: Efficient FAISS indexing for large question banks

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenAI for GPT-4 API
- Anthropic for Claude API
- Hugging Face for sentence transformers
- Facebook Research for FAISS
- Streamlit for the web framework

## 🐛 Troubleshooting

### Common Issues

1. **API Key Error**: Ensure your OpenAI/Anthropic API key is correctly set
2. **Import Errors**: Verify all dependencies are installed with `pip install -r requirements.txt`
3. **Memory Issues**: Large question banks may require more RAM for vector operations
4. **Slow Generation**: First run downloads sentence transformer models (~500MB)

### Getting Help

- Check the logs in the `logs/` directory
- Enable debug mode by setting `DEBUG=True` in environment variables
- Review the Streamlit console output for detailed error messages

## 🔮 Future Enhancements

- [ ] Integration with additional LLM providers
- [ ] Real-time collaboration features
- [ ] Advanced analytics and reporting
- [ ] Integration with ATS systems
- [ ] Multi-language support
- [ ] Video interview question generation
- [ ] Candidate assessment scoring
- [ ] Industry-specific question templates

---

**Built with ❤️ for better technical interviews**
