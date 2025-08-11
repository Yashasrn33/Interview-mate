"""
Sample data for demonstrating InterviewMate functionality
"""
from typing import List, Dict, Any


def get_sample_job_descriptions() -> List[Dict[str, str]]:
    """Get sample job descriptions for testing"""
    return [
        {
            "title": "Senior Frontend Developer",
            "description": """
We are seeking a Senior Frontend Developer to join our dynamic team. The ideal candidate will have 5+ years of experience building modern web applications using React, TypeScript, and modern JavaScript frameworks.

Key Responsibilities:
• Develop and maintain responsive web applications using React and TypeScript
• Collaborate with UX/UI designers to implement pixel-perfect designs
• Optimize application performance and ensure cross-browser compatibility
• Mentor junior developers and conduct code reviews
• Work with REST APIs and GraphQL endpoints
• Implement automated testing strategies

Required Skills:
• 5+ years of frontend development experience
• Expert knowledge of React, TypeScript, and JavaScript (ES6+)
• Strong experience with CSS3, HTML5, and responsive design
• Experience with state management libraries (Redux, Zustand)
• Proficiency with build tools (Webpack, Vite)
• Knowledge of testing frameworks (Jest, React Testing Library)

Preferred Skills:
• Experience with Next.js or similar SSR frameworks
• Knowledge of GraphQL and Apollo Client
• Familiarity with CI/CD pipelines
• Experience with design systems and component libraries
• Understanding of web accessibility standards (WCAG)

Experience Level: Senior (5+ years)
"""
        },
        {
            "title": "Backend Software Engineer",
            "description": """
Join our backend team to build scalable microservices that power millions of users. We're looking for a mid-level engineer with strong Python and cloud experience.

Responsibilities:
• Design and implement RESTful APIs using Python and FastAPI
• Build and maintain microservices architecture
• Work with databases (PostgreSQL, Redis) and optimize queries
• Implement caching strategies and performance optimizations
• Deploy and monitor applications on AWS
• Participate in on-call rotation and incident response

Required Skills:
• 3-5 years of backend development experience
• Strong proficiency in Python and web frameworks (FastAPI, Django)
• Experience with relational databases (PostgreSQL, MySQL)
• Knowledge of containerization (Docker) and orchestration (Kubernetes)
• Familiarity with cloud platforms (AWS, GCP)
• Understanding of microservices architecture patterns

Preferred Skills:
• Experience with message queues (RabbitMQ, Apache Kafka)
• Knowledge of NoSQL databases (MongoDB, DynamoDB)
• Familiarity with monitoring tools (Datadog, New Relic)
• Experience with Infrastructure as Code (Terraform)

Experience Level: Mid-level (3-5 years)
"""
        },
        {
            "title": "Data Scientist",
            "description": """
We are looking for a Data Scientist to join our AI/ML team and help drive data-driven decision making across the organization.

Key Responsibilities:
• Develop and deploy machine learning models for recommendation systems
• Analyze large datasets to extract actionable insights
• Build data pipelines and ETL processes
• Collaborate with product teams to define metrics and KPIs
• Present findings to stakeholders and executive leadership
• Research and implement state-of-the-art ML algorithms

Required Skills:
• 3+ years of data science experience
• Strong proficiency in Python and data science libraries (pandas, scikit-learn, numpy)
• Experience with SQL and database querying
• Knowledge of machine learning algorithms and statistics
• Experience with data visualization tools (matplotlib, seaborn, Plotly)
• Familiarity with Jupyter notebooks and version control (Git)

Preferred Skills:
• Experience with deep learning frameworks (TensorFlow, PyTorch)
• Knowledge of big data tools (Spark, Hadoop)
• Experience with cloud ML platforms (AWS SageMaker, Google AI Platform)
• Familiarity with MLOps practices and model deployment
• Experience with A/B testing and experimental design

Experience Level: Mid-level (3-5 years)
"""
        }
    ]


