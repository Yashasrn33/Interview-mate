# 🚀 InterviewMate Quick Start Guide

## Prerequisites ✅

1. **Python 3.8+** installed on your system
2. **OpenAI API Key** (recommended) or Anthropic API Key
3. **Terminal/Command Line** access

## Installation & Setup 📦

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up API Key
Choose one of these methods:

**Option A: Environment Variable (Recommended)**
```bash
export OPENAI_API_KEY="your-api-key-here"
```

**Option B: Create .env file**
```bash
cp env_example.txt .env
# Edit .env file and add your API key
```

**Option C: Enter in UI**
- You can also enter the API key directly in the Streamlit sidebar

### 3. Run the Application

**Option A: Quick Start (Recommended)**
```bash
python start_app.py
```

**Option B: Direct Streamlit**
```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

## First Time Usage 🎯

### 1. Configure API Key
- If you didn't set an environment variable, enter your OpenAI API key in the sidebar
- The system will initialize automatically

### 2. Generate Your First Interview Package
1. **Paste a Job Description** in the main text area
2. **Choose a Preset** (Auto/Frontend/Backend/etc.) or customize
3. **Click "Generate Interview Package"**
4. **Review the Generated Questions** with evaluation rubrics

### 3. Try Mock Interview Mode
1. Click "Start Mock Interview" after generating a package
2. Navigate through questions one by one
3. View evaluation rubrics for guidance

## Sample Job Description 📄

Try this sample job description to test the system:

```
Senior Frontend Developer

We are seeking a Senior Frontend Developer with 5+ years of experience building modern web applications using React, TypeScript, and modern JavaScript frameworks.

Key Responsibilities:
• Develop and maintain responsive web applications using React and TypeScript
• Collaborate with UX/UI designers to implement pixel-perfect designs
• Optimize application performance and ensure cross-browser compatibility
• Mentor junior developers and conduct code reviews

Required Skills:
• 5+ years of frontend development experience
• Expert knowledge of React, TypeScript, and JavaScript (ES6+)
• Strong experience with CSS3, HTML5, and responsive design
• Experience with state management libraries (Redux, Zustand)
• Knowledge of testing frameworks (Jest, React Testing Library)

Preferred Skills:
• Experience with Next.js or similar SSR frameworks
• Knowledge of GraphQL and Apollo Client
• Familiarity with CI/CD pipelines

Experience Level: Senior (5+ years)
```

## Testing Without API Key 🧪

You can test basic functionality without an API key:

```bash
python test_system.py
```

This will test:
- Question bank operations
- Search functionality
- Data management
- Basic system integration

## Crawling Additional Questions 🕷️

To add more questions from GitHub repositories:

```bash
python crawl_questions.py
```

This will:
- Crawl popular interview question repositories
- Add unique questions to your question bank
- Respect robots.txt and use proper delays

## Common Issues & Solutions 🔧

### "No OpenAI API key found"
- Set the `OPENAI_API_KEY` environment variable
- Or enter it in the Streamlit sidebar

### "Failed to load vector store"
- This is normal on first run
- The system will create necessary files automatically

### "ModuleNotFoundError" or Import Errors
- Run `pip install -r requirements.txt` to install all dependencies
- Ensure you're in the correct directory (`/path/to/Interviewmate`)
- Try the quick start script: `python start_app.py`

### "Streamlit command not found"
- Make sure streamlit is installed: `pip install streamlit`
- Or run directly: `python -m streamlit run app.py`
- Use the startup script: `python start_app.py`

### "relative import" errors
- Use the provided `start_app.py` script instead of running files directly
- Make sure to run from the project root directory

## Features Overview 🌟

### Core Features
- ✅ **Intelligent JD Parsing**: Extracts skills, requirements, experience level
- ✅ **AI Question Generation**: Creates custom questions using GPT-4
- ✅ **Semantic Search**: Vector-based question matching
- ✅ **Question Bank**: Persistent storage with metadata
- ✅ **Multiple Export Formats**: JSON and formatted text
- ✅ **Mock Interview Mode**: Interactive question simulation

### Question Types
- 🎭 **Behavioral**: STAR method questions
- 🔧 **Technical**: Knowledge and concept questions  
- 💻 **Coding**: Algorithm and programming challenges
- 🏗️ **System Design**: Architecture and scalability questions

### Role Presets
- 🎨 **Frontend Developer**: React, JavaScript, CSS focus
- ⚙️ **Backend Developer**: APIs, databases, scalability
- 📊 **Data Scientist**: ML, statistics, Python
- 🚀 **DevOps Engineer**: Infrastructure, CI/CD, monitoring
- 📱 **Product Manager**: Strategy, analytics, UX

## Next Steps 📈

1. **Customize Question Bank**: Add your own company-specific questions
2. **Explore Analytics**: View question distribution and statistics
3. **Export Packages**: Save interview packages for later use
4. **Conduct Mock Interviews**: Practice with the generated questions

## Support 💬

- Check the main `README.md` for detailed documentation
- Review `test_system.py` for integration examples
- Examine sample data in `src/core/sample_data.py`

---

**Happy Interviewing! 🎯**
