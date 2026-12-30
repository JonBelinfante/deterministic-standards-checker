// java-kind: library

package com.example;

public class LongIndex {
    int sum(int[] values) {
        int total = 0;
        for (long index = 0; index < values.length; index++) {
            total += values[index];
        }
        return total;
    }
}
