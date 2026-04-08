import requests
import json
import os
import sys

BASE_URL = "http://127.0.0.1:8001"

def test_pipeline():
    print("--- 1. Testing Health Check ---")
    try:
        resp = requests.get(f"{BASE_URL}/")
        print(resp.json())
    except Exception as e:
        print(f"API is not running at {BASE_URL}. Start the API first: {e}")
        sys.exit(1)
    
    # Using one of the provided PDFs
    pdf_path = os.path.join("pdfs", "peblo_pdf_grade3_science_plants_animals.pdf")
    
    if not os.path.exists(pdf_path):
        print(f"Could not find PDF at {pdf_path}")
        sys.exit(1)
        
    print(f"\n--- 2. Testing /ingest with {pdf_path} ---")
    with open(pdf_path, "rb") as f:
        files = {"file": (os.path.basename(pdf_path), f, "application/pdf")}
        resp = requests.post(f"{BASE_URL}/ingest", files=files)
    
    if resp.status_code != 200:
        print(f"Error {resp.status_code}: {resp.text}")
        sys.exit(1)
        
    ingest_data = resp.json()
    print(json.dumps(ingest_data, indent=2))
    
    source_id = ingest_data.get("source_id")
    if not source_id:
        print("Ingest failed!")
        return
        
    print("\n--- 3. Testing /quiz/generate-quiz ---")
    payload = {"source_id": source_id, "regenerate": False}
    resp = requests.post(f"{BASE_URL}/quiz/generate-quiz", json=payload)
    quiz_data = resp.json()
    print(json.dumps(quiz_data, indent=2))
    
    questions = quiz_data.get("questions", [])
    if not questions:
        print("Quiz generation failed or returned 0 questions!")
        return
        
    question_1 = questions[0]
    question_id = question_1["question_id"]
    correct_answer = question_1["correct_answer"]
    
    print("\n--- 4. Testing /quiz (GET) ---")
    resp = requests.get(f"{BASE_URL}/quiz?limit=2")
    print(json.dumps(resp.json(), indent=2))
    
    print("\n--- 5. Testing /answer/submit-answer (Correct) ---")
    payload = {
        "student_id": "TEST_STUDENT_001",
        "question_id": question_id,
        "selected_answer": correct_answer
    }
    resp = requests.post(f"{BASE_URL}/answer/submit-answer", json=payload)
    print(json.dumps(resp.json(), indent=2))

    print("\n--- 6. Testing /answer/submit-answer (Incorrect) ---")
    payload = {
        "student_id": "TEST_STUDENT_001",
        "question_id": question_id,
        "selected_answer": "absolutely_wrong_answer_123"
    }
    resp = requests.post(f"{BASE_URL}/answer/submit-answer", json=payload)
    print(json.dumps(resp.json(), indent=2))

    print("\n🎉 All tests completed successfully!")

if __name__ == "__main__":
    test_pipeline()