def get_sample_questions() -> List[Dict[str, Any]]:
    """Get comprehensive sample questions for the question bank"""
    return [
        # Behavioral Questions
        {
            'question_text': 'Tell me about a time when you had to learn a new technology quickly for a project.',
            'type': 'Behavioral',
            'difficulty': 'Medium',
            'tags': ['Learning', 'Adaptability', 'Technology'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Provides specific example with timeline, learning strategy, and successful outcome. Shows self-awareness about learning process.',
                'good_answer': 'Gives concrete example with clear situation and how they approached learning.',
                'poor_answer': 'Vague response without specific example or learning methodology.'
            }
        },
        {
            'question_text': 'Describe a situation where you had to work with a difficult team member. How did you handle it?',
            'type': 'Behavioral',
            'difficulty': 'Medium',
            'tags': ['Teamwork', 'Conflict Resolution', 'Communication'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Shows emotional intelligence, specific conflict resolution strategies, and positive outcome for team dynamics.',
                'good_answer': 'Demonstrates professional approach to handling conflict with specific actions taken.',
                'poor_answer': 'Blames the other person or lacks specific examples of conflict resolution.'
            }
        },
        {
            'question_text': 'Give me an example of a project you led from start to finish. What challenges did you face?',
            'type': 'Behavioral',
            'difficulty': 'Hard',
            'tags': ['Leadership', 'Project Management', 'Problem Solving'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Demonstrates clear leadership skills, project planning, stakeholder management, and lessons learned.',
                'good_answer': 'Shows project ownership with specific challenges and solutions.',
                'poor_answer': 'Lacks detail about leadership role or problem-solving approach.'
            }
        },
        
        # Technical Questions
        {
            'question_text': 'What is the difference between REST and GraphQL? When would you choose one over the other?',
            'type': 'Technical',
            'difficulty': 'Medium',
            'tags': ['API', 'REST', 'GraphQL', 'Backend'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Explains key differences, discusses trade-offs, provides specific use cases for each.',
                'good_answer': 'Clearly explains differences and gives at least one good use case for each.',
                'poor_answer': 'Vague explanation or incorrect understanding of either technology.'
            }
        },
        {
            'question_text': 'Explain the concept of closures in JavaScript with a practical example.',
            'type': 'Technical',
            'difficulty': 'Medium',
            'tags': ['JavaScript', 'Programming Concepts', 'Frontend'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Clear explanation with practical example, discusses scope chain and common use cases.',
                'good_answer': 'Correct explanation with a working example.',
                'poor_answer': 'Incorrect or confused explanation of closures.'
            }
        },
        {
            'question_text': 'How would you implement caching in a distributed system? What are the challenges?',
            'type': 'Technical',
            'difficulty': 'Hard',
            'tags': ['Caching', 'Distributed Systems', 'Performance', 'Backend'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Discusses multiple caching strategies, cache invalidation, consistency issues, and specific tools.',
                'good_answer': 'Explains basic caching approaches and mentions key challenges.',
                'poor_answer': 'Limited understanding of caching strategies or distributed system challenges.'
            }
        },
        
        # Coding Questions
        {
            'question_text': 'Write a function to find the longest palindromic substring in a given string.',
            'type': 'Coding',
            'difficulty': 'Medium',
            'tags': ['Algorithms', 'String Processing', 'Dynamic Programming'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Optimal solution with time complexity analysis, handles edge cases.',
                'good_answer': 'Working solution with reasonable approach.',
                'poor_answer': 'Non-working solution or doesn\'t understand the problem.'
            }
        },
        {
            'question_text': 'Implement a LRU (Least Recently Used) cache with O(1) operations.',
            'type': 'Coding',
            'difficulty': 'Hard',
            'tags': ['Data Structures', 'Caching', 'Algorithms'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Uses HashMap + Doubly Linked List, explains time complexity, handles all edge cases.',
                'good_answer': 'Correct approach with mostly working implementation.',
                'poor_answer': 'Incorrect approach or doesn\'t achieve O(1) operations.'
            }
        },
        {
            'question_text': 'Write a function to merge two sorted arrays into one sorted array without using extra space.',
            'type': 'Coding',
            'difficulty': 'Easy',
            'tags': ['Arrays', 'Sorting', 'Two Pointers'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Optimal in-place solution with clear explanation.',
                'good_answer': 'Working solution that merges correctly.',
                'poor_answer': 'Incorrect approach or uses excessive extra space.'
            }
        },
        
        # System Design Questions
        {
            'question_text': 'Design a URL shortener service like bit.ly. How would you handle millions of requests?',
            'type': 'System Design',
            'difficulty': 'Hard',
            'tags': ['System Design', 'Scalability', 'URL Shortener', 'Distributed Systems'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Comprehensive design covering database schema, caching, load balancing, monitoring.',
                'good_answer': 'Basic design with key components and some scalability considerations.',
                'poor_answer': 'Incomplete design missing critical components or scalability aspects.'
            }
        },
        {
            'question_text': 'How would you design a real-time chat application that can handle millions of users?',
            'type': 'System Design',
            'difficulty': 'Hard',
            'tags': ['System Design', 'Real-time', 'WebSocket', 'Scalability'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Discusses WebSocket connections, message queues, database design, presence detection.',
                'good_answer': 'Covers basic real-time communication and some scalability aspects.',
                'poor_answer': 'Limited understanding of real-time systems or scalability requirements.'
            }
        },
        {
            'question_text': 'Design a recommendation system for an e-commerce platform. How would you approach this?',
            'type': 'System Design',
            'difficulty': 'Hard',
            'tags': ['System Design', 'Machine Learning', 'Recommendation Systems', 'E-commerce'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Discusses collaborative filtering, content-based filtering, hybrid approaches, A/B testing.',
                'good_answer': 'Explains basic recommendation approaches and data requirements.',
                'poor_answer': 'Limited understanding of recommendation algorithms or system architecture.'
            }
        },
        
        # Role-specific questions
        {
            'question_text': 'How do you ensure your React components are performant? What optimization techniques do you use?',
            'type': 'Technical',
            'difficulty': 'Medium',
            'tags': ['React', 'Performance', 'Frontend', 'Optimization'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Discusses React.memo, useMemo, useCallback, code splitting, lazy loading.',
                'good_answer': 'Mentions key optimization techniques with examples.',
                'poor_answer': 'Limited knowledge of React performance optimization.'
            }
        },
        {
            'question_text': 'Explain how you would set up a CI/CD pipeline for a Python web application.',
            'type': 'Technical',
            'difficulty': 'Medium',
            'tags': ['CI/CD', 'DevOps', 'Python', 'Deployment'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Covers testing, building, deployment stages, mentions specific tools and best practices.',
                'good_answer': 'Explains basic CI/CD concepts with some tool knowledge.',
                'poor_answer': 'Limited understanding of CI/CD processes or tools.'
            }
        },
        {
            'question_text': 'How would you handle missing data in a machine learning dataset?',
            'type': 'Technical',
            'difficulty': 'Medium',
            'tags': ['Machine Learning', 'Data Science', 'Data Cleaning'],
            'source': 'Sample',
            'evaluation_rubric': {
                'excellent_answer': 'Discusses multiple imputation strategies, impact analysis, and validation approaches.',
                'good_answer': 'Mentions several approaches like mean imputation, deletion, forward fill.',
                'poor_answer': 'Limited knowledge of missing data handling techniques.'
            }
        }
    ]


