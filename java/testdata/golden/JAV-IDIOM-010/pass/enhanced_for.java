// java-kind: library

package com.example;

public class EnhancedFor {
    int sum(int[] values) {
        int total = 0;
        for (int value : values) {
            total += value;
        }
        return total;
    }
}
