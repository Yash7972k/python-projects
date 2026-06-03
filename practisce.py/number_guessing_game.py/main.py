import random

def get_valid_number(prompt, min_value=None):
    """Get a valid number input from user with error handling"""
    while True:
        user_input = input(prompt)
        if user_input.isdigit():
            number = int(user_input)
            if min_value is not None and number <= min_value:
                print(f"Please type a number larger than {min_value}.")
            else:
                return number
        else:
            print("Please type a valid number.")

def play_game():
    """Main game logic"""
    print("\n=== Welcome to the Number Guessing Game! ===")
    
    # Get valid range from user
    top_of_range = get_valid_number("Enter the maximum number for the range: ", min_value=0)
    
    # Generate random number
    secret_number = random.randint(1, top_of_range)
    
    print(f"\nI'm thinking of a number between 1 and {top_of_range}.")
    print("Can you guess it?")
    
    # Game loop
    guesses = 0
    while True:
        guesses += 1
        user_guess = get_valid_number("\nMake a guess: ")
        
        if user_guess == secret_number:
            print(f"\n🎉 Congratulations! You got it!")
            print(f"The number was {secret_number}.")
            print(f"You guessed it in {guesses} {'try' if guesses == 1 else 'tries'}!")
            break
        elif user_guess > secret_number:
            print("📈 Too high! Try a lower number.")
        else:
            print("📉 Too low! Try a higher number.")

def main():
    """Main program loop with replay functionality"""
    while True:
        play_game()
        
        # Ask if user wants to play again
        play_again = input("\nWould you like to play again? (y/n): ").lower().strip()
        if play_again not in ['y', 'yes', 'yeah', 'sure']:
            print("\nThanks for playing! Goodbye! 👋")
            break

if __name__ == "__main__":
    main()



