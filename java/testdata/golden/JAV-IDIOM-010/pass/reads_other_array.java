// java-kind: library

package com.example;

public class ReadsOtherArray {
    int sum(int[] values, int[] weights) {
        int total = 0;
        for (int index = 0; index < values.length; index++) {
            total += weights[index];
        }
        return total;
    }
}
