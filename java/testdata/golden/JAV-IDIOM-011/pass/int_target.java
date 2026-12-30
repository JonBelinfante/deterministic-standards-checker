// java-kind: library

package com.example;

public class IntTarget {
    int sum(int times) {
        int total = 0;
        for (int round = 0; round < times; round++) {
            total += round;
        }
        return total;
    }
}
