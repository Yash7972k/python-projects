# include<iostream>
using namespace std;
int main() {
    int n ;
    long factorial = 1;
    cout<<"entere a number:";
    cin>>n;
    for (int i = 1; i<=n; i++){
        factorial = factorial*i;

    }
    cout<<"factorial of "<<n<<" is "<<factorial;
    return 0;
    }
    