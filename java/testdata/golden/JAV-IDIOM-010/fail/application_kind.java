// java-kind: application

package com.example;

public class ApplicationKind {
    int sum(int[] values) {
        int total = 0;
        for (int index = 0; index < values.length; index++) {
            total += values[index];
        }
        return total;
    }
}
