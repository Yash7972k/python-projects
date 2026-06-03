s = input("enter a word: ")

def count_chars(s):
    char_count = {}
    s_lower = s.lower().replace(" ", "")
    
    for char in s_lower:
        char_count[char] = char_count.get(char, 0) + 1
    
    return char_count

y = count_chars(s)
print(y)