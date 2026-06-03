# n = int(input("entere a number:"))

# for i in reversed(range(1, n + 1)):
#   print(i)



n = int(input("enter a number: "))

r = 0

while n>0:
  d = n % 10
  r = r *10 + d
  n = n // 10
print("reversed number:", r)