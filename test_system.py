"""
Simple test script to verify InterviewMate system integration
Run this to test the core functionality without the UI
"""
import sys
import os
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.core.jd_parser import create_jd_parser
from src.database.question_bank import create_question_bank
from src.core.generation_engine import create_generation_engine
from src.core.package_assembler import create_package_assembler
from src.core.sample_data import get_sample_questions, get_sample_job_descriptions

def test_system():
    """Test the complete system integration"""
    print("🎯 Testing InterviewMate System Integration\n")
    
    # Test API key
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("❌ No OpenAI API key found. Please set OPENAI_API_KEY environment variable.")
        print("   You can also test without LLM features by skipping generation tests.")
        test_without_llm()
        return
    
    try:
        # 1. Initialize components
        print("🔧 Initializing components...")
        question_bank = create_question_bank()
        
        # Load sample questions
        print("📚 Loading sample questions...")
        sample_questions = get_sample_questions()
        added_questions = question_bank.add_questions_batch(sample_questions)
        print(f"✅ Added {len(added_questions)} sample questions")
        
        # 2. Test JD parsing
        print("\n📄 Testing job description parsing...")
        jd_parser = create_jd_parser(api_key=api_key)
        
        sample_jds = get_sample_job_descriptions()
        test_jd = sample_jds[0]['description']  # Use Frontend Developer JD
        
        parsed_jd = jd_parser.parse_job_description(test_jd)
        print(f"✅ Parsed JD for role: {parsed_jd.job_title}")
        print(f"   Required skills: {', '.join(parsed_jd.required_skills[:3])}...")
        print(f"   Experience level: {parsed_jd.experience_level}")
        
        # 3. Test generation engine
        print("\n🤖 Testing question generation...")
        generation_engine = create_generation_engine(
            question_bank, 
            api_provider="openai", 
            api_key=api_key
        )
        
        # 4. Test package assembly
        print("\n📦 Creating interview package...")
        package_assembler = create_package_assembler(generation_engine)
        
        package = package_assembler.create_interview_package(parsed_jd)
        
        print(f"✅ Created interview package with {package.total_questions} questions")
        print(f"   Job title: {package.job_title}")
        
        # Display question breakdown
        question_types = {}
        for question in package.questions:
            qtype = question.metadata.type.value
            question_types[qtype] = question_types.get(qtype, 0) + 1
        
        print("   Question breakdown:")
        for qtype, count in question_types.items():
            print(f"   - {qtype}: {count}")
        
        # 5. Test export
        print("\n📄 Testing export functionality...")
        json_output = package_assembler.export_package_json(package)
        formatted_output = package_assembler.export_package_formatted(package)
        
        print(f"✅ JSON export: {len(json_output)} characters")
        print(f"✅ Formatted export: {len(formatted_output)} characters")
        
        # 6. Test search functionality
        print("\n🔍 Testing search functionality...")
        search_results = question_bank.search_questions(
            query="React performance optimization",
            k=3
        )
        print(f"✅ Found {len(search_results)} questions for React performance query")
        
        print("\n🎉 All tests passed! InterviewMate is working correctly.")
        
        # Optional: Save a sample package
        output_file = "sample_interview_package.json"
        with open(output_file, 'w') as f:
            f.write(json_output)
        print(f"💾 Sample package saved to {output_file}")
        
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()


def test_without_llm():
    """Test system components that don't require LLM"""
    print("\n🔧 Testing components without LLM integration...\n")
    
    try:
        # 1. Test question bank
        print("📚 Testing question bank...")
        question_bank = create_question_bank()
        
        sample_questions = get_sample_questions()
        added_questions = question_bank.add_questions_batch(sample_questions)
        print(f"✅ Added {len(added_questions)} questions to question bank")
        
        # 2. Test search
        print("\n🔍 Testing search functionality...")
        search_results = question_bank.search_questions(
            query="JavaScript closures",
            k=3
        )
        print(f"✅ Found {len(search_results)} questions for JavaScript query")
        
        # 3. Test filtering
        print("\n🏷️ Testing filtering...")
        behavioral_questions = question_bank.get_questions_by_type("Behavioral")
        print(f"✅ Found {len(behavioral_questions)} behavioral questions")
        
        # 4. Test stats
        print("\n📊 Testing statistics...")
        stats = question_bank.get_stats()
        print(f"✅ Question bank stats:")
        print(f"   Total questions: {stats['total_questions']}")
        if 'question_types' in stats:
            for qtype, count in stats['question_types'].items():
                print(f"   {qtype}: {count}")
        
        print("\n✅ Basic functionality tests passed!")
        print("💡 To test full functionality, set OPENAI_API_KEY environment variable")
        
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_system()
