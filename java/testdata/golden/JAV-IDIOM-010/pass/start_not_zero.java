// java-kind: library

package com.example;

public class StartNotZero {
    int sum(int[] values) {
        int total = 0;
        for (int index = 1; index < values.length; index++) {
            total += values[index];
        }
        return total;
    }
}
