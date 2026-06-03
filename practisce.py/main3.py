n = int (input("enter no: "))
def prime_no(n):
    if n < 0:
        return False
        
    for i in range(2,n):
        if n % i == 0:
            return False

    return True

if prime_no(n):
    print(f"the {n} is prime no")

else:
    print("not prime")            