def get_sample_skill_taxonomies() -> Dict[str, List[str]]:
    """Get sample skill taxonomies for testing"""
    return {
        'programming_languages': [
            'Python', 'JavaScript', 'TypeScript', 'Java', 'C++', 'C#', 'Go', 'Rust',
            'PHP', 'Ruby', 'Swift', 'Kotlin', 'Scala', 'R', 'MATLAB', 'SQL'
        ],
        'frameworks': [
            'React', 'Angular', 'Vue.js', 'Next.js', 'Django', 'Flask', 'FastAPI',
            'Spring Boot', 'Express.js', 'Rails', 'Laravel', 'ASP.NET', 'Flutter'
        ],
        'databases': [
            'PostgreSQL', 'MySQL', 'MongoDB', 'Redis', 'Elasticsearch', 'DynamoDB',
            'Cassandra', 'Neo4j', 'InfluxDB', 'SQLite', 'Oracle', 'SQL Server'
        ],
        'cloud_providers': [
            'AWS', 'Google Cloud Platform', 'Microsoft Azure', 'DigitalOcean',
            'Heroku', 'Vercel', 'Netlify', 'Firebase'
        ],
        'tools_and_platforms': [
            'Docker', 'Kubernetes', 'Jenkins', 'GitHub Actions', 'GitLab CI',
            'Terraform', 'Ansible', 'Jira', 'Confluence', 'Figma', 'Postman'
        ],
        'methodologies': [
            'Agile', 'Scrum', 'Kanban', 'DevOps', 'TDD', 'BDD', 'CI/CD',
            'Microservices', 'SOA', 'Event-Driven Architecture'
        ],
        'soft_skills': [
            'Leadership', 'Communication', 'Problem Solving', 'Teamwork',
            'Time Management', 'Adaptability', 'Critical Thinking', 'Mentoring'
        ]
    }
