int add(int a, int b) {
    return a + b;
}

int loop_example(int n) {
    int sum = 0;
    for(int i = 0; i < n; i++) {
        for(int j = 0; j < n; j++) {
            sum += j;
        }
    }
    return sum;
}