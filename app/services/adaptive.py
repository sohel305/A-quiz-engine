DIFFICULTY_LEVELS = ["easy", "medium", "hard"]

def calculate_new_difficulty(current_difficulty: str, is_correct: bool, correct_streak: int, incorrect_streak: int) -> tuple[str, int, int]:
    """
    Calculates new difficulty and updates streak based on correctness.
    Returns (new_difficulty, new_correct_streak, new_incorrect_streak)
    """
    new_difficulty = current_difficulty
    new_correct_streak = correct_streak
    new_incorrect_streak = incorrect_streak
    
    current_idx = DIFFICULTY_LEVELS.index(current_difficulty) if current_difficulty in DIFFICULTY_LEVELS else 0
    
    if is_correct:
        new_correct_streak += 1
        new_incorrect_streak = 0
        
        if new_correct_streak >= 3:
            # Move up difficulty if possible
            if current_idx < len(DIFFICULTY_LEVELS) - 1:
                new_difficulty = DIFFICULTY_LEVELS[current_idx + 1]
            new_correct_streak = 0
    else:
        new_incorrect_streak += 1
        new_correct_streak = 0
        
        if new_incorrect_streak >= 2:
            # Move down difficulty if possible
            if current_idx > 0:
                new_difficulty = DIFFICULTY_LEVELS[current_idx - 1]
            new_incorrect_streak = 0
            
    return new_difficulty, new_correct_streak, new_incorrect_streak


def evaluate_answer(selected_answer: str, correct_answer: str) -> bool:
    """
    Performs case-insensitive stripped comparison.
    """
    return selected_answer.strip().lower() == correct_answer.strip().lower()
