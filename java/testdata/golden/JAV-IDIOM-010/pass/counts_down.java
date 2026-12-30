// java-kind: library

package com.example;

public class CountsDown {
    int sum(int[] values) {
        int total = 0;
        for (int index = values.length - 1; index >= 0; index--) {
            total += values[index];
        }
        return total;
    }
}
