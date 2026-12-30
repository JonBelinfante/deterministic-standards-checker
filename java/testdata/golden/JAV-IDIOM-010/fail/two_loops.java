// java-kind: library

package com.example;

public class TwoLoops {
    int sum(int[] values) {
        int total = 0;
        for (int index = 0; index < values.length; index++) {
            total += values[index];
        }
        for (int position = 0; position < values.length; position++) {
            total += values[position];
        }
        return total;
    }
}
