// java-kind: library

package com.example;

public class BoundNotLength {
    int sum(int[] values) {
        int total = 0;
        for (int index = 0; index < values.length - 1; index++) {
            total += values[index];
        }
        return total;
    }
}
