// java-kind: library

package com.example;

public class PostfixIncrementElement {
    void bump(int[] values) {
        for (int index = 0; index < values.length; index++) {
            values[index]++;
        }
    }
}
