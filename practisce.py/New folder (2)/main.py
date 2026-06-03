import tkinter as tk
from tkinter import messagebox
import json
import time
import requests
import random
import threading
from typing import Dict, Any, Optional, List
import winsound
import os
import datetime

# --- Configuration & API Setup ---

# 🛑 ACTION REQUIRED: Insert your Gemini API Key here for real-time questions.
# If left empty, the game will use mock questions only.
GEMINI_API_KEY = "AIzaSyAKr-xeWSCNouYmSHbLlYVXDIwBs3HPF00" 
MODEL_NAME = "gemini-2.5-flash-preview-09-2025"

MAX_QUESTIONS = 5
TIME_LIMIT = 30  # Time limit per question in seconds

# Question count options
QUESTION_COUNT_OPTIONS = [5, 10, 15, 20]

# Define the expected JSON structure for the model's response
RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "question": {"type": "STRING"},
        "options": {
            "type": "ARRAY",
            "items": {"type": "STRING"}
        },
        "correctAnswerIndex": {"type": "NUMBER"}
    },
    "required": ["question", "options", "correctAnswerIndex"]
}

# --- Mock Data for Testing (Used when API Key is missing) ---
MOCK_QUESTIONS = [
    {
        "question": "In which city were the 2024 Summer Olympics held?",
        "options": ["London", "Tokyo", "Paris", "Los Angeles"],
        "correctAnswerIndex": 2
    },
    {
        "question": "What is the longest river in the world?",
        "options": ["Amazon River", "Nile River", "Yangtze River", "Mississippi River"],
        "correctAnswerIndex": 1
    },
    {
        "question": "Who painted the ceiling of the Sistine Chapel?",
        "options": ["Leonardo da Vinci", "Raphael", "Michelangelo", "Donatello"],
        "correctAnswerIndex": 2
    }
]

# --- Enhanced Configuration ---
HIGH_SCORE_FILE = "high_scores.json"

# Sound frequencies for feedback
SOUND_CORRECT = 1000
SOUND_WRONG = 500
SOUND_TIMEOUT = 300

# Question categories
QUESTION_CATEGORIES = [
    "General Knowledge",
    "Science & Technology", 
    "History & Geography",
    "Sports & Entertainment",
    "Current Events"
]

# --- Tkinter GUI Application Class ---

