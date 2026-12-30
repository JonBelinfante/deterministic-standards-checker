// java-kind: library

package com.example;

public class MethodEmptyList {
    int values()[] {
        return rows(2)[0];
    }

    int[][] rows(int count) {
        return new int[count][2];
    }
}
