# num = int(input("Enter a number: "))
# rev = 0

# while num > 0:
#     digit = num % 10
#     rev = rev * 10 + digit
#     num = num // 10

# print("Reversed number:", rev)





a = int(input("enter a number: "))

for i in range(2,a):
    if a % i == 0:
        print("no")
        break
else:
     print("y")    