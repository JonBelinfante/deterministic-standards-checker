// java-kind: library

package com.example;

public class NoInit {
    int sum(int[] values) {
        int total = 0;
        int index = 0;
        for (; index < values.length; index++) {
            total += values[index];
        }
        return total;
    }
}
