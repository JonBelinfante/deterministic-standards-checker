// java-kind: library

package com.example;

public class ChainedComparison {
    int sum(int[] values, int limit) {
        int total = 0;
        for (int index = 0; index < values.length < limit; index++) {
            total += values[index];
        }
        return total;
    }
}
