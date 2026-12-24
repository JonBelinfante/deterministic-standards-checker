// java-kind: library

package com.example;

public class TwoVariablesInit {
    int sum(int[] values) {
        int total = 0;
        for (int index = 0, limit = 5; index < values.length; index++) {
            total += values[index] + limit;
        }
        return total;
    }
}