class QuizApp(tk.Tk):
    """The main application window and game logic."""
    def __init__(self):
        super().__init__()
        self.title("Real-Time Trivia Quiz")
        self.geometry("600x520")  # Increased height for new features
        self.configure(bg="#F4F4F4")
        self.resizable(False, False)

        # Game State
        self.current_question = 0
        self.score = 0
        self.quiz_data = None
        self.options_buttons: List[tk.Button] = []
        self.is_question_loading = False
        self.time_remaining = TIME_LIMIT
        self.timer_running = False
        self.question_start_time = 0
        self.response_times = []
        self.difficulty_level = "medium"
        self.asked_questions = set() # Store questions already asked to prevent repetition
        self.question_category = "General Knowledge" # Default category

        # Colors and Fonts
        self.COLOR_BG = "#F4F4F4"
        self.COLOR_PRIMARY = "#4A90E2"
        self.COLOR_SUCCESS = "#7ED321"
        self.COLOR_DANGER = "#D0021B"
        self.COLOR_WARNING = "#F5A623"
        self.COLOR_TEXT = "#333333"
        self.COLOR_BUTTON_INACTIVE = "#E0E0E0"
        self.FONT_HEADER = ('Arial', 18, 'bold')
        self.FONT_QUESTION = ('Arial', 14, 'bold')
        self.FONT_BUTTON = ('Arial', 12)
        self.FONT_TIMER = ('Arial', 16, 'bold')
        self.category_var = tk.StringVar(value=self.question_category)

        self._create_widgets()
        self.reset_game()

    def _create_widgets(self):
        # 1. Header Frame (Score and Counter)
        header_frame = tk.Frame(self, bg=self.COLOR_BG, padx=15, pady=10)
        header_frame.pack(fill='x')
        header_frame.columnconfigure(0, weight=1)
        header_frame.columnconfigure(1, weight=1)

        self.score_label = tk.Label(header_frame, text="Score: 0", font=self.FONT_BUTTON, bg=self.COLOR_BG, fg=self.COLOR_TEXT)
        self.score_label.grid(row=0, column=0, sticky='w')

        self.counter_label = tk.Label(header_frame, text="Q: 0/0", font=self.FONT_BUTTON, bg=self.COLOR_BG, fg=self.COLOR_TEXT)
        self.counter_label.grid(row=0, column=1, sticky='e')

        # 2. Question Area
        question_frame = tk.Frame(self, bg='white', padx=20, pady=20, bd=2, relief=tk.GROOVE)
        question_frame.pack(fill='x', padx=20, pady=10)

        self.question_text = tk.Label(question_frame, text="Click Start to begin!", font=self.FONT_QUESTION, bg='white', fg=self.COLOR_TEXT, wraplength=550, justify=tk.CENTER)
        self.question_text.pack(expand=True, fill='both')

        # 3. Options Area
        options_frame = tk.Frame(self, bg=self.COLOR_BG, padx=20, pady=10)
        options_frame.pack(fill='x', padx=20, pady=10)
        
        # Configure grid for 2x2 buttons
        options_frame.columnconfigure(0, weight=1)
        options_frame.columnconfigure(1, weight=1)

        for i in range(4):
            btn = tk.Button(options_frame, text=f"Option {i+1}", font=self.FONT_BUTTON, 
                            bg=self.COLOR_BUTTON_INACTIVE, fg=self.COLOR_TEXT, 
                            command=lambda idx=i: self.check_answer(idx), 
                            state=tk.DISABLED, relief=tk.FLAT, padx=10, pady=10, bd=0)
            btn.grid(row=i // 2, column=i % 2, sticky="nsew", padx=5, pady=5)
            self.options_buttons.append(btn)
        
        # 4. Controls and Feedback
        controls_frame = tk.Frame(self, bg=self.COLOR_BG, pady=10)
        controls_frame.pack(fill='x', padx=20)
        controls_frame.columnconfigure(0, weight=1)
        controls_frame.columnconfigure(1, weight=1)

        self.feedback_label = tk.Label(controls_frame, text="", font=('Arial', 12, 'italic'), bg=self.COLOR_BG, fg=self.COLOR_TEXT)
        self.feedback_label.grid(row=0, column=0, sticky='w', padx=5)

        self.control_button = tk.Button(controls_frame, text="Start Quiz", font=self.FONT_BUTTON, 
                                        bg=self.COLOR_PRIMARY, fg='white', command=self.start_game, 
                                        relief=tk.RAISED, padx=20, pady=8, bd=0)
        self.control_button.grid(row=0, column=1, sticky='e', padx=5)

        # 5. Timer Label (New)
        self.timer_label = tk.Label(header_frame, text="Time: 30", font=self.FONT_TIMER, bg=self.COLOR_BG, fg=self.COLOR_TEXT)
        self.timer_label.grid(row=1, column=0, columnspan=2, sticky='e')

        # 6. Difficulty Selection (New)
        difficulty_frame = tk.Frame(self, bg=self.COLOR_BG, pady=5)
        difficulty_frame.pack(fill='x', padx=20)
        
        tk.Label(difficulty_frame, text="Difficulty:", font=self.FONT_BUTTON, bg=self.COLOR_BG, fg=self.COLOR_TEXT).pack(side='left')
        
        self.difficulty_var = tk.StringVar(value="medium")
        difficulties = [("Easy", "easy"), ("Medium", "medium"), ("Hard", "hard")]
        
        for text, value in difficulties:
            tk.Radiobutton(difficulty_frame, text=text, variable=self.difficulty_var, value=value,
                          font=self.FONT_BUTTON, bg=self.COLOR_BG, fg=self.COLOR_TEXT,
                          command=self._update_difficulty).pack(side='left', padx=10)

        # 7. Question Count Selection (New)
        question_count_frame = tk.Frame(self, bg=self.COLOR_BG, pady=5)
        question_count_frame.pack(fill='x', padx=20)
        
        tk.Label(question_count_frame, text="Questions:", font=self.FONT_BUTTON, bg=self.COLOR_BG, fg=self.COLOR_TEXT).pack(side='left')
        
        self.question_count_var = tk.IntVar(value=MAX_QUESTIONS)
        
        for count in QUESTION_COUNT_OPTIONS:
            tk.Radiobutton(question_count_frame, text=str(count), variable=self.question_count_var, value=count,
                          font=self.FONT_BUTTON, bg=self.COLOR_BG, fg=self.COLOR_TEXT,
                          command=self._update_question_count).pack(side='left', padx=10)

        # 8. Question Category Selection (New)
        category_frame = tk.Frame(self, bg=self.COLOR_BG, pady=5)
        category_frame.pack(fill='x', padx=20)

        tk.Label(category_frame, text="Category:", font=self.FONT_BUTTON, bg=self.COLOR_BG, fg=self.COLOR_TEXT).pack(side='left')
        
        category_menu = tk.OptionMenu(category_frame, self.category_var, *QUESTION_CATEGORIES, command=self._update_category)
        category_menu.config(font=self.FONT_BUTTON, bg=self.COLOR_BUTTON_INACTIVE, fg=self.COLOR_TEXT, relief=tk.FLAT, bd=0)
        category_menu["menu"].config(font=self.FONT_BUTTON, bg='white', fg=self.COLOR_TEXT)
        category_menu.pack(side='left', padx=10)

    # --- Game Flow Methods ---

    def update_display(self):
        """Updates the score and question count labels."""
        self.score_label.config(text=f"Score: {self.score}")
        self.counter_label.config(text=f"Q: {self.current_question}/{MAX_QUESTIONS}")

    def reset_game(self):
        """Resets all game variables and UI for a new game."""
        self.current_question = 0
        self.score = 0
        self.time_remaining = TIME_LIMIT
        self.timer_running = False
        self.response_times = []
        self.asked_questions.clear() # Clear asked questions for a new game
        self.update_display()
        self.category_var.set(self.question_category) # Reset category dropdown
        self.question_text.config(text="Welcome! Click 'Start Quiz' to get your first real-time question.", fg=self.COLOR_TEXT)
        self.feedback_label.config(text="")
        
        for btn in self.options_buttons:
            btn.config(text="", state=tk.DISABLED, bg=self.COLOR_BUTTON_INACTIVE)
            
        self.control_button.config(text="Start Quiz", command=self.start_game, state=tk.NORMAL, bg=self.COLOR_PRIMARY)
        

    def start_game(self):
        """Initializes the game and loads the first question."""
        self.score = 0
        self.current_question = 0
        self.control_button.config(text="Next Question", state=tk.DISABLED, command=self.load_next_question)
        self.load_next_question()

    def load_next_question(self):
        """Increments question count and starts the thread to fetch the next question."""
        if self.current_question >= MAX_QUESTIONS:
            self.show_game_over()
            return

        self.current_question += 1
        self.update_display()
        self.feedback_label.config(text="")
        
        # Disable controls and set loading state
        self.control_button.config(state=tk.DISABLED)
        for btn in self.options_buttons:
            btn.config(text="...", state=tk.DISABLED, bg=self.COLOR_BUTTON_INACTIVE)

        self.question_text.config(text="Loading question from the internet...", fg=self.COLOR_PRIMARY)
        
        # Start API call in a separate thread to prevent GUI freeze
        self.is_question_loading = True
        api_thread = threading.Thread(target=self._fetch_question_thread)
        api_thread.start()

        # Reset and start the timer
        self.time_remaining = TIME_LIMIT
        self.timer_running = True
        self.update_timer_display()
        self.after(1000, self._countdown_timer)

    def _fetch_question_thread(self):
        """The function run in a separate thread to fetch data."""
        try:
            self.quiz_data = self._get_real_time_question(self.current_question)
            
            # Schedule the UI update back on the main Tkinter thread
            if hasattr(self, '_w') and self.winfo_exists():  # Check if the window still exists
                self.after(0, self._render_question)
        except RuntimeError:
            # Handle the case where the main thread is not in the main loop
            pass

    def _render_question(self):
        """Renders the fetched question data onto the GUI."""
        self.is_question_loading = False
        if self.quiz_data:
            self.question_text.config(text=self.quiz_data['question'], fg=self.COLOR_TEXT)
            for i, option in enumerate(self.quiz_data['options']):
                btn = self.options_buttons[i]
                btn.config(text=option, state=tk.NORMAL, bg=self.COLOR_BUTTON_INACTIVE, 
                           command=lambda idx=i: self.check_answer(idx))
            
        else:
            # Handle API or parsing error
            self.question_text.config(text="Error loading question. Skipping...", fg=self.COLOR_DANGER)
            self.control_button.config(state=tk.NORMAL)
            # Automatically try the next question after a brief pause
            self.after(2000, self.load_next_question)


    def check_answer(self, selected_index: int):
        """Checks the user's selected answer against the correct answer."""
        if self.is_question_loading or not self.quiz_data:
            return

        correct_index = self.quiz_data['correctAnswerIndex']

        # 1. Disable all buttons
        for btn in self.options_buttons:
            btn.config(state=tk.DISABLED)

        # 2. Check and color the selected button
        if selected_index == correct_index:
            self.score += 1
            self.feedback_label.config(text="✅ Correct!", fg=self.COLOR_SUCCESS)
            self.options_buttons[selected_index].config(bg=self.COLOR_SUCCESS, fg='white')
            winsound.Beep(SOUND_CORRECT, 500)  # Play correct sound
        else:
            self.feedback_label.config(text="❌ Incorrect!", fg=self.COLOR_DANGER)
            self.options_buttons[selected_index].config(bg=self.COLOR_DANGER, fg='white')
            winsound.Beep(SOUND_WRONG, 500)  # Play wrong sound
            
        # 3. Highlight the correct answer
        self.options_buttons[correct_index].config(bg=self.COLOR_SUCCESS, fg='white')

        # 4. Update score and enable next button
        self.update_display()
        self.control_button.config(state=tk.NORMAL)
        if self.current_question >= MAX_QUESTIONS:
            self.control_button.config(text="View Final Score")

        # Stop the timer
        self.timer_running = False
        self.update_timer_display()


    def _countdown_timer(self):
        """Counts down the timer for each question."""
        if self.timer_running:
            if self.time_remaining > 0:
                self.time_remaining -= 1
                self.update_timer_display()
                # Call this method again after 1 second
                self.after(1000, self._countdown_timer)
            else:
                # Time's up!
                self.feedback_label.config(text="⏰ Time's up! Moving to the next question.", fg=self.COLOR_WARNING)
                winsound.Beep(SOUND_TIMEOUT, 500)  # Play timeout sound
                self.control_button.config(state=tk.NORMAL)
                self.timer_running = False
                # Automatically load the next question after a short delay
                self.after(2000, self.load_next_question)

    def update_timer_display(self):
        """Updates the timer label display."""
        minutes, seconds = divmod(self.time_remaining, 60)
        timer_text = f"{seconds:02d}"  # Show seconds only
        self.timer_label.config(text=timer_text)

    def show_game_over(self):
        """Displays the final score and resets the game state."""
        # Enhanced game over with performance analytics
        avg_time = sum(self.response_times) / len(self.response_times) if self.response_times else 0
        accuracy = (self.score / MAX_QUESTIONS) * 100
        
        performance_feedback = ""
        if accuracy >= 80:
            performance_feedback = "🎯 Excellent! You're a trivia master!"
        elif accuracy >= 60:
            performance_feedback = "👍 Good job! Keep practicing!"
        else:
            performance_feedback = "💪 Keep learning! You'll improve!"
            
        messagebox.showinfo(
            "Game Over!",
            f"Quiz Complete!\n\n"
            f"Final Score: {self.score}/{MAX_QUESTIONS} ({accuracy:.1f}%)\n"
            f"Average Response Time: {avg_time:.1f}s\n\n"
            f"{performance_feedback}"
        )
        self.reset_game()


    # --- API Utility Methods (Adopted from the terminal version) ---

    # FIX 1: Removed unused 'url' parameter from the signature.
    def _exponential_backoff_request(self, payload: Dict[str, Any], max_retries: int = 5) -> Optional[Dict[str, Any]]:
        """Handles POST requests with exponential backoff."""
        delay = 1
        # The URL is constructed here using the global config, which is correct.
        api_url_full = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={GEMINI_API_KEY}"
        
        for i in range(max_retries):
            try:
                response = requests.post(api_url_full, headers={'Content-Type': 'application/json'}, data=json.dumps(payload))
                response.raise_for_status() 
                return response.json()
            except requests.exceptions.HTTPError as e:
                if response.status_code in (429, 500, 503) and i < max_retries - 1:
                    print(f"[API Warning] Status {response.status_code}. Retrying in {delay}s...")
                    time.sleep(delay)
                    delay *= 2
                else:
                    print(f"[API Error] Failed to fetch question: {e}")
                    return None
            except requests.exceptions.RequestException as e:
                print(f"[Network Error] Request failed: {e}")
                return None
        return None


    def _get_real_time_question(self, question_number: int, retry_count: int = 0) -> Optional[Dict[str, Any]]:
        """
        Fetches a question from the API (real-time) or mock data (if key is missing).
        """
        if not GEMINI_API_KEY:
            # Use mock data if API key is not set
            print("[Quiz Warning] Gemini API Key is missing. Using mock questions. Category selection and unique questions (beyond basic shuffling) will not work.")
            return random.choice(MOCK_QUESTIONS)

        MAX_UNIQUE_RETRIES = 5
        if retry_count >= MAX_UNIQUE_RETRIES:
            print(f"[Quiz Error] Failed to fetch a unique question after {MAX_UNIQUE_RETRIES} retries.")
            return None

        # Adjust query based on difficulty
        difficulty_text = {
            "easy": "simple and straightforward",
            "medium": "moderately challenging", 
            "hard": "very challenging and complex"
        }
        
        user_query = f"Generate a {difficulty_text.get(self.difficulty_level, 'moderately challenging')} multiple-choice trivia question for round {question_number} in the category '{self.question_category}'. The question must be based on a fact found via Google Search."
        
        payload = {
            "contents": [{"role": "user", "parts": [{"text": user_query}]}],
            "tools": [{"google_search": {} }], # Enables internet access for real-time data
            "generationConfig": {
                "temperature": 0.8
            },
        }

        result = self._exponential_backoff_request(payload)

        if result:
            try:
                json_text = result['candidates'][0]['content']['parts'][0]['text']
                quiz_data = json.loads(json_text)
                
                # Basic validation (optional in GUI but good practice)
                if not all(k in quiz_data for k in ['question', 'options', 'correctAnswerIndex']):
                    print("Error: Malformed JSON structure received.")
                    return None
                
                # Check for uniqueness and retry if necessary
                question_text = quiz_data['question']
                if question_text in self.asked_questions:
                    print("[Quiz] Question already asked, fetching a new one.")
                    # Recursively call to get a new question, incrementing retry_count
                    return self._get_real_time_question(question_number, retry_count + 1)
                else:
                    self.asked_questions.add(question_text)
                    return quiz_data
            except (KeyError, json.JSONDecodeError) as e:
                print(f"Error: Failed to parse API response: {e}")
                return None
        return None

    def _update_difficulty(self):
        """Update difficulty level based on user selection"""
        self.difficulty_level = self.difficulty_var.get()
        
    def _update_question_count(self):
        """Update question count based on user selection"""
        global MAX_QUESTIONS
        MAX_QUESTIONS = self.question_count_var.get()
        self.reset_game()
        
    def _update_category(self, selection):
        """Update question category based on user selection"""
        self.question_category = selection
        self.reset_game() # Reset game to apply new category for next quiz
        
# --- Main Execution ---

if __name__ == "__main__":
    app = QuizApp()
    app.mainloop()