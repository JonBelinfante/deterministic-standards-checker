// java-kind: library

package com.example;

public class ConditionOnOtherVariable {
    int sum(int[] values, int other) {
        int total = 0;
        for (int index = 0; other < values.length; index++) {
            total += values[index];
        }
        return total;
    }
}
