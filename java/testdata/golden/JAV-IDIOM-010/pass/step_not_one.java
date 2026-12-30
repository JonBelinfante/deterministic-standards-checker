// java-kind: library

package com.example;

public class StepNotOne {
    int sum(int[] values) {
        int total = 0;
        for (int index = 0; index < values.length; index += 2) {
            total += values[index];
        }
        return total;
    }
}
