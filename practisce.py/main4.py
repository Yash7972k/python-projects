l = [1,2,3,4,5,6,7,8,9,10,11,12]

s = []

for i in l:
    if i % 2 == 0:
        s.append(i**2)
print(s)