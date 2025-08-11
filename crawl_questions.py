"""
Script to crawl interview questions from GitHub repositories
"""
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from src.crawler.github_crawler import create_github_crawler
from src.database.question_bank import create_question_bank

def main():
    """Main function to run the crawler"""
    print("🕷️ Starting GitHub Interview Questions Crawler\n")
    
    try:
        # Initialize question bank
        print("📚 Initializing question bank...")
        question_bank = create_question_bank()
        
        initial_stats = question_bank.get_stats()
        print(f"   Current questions in bank: {initial_stats['total_questions']}")
        
        # Initialize crawler
        print("\n🔧 Initializing GitHub crawler...")
        crawler = create_github_crawler()
        
        # Crawl questions
        print("\n🔍 Crawling GitHub repositories for interview questions...")
        print("   This may take a few minutes due to respectful crawling delays...")
        
        questions = crawler.crawl_all_target_repos()
        
        if questions:
            print(f"\n✅ Found {len(questions)} questions from GitHub")
            
            # Add to question bank
            print("📝 Adding questions to question bank...")
            added_questions = question_bank.add_questions_batch(questions)
            
            print(f"✅ Successfully added {len(added_questions)} new questions")
            
            # Save question bank
            print("💾 Saving question bank...")
            question_bank.save()
            
            # Show final stats
            final_stats = question_bank.get_stats()
            print(f"\n📊 Final question bank stats:")
            print(f"   Total questions: {final_stats['total_questions']}")
            
            if 'question_types' in final_stats:
                print("   Question type distribution:")
                for qtype, count in final_stats['question_types'].items():
                    print(f"   - {qtype}: {count}")
            
            print("\n🎉 Crawling completed successfully!")
            
        else:
            print("⚠️ No questions found during crawling")
            print("   This might be due to:")
            print("   - Repository structure changes")
            print("   - Network connectivity issues")
            print("   - Rate limiting")
            
    except KeyboardInterrupt:
        print("\n⏹️ Crawling interrupted by user")
        
    except Exception as e:
        print(f"\n❌ Crawling failed with error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
