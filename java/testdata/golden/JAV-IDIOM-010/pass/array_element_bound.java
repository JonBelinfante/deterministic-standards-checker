// java-kind: library

package com.example;

public class ArrayElementBound {
    int sum(int[] values) {
        int total = 0;
        for (int index = 0; index < values[0]; index++) {
            total += values[index];
        }
        return total;
    }
}
