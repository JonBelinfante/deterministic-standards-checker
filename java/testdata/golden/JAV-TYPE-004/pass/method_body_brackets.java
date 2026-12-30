// java-kind: library

package com.example;

public class MethodBodyBrackets {
    int[] values() {
        return rows(2)[0];
    }

    int[][] rows(int count) {
        return new int[count][2];
    }

    int first() {
        return values()[0];
    }
}
