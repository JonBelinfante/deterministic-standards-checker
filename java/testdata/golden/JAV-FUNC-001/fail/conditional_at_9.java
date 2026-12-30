// java-kind: library

package com.example;

public class ConditionalAt9 {
    int measure(int n) {
        int total = 0;
        total = total + (n > 1 ? 1 : 0);
        total = total + (n > 2 ? 1 : 0);
        total = total + (n > 3 ? 1 : 0);
        total = total + (n > 4 ? 1 : 0);
        total = total + (n > 5 ? 1 : 0);
        total = total + (n > 6 ? 1 : 0);
        total = total + (n > 7 ? 1 : 0);
        total = total + (n > 8 ? 1 : 0);
        return total;
    }
}
