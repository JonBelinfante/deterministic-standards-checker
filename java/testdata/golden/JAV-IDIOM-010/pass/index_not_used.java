// java-kind: library

package com.example;

public class IndexNotUsed {
    int count(int[] values) {
        int total = 0;
        for (int index = 0; index < values.length; index++) {
            total++;
        }
        return total;
    }
}
