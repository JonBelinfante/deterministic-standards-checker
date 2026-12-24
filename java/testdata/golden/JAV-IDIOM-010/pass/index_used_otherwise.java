// java-kind: library

package com.example;

public class IndexUsedOtherwise {
    int sum(int[] values) {
        int total = 0;
        for (int index = 0; index < values.length; index++) {
            total += index + values[index];
        }
        return total;
    }
}
