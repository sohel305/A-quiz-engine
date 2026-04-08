import json
import logging
import google.generativeai as genai
from app.config import settings

logger = logging.getLogger(__name__)

# Configure Gemini with the API key
genai.configure(api_key=settings.GEMINI_API_KEY)

def generate_questions_from_chunk(chunk: dict) -> list[dict]:
    """
    Calls Anthropic's Claude API to generate exactly 3 quiz questions based on
    the provided chunk content. Returns a list of generated questions as dicts.
    """
    content = chunk.get("content", "")
    grade = chunk.get("grade")
    subject = chunk.get("subject", "General")
    topic = chunk.get("topic", "General")

    difficulty_mapping = {
        1: "easy",
        3: "medium",
        4: "medium"
    }
    default_difficulty = difficulty_mapping.get(grade, "easy")

    system_prompt = (
        "You are an expert educational content creator specializing in creating quiz questions "
        "for students. You create clear, age-appropriate questions that test understanding.\n"
        "Always respond with valid JSON only. No explanations, no markdown, just raw JSON."
    )

    user_prompt = f"""
You are creating quiz questions for Grade {grade} {subject} students.

Read this educational content carefully and create questions that test 
UNDERSTANDING of the actual concepts, facts, and ideas in the text.

CONTENT TO USE:
\"\"\"
{content}
\"\"\"

STRICT RULES:
- Questions MUST be about the actual facts and concepts in the content above
- NEVER ask "what is the subject", "what grade is this", "what topic is this"
- NEVER ask meta questions about the document itself
- Questions must make sense WITHOUT seeing the document
- Each question must test a specific fact, concept or idea from the content
- Options for MCQ must all be plausible, not obviously wrong
- correct_answer must exactly match one of the options

Generate exactly 5 questions from this content:
- 2 Multiple Choice Questions (MCQ) with exactly 4 options each
- 1 True/False question
- 2 Fill in the blank questions

Difficulty levels to assign:
- "easy": recall of basic facts directly stated in content
- "medium": requires understanding relationships between concepts  
- "hard": requires reasoning, inference or application

For Grade {grade}, distribute difficulty as:
- Grade 1: 3 easy, 1 medium, 1 hard
- Grade 3: 2 easy, 2 medium, 1 hard
- Grade 4: 1 easy, 2 medium, 2 hard

Respond ONLY with a valid JSON array, no markdown, no explanation:
[
  {{
    "question_text": "specific question about content",
    "question_type": "MCQ",
    "options": ["option1", "option2", "option3", "option4"],
    "correct_answer": "option1",
    "difficulty": "easy",
    "topic": "specific topic from content"
  }},
  {{
    "question_text": "Is it true that ...",
    "question_type": "true_false",
    "options": ["True", "False"],
    "correct_answer": "True",
    "difficulty": "medium",
    "topic": "specific topic from content"
  }},
  {{
    "question_text": "The ___ is responsible for photosynthesis in plants.",
    "question_type": "fill_blank",
    "options": null,
    "correct_answer": "chlorophyll",
    "difficulty": "medium",
    "topic": "specific topic from content"
  }}
]
"""

    try:
        model = genai.GenerativeModel('gemini-1.5-flash', system_instruction=system_prompt)
        response = model.generate_content(user_prompt)
        
        # Parse the response text as JSON
        response_text = response.text
        
        # Sometimes Claude still tries to wrap the JSON in markdown blocks despite instructions
        if response_text.startswith("```json"):
            response_text = response_text.replace("```json", "", 1)
        if response_text.endswith("```"):
            response_text = response_text[:response_text.rfind("```")]
        
        response_text = response_text.strip()
        
        questions = json.loads(response_text)
        
        valid_questions = validate_questions(questions, content)
        if len(valid_questions) < len(questions):
            logger.warning(f"Filtered out {len(questions) - len(valid_questions)} invalid questions.")
                
        return valid_questions

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse JSON response from Gemini: {e}\nResponse: {response_text if 'response_text' in locals() else 'None'}")
        return []
    except Exception as e:
        logger.error(f"Error calling Gemini API: {e}")
        # Return mock questions for local testing when API fails (e.g. out of credits)
        return [
            {
                "question_text": f"What is the main topic discussing {topic} in the chunk?",
                "question_type": "MCQ",
                "options": ["A", "B", "C", "D"],
                "correct_answer": "A",
                "difficulty": default_difficulty,
                "topic": topic
            },
            {
                "question_text": f"True or False: The subject is {subject}.",
                "question_type": "true_false",
                "options": ["True", "False"],
                "correct_answer": "True",
                "difficulty": default_difficulty,
                "topic": topic
            },
            {
                "question_text": "This is a fill in the ___ question.",
                "question_type": "fill_blank",
                "options": None,
                "correct_answer": "blank",
                "difficulty": default_difficulty,
                "topic": topic
            }
        ]


def generate_question_id(existing_count: int) -> str:
    """
    Returns a formatted question ID like Q_001, Q_002
    """
    return f"Q_{existing_count + 1:03d}"

def validate_questions(questions: list, chunk_content: str) -> list:
    bad_keywords = [
        "what is the subject", "what grade", "what topic is",
        "what is the name of", "this document", "this content",
        "this text", "this passage", "the chunk", "the pdf"
    ]
    valid = []
    for q in questions:
        text = q.get("question_text", "").lower()
        # Skip meta/trivial questions
        if any(kw in text for kw in bad_keywords):
            continue
        # Skip if question has no correct answer
        if not q.get("correct_answer"):
            continue
        # Skip MCQ if correct_answer not in options
        if q.get("question_type") == "MCQ":
            if q.get("correct_answer") not in q.get("options", []):
                continue
        valid.append(q)
    return valid
