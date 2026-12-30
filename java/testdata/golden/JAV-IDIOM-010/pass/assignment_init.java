// java-kind: library

package com.example;

public class AssignmentInit {
    int sum(int[] values) {
        int total = 0;
        int index;
        for (index = 0; index < values.length; index++) {
            total += values[index];
        }
        return total;
    }
}
