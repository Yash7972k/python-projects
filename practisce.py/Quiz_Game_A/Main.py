import requests # to make HTTP requests
import random
import time
import html # for unescaping HTML entities

print("Welcome to the quiz game!")
player_name = input("enter your name :")
print(f"hello {player_name}, let's start the game!")

url = "https://opentdb.com/api.php?amount=10&category=18&type=multiple"
response = requests.get(url)
data = response.json()
 
score = 0
total_question = len(data["results"])
start_time = time.time()


for i,q in enumerate(data["results"],start = 1):
    question = html.unescape(q["question"])
    correct = html.unescape(q["correct_answer"])
    options = [html.unescape (opt) for opt in q["incorrect_answers"]+[correct]]
    random.shuffle(options)

    print(f"\nQ{i} {question}")
    for idx,opt in enumerate(options,start=1):
        print(f"{chr(96+idx)}) {opt}") # options a,b,c,d for display

    answer = input("your answer (a/b/c/d):").lower()
    if answer in ('a','b','c','d'):
        chosen = options[ord(answer)-97]
        if chosen == correct:
            print("correct!\n")
            score+=4
        else:
            print(f"wrong! correct answer is {correct}\n")
            score-=2
    else:
        print("invalid input!,skipping question!\n")
end_time = time.time()
time_taken = round(end_time-start_time,2)

max_score = total_question*4
percentage = (score/max_score)*100

print("."*40) # separator line
print(f"Game over,{player_name}!")
print(f"your final score:{score}/{max_score}")
print(f"percentage:{percentage:.2f}%")
print(f"time taken:{time_taken}Seconds")

if percentage >= 80:
    print("Excellent!")
elif percentage >=50:
    print("Good job! keep learnig and improving!")
else:
    print("keep practising! you'll get there soon.")
    print("."*40)  # separator line   

print("tank you!")

