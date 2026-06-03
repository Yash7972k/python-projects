
s = input("enter a word: ").lower()

def count_vowels(s):
    vowels = "aeiou"
    count = 0
    for i ,char in enumerate(s): 
        if char in vowels:
            count += 1
        elif char == 'y' and i == len(s) - 1 and len(s) > 1:
                count += 1    
    return count

y=count_vowels(s)
print(f"enter word have {y} vowels")







