// java-kind: library

package com.example;

public class PrefixUpdate {
    int sum(int[] values) {
        int total = 0;
        for (int index = 0; index < values.length; ++index) {
            total += values[index];
        }
        return total;
    }
}
