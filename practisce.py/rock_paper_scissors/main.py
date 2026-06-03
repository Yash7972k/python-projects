import random
import time
import os

def clear_screen():
    """Clear the terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def get_computer_choice():
    """Generate a random choice for the computer"""
    choices = ['rock', 'paper', 'scissors']
    return random.choice(choices)

def determine_winner(user_choice, computer_choice):
    """Determine the winner based on the game rules"""
    if user_choice == computer_choice:
        return "tie"
    elif (user_choice == 'rock' and computer_choice == 'scissors') or \
         (user_choice == 'scissors' and computer_choice == 'paper') or \
         (user_choice == 'paper' and computer_choice == 'rock'):
        return "user"
    else:
        return "computer"

def display_choice(choice):
    """Display the choice with ASCII art"""
    art = {
        'rock': """
    _______
---'   ____)
      (_____)
      (_____)
      (____)
---.__(___)
""",
        'paper': """
     _______
---'    ____)____
           ______)
          _______)
         _______)
---.__________)
""",
        'scissors': """
    _______
---'   ____)____
          ______)
       __________)
      (____)
---.__(___)
"""
    }
    print(art[choice])

def display_welcome():
    """Display welcome message with ASCII art"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                   ROCK-PAPER-SCISSORS GAME                   ║
╚══════════════════════════════════════════════════════════════╝
""")
    print("Rules: Rock beats Scissors, Scissors beats Paper, Paper beats Rock")

def play_game():
    """Main game function"""
    clear_screen()
    display_welcome()
    
    user_score = 0
    computer_score = 0
    ties = 0
    round_count = 0
    
    while True:
        round_count += 1
        print(f"\n{'='*50}")
        print(f"Round {round_count}")
        print(f"Score: You {user_score} - Computer {computer_score} - Ties {ties}")
        print('='*50)
        
        print("\nChoose your move:")
        print("1. Rock")
        print("2. Paper")
        print("3. Scissors")
        
        while True:
            choice_input = input("\nEnter your choice (1-3 or r/p/s): ").lower().strip()
            
            choice_map = {
                '1': 'rock', 'r': 'rock',
                '2': 'paper', 'p': 'paper',
                '3': 'scissors', 's': 'scissors'
            }
            
            if choice_input in choice_map:
                user_choice = choice_map[choice_input]
                break
            else:
                print("Invalid choice! Please enter 1, 2, 3 or r, p, s")
        
        print(f"\nYou chose: {user_choice.upper()}")
        display_choice(user_choice)
        
        print("\nComputer is choosing...")
        time.sleep(1)
        
        computer_choice = get_computer_choice()
        print(f"Computer chose: {computer_choice.upper()}")
        display_choice(computer_choice)
        
        result = determine_winner(user_choice, computer_choice)
        
        print("\n" + "="*30)
        if result == "tie":
            print("🤝 IT'S A TIE!")
            ties += 1
        elif result == "user":
            print("🎉 YOU WIN THIS ROUND!")
            user_score += 1
        else:
            print("💻 COMPUTER WINS THIS ROUND!")
            computer_score += 1
        print("="*30)
        
        time.sleep(1)
        
        while True:
            play_again = input("\nPlay another round? (y/n): ").lower().strip()
            if play_again in ['y', 'yes']:
                clear_screen()
                break
            elif play_again in ['n', 'no']:
                print(f"\n{'='*50}")
                print("FINAL RESULTS:")
                print(f"Rounds played: {round_count}")
                print(f"Your wins: {user_score}")
                print(f"Computer wins: {computer_score}")
                print(f"Ties: {ties}")
                
                if user_score > computer_score:
                    print("🏆 YOU ARE THE OVERALL WINNER!")
                elif computer_score > user_score:
                    print("🤖 COMPUTER IS THE OVERALL WINNER!")
                else:
                    print("🤝 IT'S A TIE OVERALL!")
                
                print("\nThanks for playing!")
                print('='*50)
                return
            else:
                print("Please enter 'y' for yes or 'n' for no")

if __name__ == "__main__":
    play_game()