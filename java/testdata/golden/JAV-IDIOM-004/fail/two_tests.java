// java-kind: library

package com.example;

public class TwoTests {
    int measure(Object first, Object second) {
        int total = 0;
        if (first instanceof String) {
            total += ((String) first).length();
        }
        if (second instanceof String) {
            total += ((String) second).length();
        }
        return total;
    }
}
