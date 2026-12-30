// java-kind: library

package com.example;

public class OtherVariableUpdate {
    int sum(int[] values, int other) {
        int total = 0;
        for (int index = 0; index < values.length; other++) {
            total += values[index];
        }
        return total + other;
    }
}
